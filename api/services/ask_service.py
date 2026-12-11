"""질문 처리 서비스: 체인을 호출하고 출처를 검사한다."""

from langchain_core.documents import Document
from langchain_core.runnables import Runnable

from api.schemas.ask import AskRequest, AskResponse, Source


def filter_sources(source_ids: list[str], docs: list[Document]) -> list[Source]:
    """LLM이 적은 출처 중 실제로 검색된 FAQ만 남긴다.

    동작 과정:
        1. 검색된 FAQ의 {번호: 제목} 사전을 만든다.
        2. LLM이 적은 번호에서 중복을 없앤다 (순서는 유지).
        3. 사전에 있는 번호만 Source로 바꾸고, 나머지는 버린다.

    매개 변수:
        source_ids (list[str]): LLM이 sources에 적은 FAQ 번호
        docs (list[Document]): 검색된 FAQ 청크 목록

    반환값:
        list[Source]: 번호와 제목이 담긴 근거 목록
    """
    titles: dict[str, str] = {
        doc.metadata["faq_id"]: doc.metadata["title"] for doc in docs
    }
    return [
        Source(faq_id=faq_id, title=titles[faq_id])
        for faq_id in dict.fromkeys(source_ids)
        if faq_id in titles
    ]


def answer_question(chain: Runnable[dict, dict], request: AskRequest) -> AskResponse:
    """질문을 RAG 체인에 넣고 응답 모델로 바꾼다.

    매개 변수:
        chain (Runnable[dict, dict]): build_rag_chain()이 만든 체인
        request (AskRequest): 질문과 분류

    반환값:
        AskResponse: 답변과 검사를 통과한 출처
    """
    result: dict = chain.invoke(
        {"question": request.question, "category": request.category}
    )
    return AskResponse(
        answer=result["answer"].answer,
        sources=filter_sources(result["answer"].sources, result["docs"]),
    )
