"""
===============================================================
📘 [tokens.py] JWT 토큰 생성 및 검증 모듈
---------------------------------------------------------------
이 파일은 FastAPI 인증 시스템의 핵심으로, 
사용자의 인증 상태를 유지하기 위한 Access Token / Refresh Token 을 생성하고 검증하는 역할을 담당한다.

✅ 주요 기능 요약
1. 환경변수 로드 (.env)
   - SECRET_KEY, REFRESH_SECRET_KEY, ALGORITHM 등 JWT 관련 설정값 불러옴.

2. create_access_token(subject)
   - 사용자 ID(또는 고유 식별자)를 기반으로 짧은 유효기간의 Access Token 생성.
   - Access Token은 클라이언트가 서버 자원(API)에 접근할 때 사용됨.

3. create_refresh_token(subject)
   - 더 긴 유효기간을 가지는 Refresh Token 생성.
   - Access Token 만료 시 새로운 Access Token을 발급받기 위해 사용됨.

4. decode_access_token(), decode_refresh_token()
   - JWT 문자열을 디코딩하여 payload(사용자 정보, 만료시간 등)를 복원.
   - 유효하지 않거나 만료된 토큰은 예외를 발생시킴.

✅ JWT 구조
JWT는 세 부분으로 구성됨: Header.Payload.Signature
- Header: 서명 알고리즘과 토큰 타입 명시 (예: {"alg": "HS256", "typ": "JWT"})
- Payload: 사용자 데이터(sub, exp 등)
- Signature: SECRET_KEY로 서명된 부분 → 위조 방지용

✅ 토큰 만료 전략
- Access Token: 60분 기본
- Refresh Token: 7일 기본
(환경변수로 조정 가능)

===============================================================
"""

from datetime import datetime, timedelta, timezone              # 토큰 만료시간 계산 및 UTC 시간 설정용
from jose import jwt                                            # pyjwt보다 확장된 jose 라이브러리 사용 (JWT 인코딩/디코딩)
import os                                                       # 환경변수 접근용
from dotenv import load_dotenv                                  # .env 파일에서 환경변수 로드

# .env 파일 로드
load_dotenv()

# 환경변수에서 JWT 관련 설정값 불러오기
SECRET_KEY = os.getenv("SECRET_KEY")                            # Access Token 서명용 비밀키
REFRESH_SECRET_KEY = os.getenv("REFRESH_SECRET_KEY")            # Refresh Token 서명용 비밀키 (보안상 별도 키 권장)
ALGORITHM = os.getenv("ALGORITHM", "HS256")                     # JWT 서명 알고리즘 (기본값: HMAC SHA256)
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))  # Access Token 만료시간 (분 단위)
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))       # Refresh Token 만료시간 (일 단위)

def _utc_now():
    """현재 UTC 시간 반환 (만료시간 계산에 사용)"""
    return datetime.now(timezone.utc)                           # timezone.utc를 지정해 항상 표준시(UTC) 기준으로 처리

def create_access_token(subject: str, extra_claims: dict | None = None):
    """
    ✅ Access Token 생성 함수
    - 사용자의 고유 식별자(subject, 일반적으로 user_id)를 받아 JWT 토큰을 생성함.
    - 기본 유효기간: ACCESS_TOKEN_EXPIRE_MINUTES (기본 60분)
    - payload 구성요소:
        sub → 사용자 식별자
        exp → 만료시간 (UTC 기준)
        추가적으로 extra_claims 딕셔너리를 통해 커스텀 데이터 포함 가능.
    """
    data = {"sub": str(subject), "exp": _utc_now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)}
    """
    payload 생성:
    - sub: 사용자 ID를 문자열로 저장
    - exp: 현재 시간 + 만료시간 → JWT는 exp(만료 시각)을 UTC timestamp로 저장함
    """
    if extra_claims:
        data.update(extra_claims)                               # 추가 데이터가 있을 경우 payload에 병합
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)    # SECRET_KEY로 서명하여 인코딩 → JWT 문자열 반환

def create_refresh_token(subject: str, extra_claims: dict | None = None):
    """
    ✅ Refresh Token 생성 함수
    - Access Token보다 긴 유효기간을 가짐 (기본 7일)
    - 사용자의 고유 ID를 sub에 포함하고, exp로 만료일 설정.
    - Refresh Token은 보통 DB나 Redis에 저장되어 재발급 검증에 사용됨.
    """
    data = {"sub": str(subject), "exp": _utc_now() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)}
    if extra_claims:
        data.update(extra_claims)
    return jwt.encode(data, REFRESH_SECRET_KEY, algorithm=ALGORITHM)  # Refresh 전용 비밀키로 서명하여 생성

def decode_access_token(token: str):
    """
    ✅ Access Token 복호화 함수
    - SECRET_KEY로 서명된 Access Token을 검증 및 디코딩.
    - 반환값: JWT payload (dict 형태)
    - 유효하지 않거나 만료된 토큰이면 jose.exceptions.JWTError 발생.
    """
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])      # JWT 검증 및 디코딩 수행

def decode_refresh_token(token: str):
    """
    ✅ Refresh Token 복호화 함수
    - REFRESH_SECRET_KEY로 서명된 Refresh Token을 검증 및 디코딩.
    - 반환값: JWT payload (dict 형태)
    """
    return jwt.decode(token, REFRESH_SECRET_KEY, algorithms=[ALGORITHM])
