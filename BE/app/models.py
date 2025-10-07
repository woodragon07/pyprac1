"""
===============================================================
📘 [models.py] SQLAlchemy ORM 모델 정의 파일
---------------------------------------------------------------
이 파일은 데이터베이스 테이블 구조를 ORM(Object Relational Mapping) 방식으로 정의하는 곳이다.

✅ 주요 역할
1. `User` 테이블 정의:
   - 회원 정보(username, password, nickname 등)를 저장한다.
   - 각 필드는 SQLAlchemy의 `Column` 클래스를 사용해 컬럼으로 정의된다.
   - `created_at`은 자동으로 생성 시각을 기록하도록 설정.

2. `Guestbook` 테이블 정의:
   - 방명록의 제목(title), 내용(content), 작성자(user_id)를 저장한다.
   - `ForeignKey`를 사용해 User 테이블과 연결한다 (user_id → users.id).
   - `relationship()`으로 SQLAlchemy ORM 수준에서 User 객체와 연동.
     즉, Guestbook.user로 작성자 객체에 접근 가능하게 해준다.

✅ 전체 흐름
- `Base`(app.db에서 생성된 공통 부모 클래스)를 상속받음 → SQLAlchemy가 메타데이터로 인식.
- `__tablename__`으로 실제 DB 테이블 이름 지정.
- `Column`으로 각 필드를 정의 (자료형, 제약조건, 자동생성 등).
- 모델 정의 후 app.db의 Base.metadata.create_all() 호출 시 실제 MySQL 테이블이 자동 생성됨.

===============================================================
"""

from sqlalchemy import Column, Integer, String, DateTime       # 테이블 컬럼을 정의하기 위한 기본 자료형 및 클래스들
from sqlalchemy.sql import func                                # DB 함수(func.now() 등)를 사용하기 위한 SQLAlchemy 모듈
from app.db import Base, engine                                # Base(ORM 부모 클래스)와 DB 엔진 불러오기

# ✅ User 테이블 정의
class User(Base):                                              # SQLAlchemy 모델 클래스. Base를 상속해야 ORM으로 인식됨.
    __tablename__ = "users"                                    # 실제 DB에 생성될 테이블 이름 (users)

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    """
    사용자 고유 ID (Primary Key)
    - Integer 타입
    - 자동 증가(autoincrement=True)
    - index=True로 빠른 검색 가능
    """

    username = Column(String(255), unique=True, nullable=False)
    """
    사용자 로그인용 ID
    - 최대 255자 문자열
    - unique=True → 중복 불가
    - nullable=False → 반드시 입력되어야 함
    """

    password = Column(String(255), nullable=False)
    """
    비밀번호 해시값 저장
    - 평문이 아닌 bcrypt 등을 이용한 해시 문자열이 저장됨
    """

    nickname = Column(String(100), nullable=False)
    """
    닉네임
    - 화면 표시용 이름
    - 100자 제한
    """

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    """
    회원가입 시각
    - DateTime 필드
    - timezone=True → 타임존 정보 포함
    - server_default=func.now() → DB 서버 시각 기준으로 자동 기록됨
    """


# ---------------------------------------------------------------
# 방명록(Guestbook) 테이블 정의
# ---------------------------------------------------------------
from sqlalchemy import ForeignKey, Text                        # 외래키(FK)와 Text 자료형 불러오기
from sqlalchemy.orm import relationship                         # 관계형 매핑을 위한 ORM 기능 불러오기

# ✅ Guestbook 테이블 정의
class Guestbook(Base):                                          # ORM 모델 클래스 (방명록)
    __tablename__ = "guestbooks"                                # 실제 DB 테이블 이름

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    """
    방명록 글 고유 ID (Primary Key)
    - Integer 타입
    - 자동 증가
    - index=True → 검색 성능 향상
    """

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    """
    작성자 ID
    - users 테이블의 id를 참조 (ForeignKey)
    - nullable=False → 반드시 어떤 사용자에 의해 작성되어야 함
    - ForeignKey("users.id") → User 모델과의 관계 설정
    """

    title = Column(String(255), nullable=False)
    """
    방명록 제목
    - 최대 255자 문자열
    - 필수 입력(nullable=False)
    """

    content = Column(Text, nullable=False)
    """
    방명록 본문 내용
    - 길이 제한 없는 텍스트 타입(Text)
    - nullable=False → 반드시 입력 필요
    """

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    """
    작성 일시
    - 서버 시각 기준 자동 저장
    """

    # ✅ User 모델과의 관계 설정
    user = relationship("User", backref="guestbooks")
    """
    ORM 관계 설정
    - Guestbook.user → User 객체에 접근 가능
    - User.guestbooks → 해당 사용자가 작성한 모든 방명록 리스트에 접근 가능
    - backref="guestbooks"는 User 모델에 guestbooks 속성을 자동 생성해 양방향 관계 형성
    """
