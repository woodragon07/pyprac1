"""
===============================================================
📘 [hashing.py] 비밀번호 해싱 및 검증 모듈
---------------------------------------------------------------
이 파일은 사용자의 평문 비밀번호를 안전하게 저장하고 인증 시 검증하기 위한 bcrypt 기반 유틸리티 함수들을 정의한다.

✅ 주요 기능 요약
1. `hash_password()`  
   - 사용자가 입력한 평문 비밀번호를 bcrypt 알고리즘으로 해싱하여 문자열로 반환한다.
   - bcrypt는 단방향 해시 함수로, 해시된 결과를 복호화할 수 없으며, 매번 다른 솔트(salt)가 자동 추가된다.
   - 결과적으로 같은 비밀번호라도 해시 결과가 항상 달라지므로 보안성이 높다.

2. `verify_password()`  
   - 로그인 시 입력된 평문 비밀번호를 bcrypt로 재검증한다.
   - bcrypt.checkpw() 함수로 입력값과 DB에 저장된 해시값을 비교한다.
   - 일치하면 True, 틀리면 False를 반환한다.

✅ bcrypt 작동 원리 요약
- bcrypt.gensalt() → 무작위 솔트를 생성
- bcrypt.hashpw(비밀번호, 솔트) → 솔트를 포함한 해시 생성
- bcrypt.checkpw(입력비밀번호, 해시) → 같은 솔트로 비교하여 일치 여부 판단

===============================================================
"""

import bcrypt   # bcrypt 모듈은 비밀번호를 단방향 해시 처리하는 데 사용됨 (보안성 높은 암호화 알고리즘)

def hash_password(plain_password: str) -> str:
    """평문 비밀번호를 bcrypt로 해시."""
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt())
    """
    ✅ bcrypt.hashpw() 동작 설명
    - 첫 번째 인자: 평문 비밀번호를 바이트(bytes)로 인코딩해야 함 → 문자열을 직접 처리할 수 없기 때문.
      예: "mypassword" → b"mypassword"
    - 두 번째 인자: bcrypt.gensalt()는 무작위 솔트를 생성 (기본적으로 12 라운드 비용 인자 포함)
    - bcrypt는 내부적으로 솔트를 해시 결과에 포함시켜, 같은 비밀번호라도 결과값이 매번 다름.
    - 반환값: bytes 타입의 해시 문자열 (예: b"$2b$12$YwSPZQWkEK7LzX/2xYQ4gOTEX3lHj5iExPohgwYfEChp8rPBiPLcK")
    """

    return hashed.decode("utf-8")  
    
    """
    ✅ decode("utf-8")
    - bcrypt.hashpw()의 결과는 bytes 타입이므로, 이를 문자열로 변환해야 DB에 저장 가능.
    - decode()는 bytes → str 로 변환 (예: b"..." → "$2b$12$...")
    """


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """비밀번호 검증."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
        
        """
        ✅ bcrypt.checkpw() 동작 설명
        - 첫 번째 인자: 로그인 시 입력한 평문 비밀번호 (bytes 형태로 인코딩)
        - 두 번째 인자: DB에 저장된 해시 비밀번호 (마찬가지로 bytes로 인코딩)
        - bcrypt는 저장된 해시 안의 솔트를 자동 추출해 같은 방식으로 재연산 후 비교함.
        - 결과: 일치(True) / 불일치(False)
        """
    except Exception:
        return False
        """
        ✅ 예외 처리
        - 인코딩 문제나 잘못된 해시 포맷 등으로 비교가 실패할 경우 False 반환.
        - 이 방식은 보안상 안전한 실패(safe failure) 패턴.
        """
