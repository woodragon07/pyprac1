"""
===============================================================
📘 [db.py] 데이터베이스 연결 및 세션 관리 모듈
---------------------------------------------------------------
이 파일은 FastAPI + SQLAlchemy 기반 프로젝트에서
✅ MySQL 데이터베이스와 실제로 연결하는 핵심 코드입니다.

✅ 주요 기능
1. SQLAlchemy ORM의 **기반(Base) 클래스**를 생성함.
   - 모든 모델 클래스(User, Guestbook 등)는 이 Base를 상속받아 테이블로 매핑됨.
2. `.env` 파일에서 DB 접속 정보를 읽어 환경변수로 불러옴.
3. 불러온 정보를 이용해 MySQL에 접속 가능한 **엔진(engine)** 생성.
4. 엔진을 기반으로 실제 SQL 실행용 **세션(session)** 객체를 관리.
   - 세션은 DB와의 연결 통로 역할을 하며, `yield`를 통해 FastAPI 의존성으로 사용.
5. DB 연결 테스트 및 테이블 생성 (`Base.metadata.create_all`) 수행.

✅ 실행 흐름
.env → DB 정보 불러오기 → create_engine() → SessionLocal 정의 → get_db() 의존성 생성 → 테이블 생성

✅ 이 파일의 핵심 포인트
- SQLAlchemy는 엔진(engine)을 통해 DB에 연결하고,
- 세션(SessionLocal)을 통해 쿼리를 실행하며,
- Base는 모든 ORM 모델의 뼈대(메타데이터)를 제공한다.

===============================================================
"""

from sqlalchemy import create_engine                     # SQLAlchemy의 엔진 생성 함수 (DB와의 실제 연결 통로)
from sqlalchemy.orm import sessionmaker, declarative_base # 세션 생성기(sessionmaker), ORM 기반 클래스 생성기(declarative_base) 임포트
from dotenv import load_dotenv                            # .env 파일을 불러와 환경변수로 로드하기 위한 모듈
import os                                                  # OS 환경변수를 읽기 위한 기본 파이썬 모듈

# ✅ 1. Base는 가장 먼저 만들어야 함
Base = declarative_base()                                 # 모든 ORM 모델(User, Guestbook 등)이 상속받는 공통 부모 클래스
                                                         # SQLAlchemy는 이 Base 내부에 모델 정보를 메타데이터로 저장함

# ✅ 2. .env 로드 및 DB 연결 설정
load_dotenv()                                             # .env 파일을 로드하여 DB_USER, DB_PASS 등 환경변수를 시스템 환경으로 등록

# .env에서 환경변수 값 불러오기
DB_USER = os.getenv("DB_USER")                            # DB 사용자 이름 (예: root)
DB_PASS = os.getenv("DB_PASS")                            # DB 비밀번호
DB_HOST = os.getenv("DB_HOST")                            # DB 서버 주소 (예: localhost)
DB_PORT = os.getenv("DB_PORT")                            # DB 포트번호 (기본: 3306)
DB_NAME = os.getenv("DB_NAME")                            # 연결할 데이터베이스 이름

print(DB_USER, DB_PASS, DB_HOST, DB_PORT, DB_NAME)        # 정상적으로 환경변수가 불러와졌는지 콘솔에 출력 (디버깅용)

# SQL과의 실제 물리적 연결을 여는 코드.
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}" 
""" 
SQLAlchemy는 데이터베이스 연결 문자열(DSN)을 통해 실제 DB에 연결함.
'mysql+pymysql://' → MySQL + PyMySQL 드라이버 사용을 의미.
f-string을 사용해 환경변수에서 읽은 접속정보를 완성.
"""

# MySQL 연결 확인
engine = create_engine(DATABASE_URL, echo=True)           
"""
create_engine()은 SQLAlchemy의 핵심 함수로, 
내부적으로 DB 연결 풀(Connection Pool)을 생성함.
echo=True → 실행되는 SQL문을 콘솔에 출력 (디버깅 및 로그 확인용)
"""

# “SQL 실행용 연결 통로”를 만들어주는 역할
# engine을 기반으로 실제 SQL 문을 실행할 수 있는 세션 객체를 생성
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
"""
sessionmaker()는 SQLAlchemy에서 DB 작업을 수행할 세션 팩토리(세션 생성기) 생성.
- autocommit=False → commit()을 명시적으로 호출해야 DB에 반영됨.
- autoflush=False → 쿼리 실행 전 자동으로 변경사항 flush하지 않음.
- bind=engine → 위에서 만든 MySQL 연결 엔진에 세션을 연결함.
"""

# ✅ FastAPI에서 주입해서 쓰는 DB 세션 의존성
# SQLAlchemy가 MySQL에 명령을 보내기 위해 여는 “데이터베이스 연결 통로”
def get_db():
    """
    FastAPI의 Depends()를 통해 의존성 주입되는 DB 세션 함수.
    - 호출 시 DB 세션(SessionLocal)을 열고
    - yield를 통해 라우터 함수에 세션 객체(db)를 전달한 후
    - finally 블록에서 세션을 닫아 리소스 누수 방지.
    """
    db = SessionLocal()                                   # 새로운 세션 객체 생성 (DB 연결 시작)
    try:
        yield db                                          # 라우터에서 db 객체를 사용할 수 있게 전달 (제너레이터 역할)
    finally:
        db.close()                                        # 요청 처리 후 항상 DB 연결 종료 (리소스 해제)

# ✅ 3. 이제 models를 import (이 시점에서 Base가 존재하므로 모델 등록 가능)
# 2번(.env 로드 + DB 연결 설정까지 끝난 뒤, 즉 engine이 만들어진 이후에 import 해야 합니다.
from app import models                                   # models.py를 불러와 Base.metadata에 ORM 모델(User, Guestbook 등)을 등록

# ✅ 4. 테이블 생성
if __name__ == "__main__":                               # 현재 파일이 직접 실행될 때만 아래 코드 실행 (다른 모듈에서 import 시엔 실행 안 됨)
    try:
        with engine.connect() as conn:                   # DB 연결 테스트: 엔진을 통해 커넥션 열기
            print("✅ DB 연결 성공!")
            
        from sqlalchemy import text                      # 간단한 SQL문 실행을 위한 text() 함수 임포트
        with SessionLocal() as s:                        # 세션 생성 후 SQL 실행 테스트
            s.execute(text("SELECT 1"))                  # DB 연결 및 쿼리 실행이 정상인지 확인 (1 반환 시 OK)

        Base.metadata.create_all(bind=engine)            # Base에 등록된 모든 ORM 모델의 테이블을 실제 DB에 생성
        print("✅ 테이블 생성 완료!")                     # 성공 로그 출력
    except Exception as e:                               # 예외 발생 시
        print("❌ DB 연결 실패:", e)                      # 오류 메시지 콘솔에 출력
