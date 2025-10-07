"""
===============================================================
📘 [register.py] 회원가입 API 라우터
---------------------------------------------------------------
이 모듈은 `/auth/register-test` 경로의 회원가입 엔드포인트를 담당한다.

✅ 주요 기능
- 사용자 입력(username, password, nickname)을 수신
- bcrypt를 이용하여 비밀번호 해시 생성
- 새 User 객체를 DB에 추가 후 커밋
- 생성 완료 메시지 반환

✅ 반환 형태
- 성공 시: {"msg": "User created"}
- 실패 시: FastAPI의 예외처리(HTTPException)로 에러 응답
===============================================================
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import User
from app.auth.hashing import hash_password

router = APIRouter(tags=["Auth"])

class RegisterRequest(BaseModel):
    username: str
    password: str
    nickname: str = ""   # FE가 nickname을 안보내면 빈문자열로 처리

# ---------------------------------------------------------------
# 1️⃣ 회원가입 (테스트용 엔드포인트)
# ---------------------------------------------------------------
@router.post("/register")
def register_test(payload: RegisterRequest,  db: Session = Depends(get_db)):
    """
    ✅ 회원가입 엔드포인트
    - 클라이언트로부터 username, password, nickname을 전달받아 DB에 새 사용자 추가.
    - 비밀번호는 bcrypt로 해싱하여 저장.
    """
    hashed = hash_password(payload.password)                                 # bcrypt를 이용해 평문 비밀번호를 안전하게 해시 처리
    user = User(username=payload.username, password=hashed, nickname=payload.nickname) # User ORM 객체 생성
    db.add(user)                                                     # 세션에 INSERT 대기열로 추가
    db.commit()                                                      # 트랜잭션 커밋 → 실제 DB에 저장
    db.refresh(user)                                                 # 방금 추가된 user 객체를 새로고침하여 최신 상태 반영 (id 등)
    return {"msg": "User created"}                                   # 성공 메시지 반환
