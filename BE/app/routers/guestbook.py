"""
===============================================================
📘 [guestbook.py] 방명록(Guestbook) CRUD 라우터
---------------------------------------------------------------
이 파일은 FastAPI의 APIRouter를 사용하여 `/guestbooks` 하위의 
방명록 관련 CRUD(Create, Read, Update, Delete) 기능을 제공한다.

✅ 주요 기능 요약
1. **get_current_user()**
   - Authorization 헤더의 Bearer 토큰을 디코딩하여 현재 로그인한 사용자를 DB에서 조회.
   - 유효하지 않거나 만료된 토큰은 예외 처리.

2. **GET /**  
   - 전체 방명록 목록 조회 (인증 불필요)

3. **POST /**  
   - 로그인한 사용자만 방명록 작성 가능.
   - 토큰에서 추출한 사용자 ID를 기반으로 user_id를 저장.

4. **PUT /{guestbook_id}**  
   - 작성자 본인만 수정 가능 (user_id 검증)

5. **DELETE /{guestbook_id}**  
   - 작성자 본인만 삭제 가능 (user_id 검증)

✅ 인증 흐름
1️⃣ HTTPBearer → Authorization 헤더에서 토큰 추출  
2️⃣ jwt.decode() → SECRET_KEY로 토큰 검증  
3️⃣ payload의 sub(사용자 ID) 추출  
4️⃣ DB에서 해당 사용자 객체(User) 조회  

✅ 반환 형태
- 각 요청에 대해 JSON 응답 반환
- 실패 시 HTTPException (401, 403, 404 등)

===============================================================
"""

from fastapi import APIRouter, Depends, HTTPException, status               # 라우팅, 의존성 주입, 예외 처리 관련 FastAPI 모듈
from sqlalchemy.orm import Session                                          # SQLAlchemy 세션 (DB 접근용)
from app.db import get_db                                                   # DB 세션 의존성
from app.models import Guestbook, User                                      # ORM 모델 (Guestbook, User)
from app.auth.tokens import jwt, SECRET_KEY, ALGORITHM                      # JWT 모듈과 설정값 (복호화에 사용)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials       # Bearer 토큰 추출을 위한 보안 모듈

# ✅ 라우터 인스턴스 생성
router = APIRouter(tags=["Guestbook"])                # 모든 엔드포인트에 "/guestbooks" 접두어 추가

# ✅ HTTPBearer 스킴 생성 (Authorization 헤더 파싱용)
security = HTTPBearer()

# -------------------------
# 1️⃣ 현재 사용자 추출 유틸
# -------------------------
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),          # Authorization 헤더의 Bearer 토큰을 자동 추출
    db: Session = Depends(get_db)                                           # DB 세션을 의존성으로 주입
):
    """
    ✅ 현재 로그인한 사용자 조회
    - Authorization: Bearer <access_token> 형식의 토큰을 받아 decode 수행.
    - payload에서 sub(사용자 ID) 추출 후 DB 조회.
    - 존재하지 않거나 토큰이 만료/위조된 경우 예외 발생.
    """
    token = credentials.credentials                                         # Authorization 헤더에서 실제 토큰 문자열만 추출
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])     # 토큰 복호화 (서명 검증 포함)
        user_id = int(payload.get("sub"))                                   # payload의 'sub' 필드에서 사용자 ID 추출
        user = db.query(User).filter(User.id == user_id).first()            # DB에서 해당 사용자 조회
        if not user:                                                        # 사용자 존재하지 않으면
            raise HTTPException(status_code=404, detail="User not found")
        return user                                                         # ✅ 정상적인 사용자 객체 반환
    except jwt.ExpiredSignatureError:                                       # 토큰이 만료된 경우
        raise HTTPException(status_code=401, detail="Access token expired")
    except jwt.JWTError:                                                    # 서명 오류, 위조, 구조 오류 등
        raise HTTPException(status_code=401, detail="Invalid token")


# -------------------------
# 2️⃣ 전체 목록 조회
# -------------------------
@router.get("/")
def get_guestbooks(db: Session = Depends(get_db)):
    """
    ✅ 모든 방명록 조회 (인증 불필요)
    - DB의 guestbooks 테이블 전체 데이터를 조회하여 반환.
    """
    guestbooks = db.query(Guestbook).all()                                  # 모든 방명록 레코드 조회
    return guestbooks                                                       # ORM 객체 리스트를 JSON 형태로 반환


# -------------------------
# 3️⃣ 글 작성 (로그인 필요)
# -------------------------
@router.post("/")
def create_guestbook(
    title: str,
    content: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)                          # 인증된 사용자만 접근 가능
):
    """
    ✅ 방명록 작성
    - 로그인한 사용자(current_user)가 작성자로 등록됨.
    - title, content를 받아 Guestbook 테이블에 추가.
    """
    guestbook = Guestbook(
        title=title,
        content=content,
        user_id=current_user.id                                             # 현재 로그인한 사용자의 ID 저장
    )
    db.add(guestbook)                                                       # 세션에 INSERT 대기열 추가
    db.commit()                                                             # 커밋 → 실제 DB 반영
    db.refresh(guestbook)                                                   # 새로 생성된 객체를 최신 상태로 갱신 (id 할당됨)
    return {"msg": "Guestbook created", "id": guestbook.id}                 # 생성 완료 메시지와 ID 반환


# -------------------------
# 4️⃣ 글 수정 (작성자만)
# -------------------------
@router.put("/{guestbook_id}")
def update_guestbook(
    guestbook_id: int,
    title: str,
    content: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)                          # 현재 로그인한 사용자 정보
):
    """
    ✅ 방명록 수정
    - guestbook_id로 해당 글을 조회.
    - 작성자 본인(user_id 일치)만 수정 가능.
    """
    guestbook = db.query(Guestbook).filter(Guestbook.id == guestbook_id).first()  # 수정할 글 조회
    if not guestbook:                                                      # 글이 없을 경우
        raise HTTPException(status_code=404, detail="Guestbook not found")
    if guestbook.user_id != current_user.id:                               # 현재 사용자와 작성자가 다를 경우
        raise HTTPException(status_code=403, detail="Permission denied")   # 403 Forbidden 반환

    guestbook.title = title                                                # 제목 수정
    guestbook.content = content                                            # 내용 수정
    db.commit()                                                            # 변경사항 DB 반영
    return {"msg": "Guestbook updated"}                                    # 성공 메시지 반환


# -------------------------
# 5️⃣ 글 삭제 (작성자만)
# -------------------------
@router.delete("/{guestbook_id}")
def delete_guestbook(
    guestbook_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)                         # 현재 로그인한 사용자
):
    """
    ✅ 방명록 삭제
    - guestbook_id로 글 조회 후, 작성자만 삭제 가능.
    - 삭제 후 DB 커밋.
    """
    guestbook = db.query(Guestbook).filter(Guestbook.id == guestbook_id).first()  # 삭제할 글 조회
    if not guestbook:
        raise HTTPException(status_code=404, detail="Guestbook not found")
    if guestbook.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Permission denied")

    db.delete(guestbook)                                                   # 삭제 명령
    db.commit()                                                            # 실제 DB 반영
    return {"msg": "Guestbook deleted"}                                    # 성공 메시지 반환
