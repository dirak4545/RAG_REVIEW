"""2단계 확인 스크립트: Qdrant에 저장된 FAQ를 확인하고 검색한다.

실행: uv run python -m practice.s2_qdrant
"""

import sys

from langchain_qdrant import QdrantVectorStore
from qdrant_client import models

from rag.config import COLLECTION_NAME, TOP_K
from rag.store import get_vectorstore


def print_info(store: QdrantVectorStore) -> None:
    """저장된 개수와 벡터 설정을 출력한다.

    매개 변수:
        store (QdrantVectorStore): 확인할 저장소

    반환값:
        None
    """
    count: int = store.client.count(COLLECTION_NAME).count
    vectors = store.client.get_collection(COLLECTION_NAME).config.params.vectors
    print(f"[1] 저장된 개수: {count}개")
    print(f"    벡터 차원: {vectors.size}, 거리 방식: {vectors.distance.value}")


def print_search(
    store: QdrantVectorStore, query: str, category: str | None = None
) -> None:
    """질문을 검색해 FAQ 번호, 제목, 점수를 출력한다.

    매개 변수:
        store (QdrantVectorStore): 검색할 저장소
        query (str): 검색 질문
        category (str | None): 지정하면 이 분류의 FAQ 안에서만 검색

    반환값:
        None
    """
    search_filter: models.Filter | None = None
    if category:
        # LangChain은 메타데이터를 "metadata" 아래에 저장한다.
        condition = models.FieldCondition(
            key="metadata.category", match=models.MatchValue(value=category)
        )
        search_filter = models.Filter(must=[condition])

    label: str = f" (분류: {category})" if category else ""
    print(f'\n질문: "{query}"{label}')
    # 결과: list[tuple[Document, float]], 코사인 점수는 높을수록 비슷하다.
    results = store.similarity_search_with_score(query, k=TOP_K, filter=search_filter)
    for doc, score in results:
        print(f"  {score:.4f}  {doc.metadata['faq_id']}  {doc.metadata['title']}")


def main() -> None:
    """저장소를 열어 정보 출력과 검색을 하고 닫는다.

    매개 변수:
        없음

    반환값:
        None
    """
    sys.stdout.reconfigure(encoding="utf-8")
    store: QdrantVectorStore = get_vectorstore()
    try:
        print_info(store)
        print("\n[2] 검색")
        print_search(store, "VPN 프로그램 어디서 받아?")
        print_search(store, "VPN 연결이 계속 실패해")
        print("\n[3] 분류 필터 검색")
        print_search(store, "바꿔 줘", category="장비")
    finally:
        # 로컬 모드는 한 번에 하나만 열 수 있으므로 반드시 닫는다.
        store.client.close()


if __name__ == "__main__":
    main()
