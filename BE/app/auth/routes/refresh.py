"""
===============================================================
📘 [refresh.py] Refresh Token 검증 및 Access Token 재발급 API
---------------------------------------------------------------
이 모듈은 `/auth/refresh` 경로를 통해
Refresh Token을 검증하고 새 Access Token을 발급하는 기능을 제공한다.

✅ 주요 기능
- Authorization 헤더에서 Bearer Refresh Token 추출
- decode_refresh_token()으로 유효성 검증
- 토큰의 sub(사용자 ID)로 새로운 Access Token 생성

✅ 반환 형태
- 성공 시: {"access_token": "...", "token_type": "bearer"}
- 실패 시: HTTPException (401 Unauthorized)
===============================================================
"""

from fastapi import APIRouter, HTTPException, Request
from app.auth.tokens import decode_refresh_token, create_access_token

router = APIRouter(tags=["Auth"])

# ---------------------------------------------------------------
# 3️⃣ 토큰 재발급 (Refresh Token → Access Token)
# ---------------------------------------------------------------
@router.post("/refresh")
def refresh(request: Request):
    """
    ✅ 토큰 재발급 엔드포인트
    - 클라이언트가 Authorization 헤더에 Bearer Refresh Token을 포함하여 요청.
    - Refresh Token의 유효성을 검증하고, 새 Access Token을 발급하여 반환.
    """
    auth_header = request.headers.get("Authorization")               # 요청 헤더에서 Authorization 값 추출
    if not auth_header or not auth_header.startswith("Bearer "):     # Bearer 토큰 형식이 아니면 오류
        raise HTTPException(status_code=401, detail="Refresh token missing")

    refresh_token = auth_header.split(" ")[1]                        # "Bearer <token>" 중 실제 토큰 부분만 분리

    try:
        payload = decode_refresh_token(refresh_token)                # Refresh Token 복호화 및 검증
        new_access_token = create_access_token(payload.get("sub"))   # payload 내 sub(사용자 id)로 새 Access Token 발급
        return {"access_token": new_access_token, "token_type": "bearer"} # 새 Access Token 반환
    except Exception:                                                # 복호화 실패, 만료, 위조 등 모든 예외 처리
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token") # 401 Unauthorized 응답
