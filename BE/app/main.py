"""
===============================================================
📘 [main.py] FastAPI 앱의 진입점 (서버 실행 및 라우터 등록 담당)
---------------------------------------------------------------
이 파일은 FastAPI 서버의 시작점이며, 
애플리케이션의 전체 라우팅 구조를 통합 관리하는 핵심 진입점 역할을 한다.

✅ 주요 기능
1. FastAPI 인스턴스를 생성한다.  
   - title을 지정하여 Swagger UI 및 문서화 화면 상단에 앱 이름 표시.
2. 인증 관련 라우터(`app.auth.routes` 내부의 register, login, refresh)를 등록한다.  
   - /auth/register-test, /auth/login, /auth/refresh 등의 경로 연결.
3. 방명록 라우터(`app.routers.guestbook`)를 등록한다.  
   - /guestbooks/* 경로의 CRUD 기능 담당.
4. 루트("/") 엔드포인트에서 서버의 정상 동작 상태를 확인할 수 있다.

✅ 실행 흐름
FastAPI 앱 생성 → 인증 라우터 등록 → 방명록 라우터 등록 → 루트 엔드포인트 응답

✅ 반환값
- 루트("/") 요청 시 JSON 응답:
  {"message": "🚀 Server running successfully!"}

===============================================================
"""

from fastapi import FastAPI                            # FastAPI 프레임워크 (비동기 웹 API 서버 구축용)
# ✅ 인증 관련 라우터 (3개로 분리된 구조에 맞게 각각 import)
from app.auth.routes import register, login, refresh
# ✅ 방명록 관련 라우터
from app.routers import guestbook

# ✅ FastAPI 앱 인스턴스 생성
# title은 Swagger 문서 등에서 보여질 이름 (아무 이름이나 가능)
app = FastAPI(title="My FastAPI App")


# 라우터 등록
# ---------------------------------------------------------------
# 인증 관련 라우터
app.include_router(register.router, prefix="/auth", tags=["Auth"])                     # /auth/register-test
app.include_router(login.router, prefix="/auth", tags=["Auth"])                        # /auth/login
app.include_router(refresh.router, prefix="/auth", tags=["Auth"])                      # /auth/refresh

# 방명록 관련 라우터
app.include_router(guestbook.router, prefix="/guestbooks", tags=["Guestbook"])                    # /guestbooks/*

# 기본 테스트용 루트 엔드포인트
@app.get("/")                                           # HTTP GET 요청 시 "/" 경로로 접근
def root():                                             # 엔드포인트 핸들러 함수 정의
    return {"message": "🚀 Server running successfully!"}  # 서버 정상 동작 여부 확인용 응답

#---------------------------------------------------------------
#CORS설정
# ✅ CORS 기능을 제공하는 미들웨어(CORSMiddleware)를 불러온다.
# CORS는 "다른 출처의 요청(예: FE→BE)을 허용할지 결정"하는 브라우저 보안 규칙임.
from fastapi.middleware.cors import CORSMiddleware



# ✅ CORS 설정
# React 프론트엔드(5173 포트)에서 API 요청을 허용하기 위한 설정.
# 프론트와 백이 같은 PC에서 개발 중이라면 localhost 주소가 다르므로 CORS가 필요함.
app.add_middleware(
    CORSMiddleware,             # CORS 기능을 FastAPI 앱에 끼워넣는다 (미들웨어 등록)
    
    allow_origins=["http://localhost:5173"],  
    # 👉 어떤 출처(origin)에서 오는 요청을 허용할지 명시.
    # 예: Vite 개발 서버 주소 (React 실행 시 기본: http://localhost:5173)
    # 만약 배포 후엔 이걸 "https://내사이트.netlify.app" 으로 바꿔야 함.
    # 모든 출처를 허용하고 싶다면 ["*"] 로 설정 가능 (단, 보안상 개발 중에만 사용 권장)

    allow_credentials=True,
    # 👉 인증 정보(쿠키, 세션, Authorization 헤더 등)를 포함한 요청을 허용할지 여부.
    # True면 클라이언트가 로그인 토큰 같은 걸 함께 보낼 수 있음.

    allow_methods=["*"],
    # 👉 허용할 HTTP 메서드 지정 (GET, POST, PUT, DELETE 등)
    # ["*"]는 "모든 메서드 허용"을 의미함.

    allow_headers=["*"],
    # 👉 허용할 요청 헤더를 지정 (예: Content-Type, Authorization 등)
    # ["*"]면 모든 헤더를 허용함.
)
