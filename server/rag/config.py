"""설정 모듈: .env 파일의 값을 읽어 다른 모듈에 제공한다."""

import os
from pathlib import Path

from dotenv import load_dotenv

# 프로젝트 최상위 폴더 (rag/config.py 기준으로 두 단계 위)
BASE_DIR: Path = Path(__file__).resolve().parent.parent

# .env의 값을 환경 변수로 올린다. OPENAI_API_KEY는 라이브러리가 환경 변수에서 직접 읽는다.
load_dotenv(BASE_DIR / ".env")


def get_required(name: str) -> str:
    """필수 환경 변수 값을 읽어 돌려준다.

    동작 과정:
        1. 환경 변수에서 name에 해당하는 값을 찾는다.
        2. 값이 없거나 빈 문자열이면 오류를 낸다.
        3. 값이 있으면 그대로 돌려준다.

    매개 변수:
        name (str): 읽을 환경 변수 이름. 예: "MODEL_NAME"

    반환값:
        str: 환경 변수의 값

    예외:
        RuntimeError: 값이 설정되어 있지 않을 때
    """
    value: str | None = os.getenv(name)
    if not value:
        # 키 값은 출력하지 않고 이름만 알려 준다.
        raise RuntimeError(f".env에 {name} 값을 설정해 주세요.")
    return value


# 사용할 LLM 모델 이름 (str)
MODEL_NAME: str = get_required("MODEL_NAME")
# 임베딩 모델 이름 (str)
EMBEDDING_MODEL: str = get_required("EMBEDDING_MODEL")
# FAQ 문서 경로 (Path): .env의 상대 경로를 프로젝트 폴더 기준으로 바꾼다.
FAQ_PATH: Path = BASE_DIR / get_required("FAQ_PATH")
# Qdrant 로컬 DB 폴더 경로 (Path)
QDRANT_PATH: Path = BASE_DIR / get_required("QDRANT_PATH")
# Qdrant 컬렉션 이름 (str)
COLLECTION_NAME: str = get_required("COLLECTION_NAME")
# 검색해 올 문서 개수 k (int): 환경 변수는 문자열이라 정수로 바꾼다.
TOP_K: int = int(get_required("TOP_K"))

# API 키는 변수에 담지 않고 설정 여부만 확인한다.
get_required("OPENAI_API_KEY")
