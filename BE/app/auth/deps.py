"""
===============================================================
📘 [deps.py] 인증 의존성 모듈 (JWT 검증 및 사용자 확인)
---------------------------------------------------------------
이 파일은 FastAPI의 의존성 주입(Dependency Injection) 기능을 이용해
요청마다 JWT 토큰을 검증하고, 해당 토큰이 나타내는 "현재 사용자"를 DB에서 가져오는 역할을 담당한다.

✅ 주요 기능 요약
1. 클라이언트 요청의 Authorization 헤더에서 JWT 토큰을 추출한다.
2. JWT를 디코딩하여 payload(토큰에 담긴 데이터)를 얻는다.
3. payload에서 사용자 ID(sub)를 추출하고, DB에서 실제 User 객체를 조회한다.
4. 유효하지 않거나 만료된 토큰은 401 에러를 반환한다.

✅ 주요 구성 요소
- HTTPBearer: "Authorization: Bearer <token>" 헤더를 자동으로 파싱하는 FastAPI 보안 스킴
- decode_access_token(): JWT 토큰을 복호화하여 payload(내부 데이터) 추출
- get_db(): SQLAlchemy 세션을 FastAPI에 주입하는 DB 의존성
- HTTPException: 잘못된 토큰 또는 존재하지 않는 사용자의 경우 클라이언트에 예외 응답 반환

✅ 반환값
- 정상적인 토큰이라면 해당 유저의 ORM 객체(User 인스턴스)
- 비정상적인 토큰이라면 HTTPException (401 또는 404 상태코드)

===============================================================
"""

from fastapi import Depends, HTTPException                              # FastAPI 의존성 주입(Depends)과 예외처리(HTTPException) 불러오기
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials   # Bearer 인증 스킴과 인증 정보 객체 불러오기
from sqlalchemy.orm import Session                                      # SQLAlchemy 세션 타입 (DB 연결용)
from app.db import get_db                                               # DB 세션 의존성 (FastAPI용)
from app.models import User                                             # User ORM 모델 (사용자 조회용)
from app.auth.tokens import decode_access_token                         # JWT 토큰 복호화 함수

# security 객체 생성: Authorization 헤더에서 Bearer 토큰을 자동 감지
security = HTTPBearer()
"""
HTTPBearer는 FastAPI에서 'Authorization: Bearer <token>' 형태의 헤더를 감지하고,
해당 토큰을 추출하는 역할을 수행한다.
예: 클라이언트 요청 헤더 → {"Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."}
"""

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),      # security를 의존성으로 주입받아 Authorization 헤더의 Bearer 토큰을 자동 추출
    db: Session = Depends(get_db)                                       # DB 세션도 의존성으로 주입받아 DB 접근 가능하게 함
):
    """
    ✅ 현재 로그인한 사용자를 반환하는 FastAPI 의존성 함수.
    1️⃣ HTTPBearer를 통해 Authorization 헤더에서 JWT 추출
    2️⃣ decode_access_token()으로 토큰을 복호화
    3️⃣ payload 내 'sub'(subject, 사용자 id)를 추출
    4️⃣ DB에서 해당 id의 User를 조회 → 반환
    5️⃣ 존재하지 않거나 토큰이 유효하지 않으면 HTTPException 발생
    """
    token = credentials.credentials                                     # Bearer 토큰 문자열 추출 (예: 'eyJhbGciOiJIUzI1NiIs...')
    try:
        payload = decode_access_token(token)                            # JWT 복호화 → payload(dict) 반환
        user_id = int(payload.get("sub"))                               # payload에서 'sub' 키(사용자 id) 추출 후 int로 변환
        user = db.query(User).filter(User.id == user_id).first()        # DB에서 해당 ID의 사용자 객체를 조회
        if not user:                                                    # 사용자가 DB에 없을 경우
            raise HTTPException(status_code=404, detail="User not found")  # 404: 존재하지 않는 사용자
        return user                                                     # ✅ 검증 완료 → User 객체 반환
    except Exception:                                                   # 복호화 실패, 만료, 위조 등의 경우
        raise HTTPException(status_code=401, detail="Invalid or expired token")  # 401 Unauthorized 예외 발생
