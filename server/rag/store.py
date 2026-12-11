"""저장 모듈: FAQ 청크를 Qdrant 로컬 DB에 저장하고 연다."""

import uuid

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient, models

from rag.config import COLLECTION_NAME, EMBEDDING_MODEL, FAQ_PATH, QDRANT_PATH
from rag.splitter import split_by_faq


def get_embeddings() -> OpenAIEmbeddings:
    """임베딩 객체를 만든다. 저장과 검색 모두 이 함수만 사용한다.

    매개 변수:
        없음

    반환값:
        OpenAIEmbeddings: 글자를 벡터(list[float])로 바꾸는 객체
    """
    return OpenAIEmbeddings(model=EMBEDDING_MODEL, check_embedding_ctx_length=False)


def get_vectorstore() -> QdrantVectorStore:
    """FAQ 벡터 저장소를 연다. 없거나 비어 있으면 새로 만든다.

    동작 과정:
        1. 로컬 폴더(QDRANT_PATH)의 Qdrant 클라이언트를 연다.
        2. 컬렉션이 없으면 임베딩 차원에 맞춰 만든다 (거리 방식: 코사인).
        3. 컬렉션이 비어 있으면 FAQ를 읽고, 자르고, 임베딩해서 저장한다.
        4. 이미 데이터가 있으면 저장하지 않고 그대로 연다.

    매개 변수:
        없음

    반환값:
        QdrantVectorStore: 검색에 쓰는 벡터 저장소.
            다 쓰면 반환값.client.close()로 닫아야 한다.
    """
    embeddings = get_embeddings()
    client = QdrantClient(path=str(QDRANT_PATH))
    try:
        if not client.collection_exists(COLLECTION_NAME):
            # 예시 문장을 임베딩해서 벡터의 차원(int)을 알아낸다.
            size: int = len(embeddings.embed_query("차원 확인"))
            client.create_collection(
                COLLECTION_NAME,
                vectors_config=models.VectorParams(
                    size=size, distance=models.Distance.COSINE
                ),
            )

        store = QdrantVectorStore(
            client=client, collection_name=COLLECTION_NAME, embedding=embeddings
        )
        if client.count(COLLECTION_NAME).count == 0:
            _add_faq(store)
        return store
    except Exception:
        # 만드는 중에 실패하면 폴더 잠금이 남지 않게 닫는다.
        client.close()
        raise


def _add_faq(store: QdrantVectorStore) -> None:
    """FAQ를 청크로 잘라 저장소에 넣는다.

    매개 변수:
        store (QdrantVectorStore): 청크를 넣을 저장소

    반환값:
        None
    """
    text: str = FAQ_PATH.read_text(encoding="utf-8-sig")
    chunks: list[Document] = split_by_faq(text)
    # FAQ 번호로 항상 같은 ID(str)를 만들어, 다시 넣어도 덮어쓰게 한다.
    ids: list[str] = [
        str(uuid.uuid5(uuid.NAMESPACE_URL, chunk.metadata["faq_id"]))
        for chunk in chunks
    ]
    store.add_documents(chunks, ids=ids)
    print(f"FAQ {len(chunks)}개를 새로 저장했습니다.")
