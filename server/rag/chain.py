"""체인 모듈: 검색 → 문맥 조립 → 답변을 LCEL 체인으로 연결한다."""

from typing import Any

from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable, RunnableLambda, RunnablePassthrough
from langchain_qdrant import QdrantVectorStore
from qdrant_client import models

from rag.llm import get_structured_llm

# FAQ에 답이 없을 때 쓰는 정해진 문구
NOT_FOUND = "FAQ에서 찾을 수 없습니다. 헬프데스크(내선 2580)로 문의해 주세요."

SYSTEM_PROMPT = """당신은 에이랩 IT 헬프데스크 FAQ 챗봇입니다.

규칙:
1. 아래 FAQ에 있는 내용만 근거로 답합니다.
2. 답에 쓴 FAQ 번호(예: FAQ-201)를 sources에 적습니다.
3. FAQ에 답이 없으면 지어내지 말고, answer에 "{not_found}"라고만 답하고 \
sources는 빈 목록으로 둡니다.

[FAQ]
{context}"""

# {context}, {question}은 실행할 때 채우고, {not_found}는 미리 채워 둔다.
PROMPT = ChatPromptTemplate.from_messages(
    [("system", SYSTEM_PROMPT), ("human", "{question}")]
).partial(not_found=NOT_FOUND)


def format_docs(docs: list[Document]) -> str:
    """검색된 FAQ들을 하나의 글로 합친다.

    매개 변수:
        docs (list[Document]): 검색된 FAQ 청크 목록

    반환값:
        str: 청크 내용을 빈 줄로 이어 붙인 문맥
    """
    return "\n\n".join(doc.page_content for doc in docs)


def category_filter(category: str | None) -> models.Filter | None:
    """분류가 주어지면 그 분류만 검색하는 Qdrant 필터를 만든다.

    매개 변수:
        category (str | None): 분류 이름. 예: "장비"

    반환값:
        models.Filter | None: metadata.category 필터. 분류가 없으면 None
    """
    if not category:
        return None
    condition = models.FieldCondition(
        key="metadata.category", match=models.MatchValue(value=category)
    )
    return models.Filter(must=[condition])


def build_rag_chain(store: QdrantVectorStore, k: int) -> Runnable[dict, dict]:
    """RAG 체인을 만든다.

    동작 과정 (단계마다 입력 dict에 키를 하나씩 덧붙인다):
        1. docs: 질문(과 분류)으로 FAQ를 k개 검색한다.
        2. context: 검색된 FAQ를 하나의 글로 합친다.
        3. answer: 프롬프트를 채워 모델을 호출하고 FaqAnswer를 받는다.

    매개 변수:
        store (QdrantVectorStore): 검색할 벡터 저장소
        k (int): 검색할 FAQ 개수

    반환값:
        Runnable[dict, dict]:
            입력: {"question": str, "category": str (선택)}
            출력: 입력 키 + docs(list[Document]), context(str), answer(FaqAnswer)
    """

    def retrieve(inputs: dict[str, Any]) -> list[Document]:
        """입력 dict의 질문과 분류로 FAQ를 검색한다."""
        return store.similarity_search(
            inputs["question"],
            k=k,
            filter=category_filter(inputs.get("category")),
        )

    return (
        RunnablePassthrough.assign(docs=RunnableLambda(retrieve))
        .assign(context=lambda x: format_docs(x["docs"]))
        .assign(answer=PROMPT | get_structured_llm())
    )
