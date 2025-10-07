"""
===============================================================
📘 [login.py] 로그인 및 JWT 발급 API 라우터
---------------------------------------------------------------
이 모듈은 `/auth/login` 경로의 로그인 엔드포인트를 담당한다.

✅ 주요 기능
- 사용자 입력(username, password)을 검증
- DB에서 사용자 조회 후 bcrypt로 비밀번호 확인
- Access Token / Refresh Token 발급 후 JSON 응답 반환

✅ 반환 형태
- 성공 시:
  {
    "access_token": "...",
    "refresh_token": "...",
    "token_type": "bearer"
  }
- 실패 시: HTTPException (400 Bad Request)
===============================================================
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import User
from app.auth.hashing import verify_password
from app.auth.tokens import create_access_token, create_refresh_token
from pydantic import BaseModel

router = APIRouter(tags=["Auth"])

# 간단한 Login 요청 모델
class LoginRequest(BaseModel):
    username: str
    password: str

# ---------------------------------------------------------------
# 2️⃣ 로그인 (JWT 발급)
# ---------------------------------------------------------------
@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """
    ✅ 로그인 엔드포인트
    - 클라이언트에서 username과 password를 전달받음.
    - DB에서 해당 사용자를 조회하고 bcrypt로 비밀번호 검증.
    - 검증 성공 시 Access Token + Refresh Token 발급.
    """
    username = payload.username
    password = payload.password

    user = db.query(User).filter(User.username == username).first()  # username으로 DB 조회
    if not user:                                                    # 사용자가 존재하지 않을 경우
        raise HTTPException(status_code=400, detail="User not found.")  # 400 Bad Request 응답

    if not verify_password(password, user.password):                # bcrypt로 비밀번호 일치 여부 확인
        raise HTTPException(status_code=400, detail="Invalid password.")# 비밀번호 불일치 시 오류 반환

    # ✅ 토큰 발급: Access(짧은 만료), Refresh(긴 만료)
    return {
        "access_token": create_access_token(user.id),                # Access Token 생성 (user.id를 sub로 설정)
        "refresh_token": create_refresh_token(user.id),              # Refresh Token 생성 (user.id를 sub로 설정)
        "token_type": "bearer",                                  # 토큰 타입 명시 (OAuth2 표준 방식)
        "user": {"id": user.id, "username": user.username, "nickname": user.nickname}
    }
