"""분류 서비스: 저장된 FAQ에서 분류 목록을 뽑는다."""

from langchain_qdrant import QdrantVectorStore

from rag.config import COLLECTION_NAME


def load_categories(store: QdrantVectorStore) -> list[str]:
    """저장소의 FAQ를 훑어 분류 목록을 만든다.

    동작 과정:
        1. 저장된 항목의 메타데이터를 모두 읽는다.
        2. FAQ 번호 순서로 정렬해 문서의 분류 순서를 되살린다.
        3. 분류 이름의 중복을 없앤다.

    매개 변수:
        store (QdrantVectorStore): FAQ가 저장된 벡터 저장소

    반환값:
        list[str]: 분류 이름 목록
    """
    total: int = store.client.count(COLLECTION_NAME).count
    # scroll()의 반환값: (항목 목록, 다음 위치)
    records, _ = store.client.scroll(
        COLLECTION_NAME, limit=max(total, 1), with_payload=True
    )
    metadata: list[dict] = sorted(
        (record.payload["metadata"] for record in records),
        key=lambda item: item["faq_id"],
    )
    return list(dict.fromkeys(item["category"] for item in metadata))
