"""서버 수명 관리: 켜질 때 한 번 준비하고, 꺼질 때 정리한다."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.services.category_service import load_categories
from rag.chain import build_rag_chain
from rag.config import TOP_K
from rag.store import get_vectorstore


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """벡터 DB와 체인을 한 번만 만들고, 종료할 때 Qdrant를 닫는다.

    동작 과정:
        1. 서버 시작: 저장소를 열고 체인과 분류 목록을 만들어 app.state에 둔다.
        2. yield: 서버가 요청을 처리한다.
        3. 서버 종료: Qdrant 클라이언트를 닫는다.

    매개 변수:
        app (FastAPI): 준비한 객체를 담아 둘 앱

    반환값:
        AsyncIterator[None]: FastAPI가 사용하는 컨텍스트
    """
    store = get_vectorstore()
    try:
        app.state.chain = build_rag_chain(store, TOP_K)
        app.state.categories = load_categories(store)
        yield
    finally:
        store.client.close()
