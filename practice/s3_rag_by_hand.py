"""3단계 확인 스크립트: 체인 없이 RAG를 직접 만든다 (검색 → 조립 → 답변).

실행: uv run python -m practice.s3_rag_by_hand
"""

import sys

from langchain_core.documents import Document

from practice.s3_prompt import build_messages
from rag.config import TOP_K
from rag.llm import FaqAnswer, get_structured_llm
from rag.store import get_vectorstore


def ask(question: str, show_prompt: bool = False) -> tuple[list[Document], FaqAnswer]:
    """질문에 FAQ를 근거로 답한다.

    동작 과정:
        1. get_vectorstore()로 저장소를 열어 질문과 가까운 FAQ를 k개 찾는다.
        2. 찾은 FAQ를 시스템 프롬프트에 붙여 메시지를 조립한다.
        3. 모델을 호출해 FaqAnswer 형식으로 답을 받는다.

    매개 변수:
        question (str): 사용자의 질문
        show_prompt (bool): True면 조립된 프롬프트 전체를 출력한다.

    반환값:
        tuple[list[Document], FaqAnswer]: (검색된 FAQ 목록, 모델의 답)
    """
    # ① 검색
    store = get_vectorstore()
    try:
        documents: list[Document] = store.similarity_search(question, k=TOP_K)
    finally:
        store.client.close()

    # ② 메시지 조립
    messages = build_messages(question, documents)
    if show_prompt:
        print("===== 조립된 프롬프트 =====")
        for message in messages:
            print(f"--- {message.type} ---\n{message.content}")
        print("===========================")

    # ③ 답 받기
    answer: FaqAnswer = get_structured_llm().invoke(messages)
    return documents, answer


def main() -> None:
    """질문 세 개를 차례로 묻고 검색 결과, 답, 출처를 출력한다.

    매개 변수:
        없음

    반환값:
        None
    """
    sys.stdout.reconfigure(encoding="utf-8")
    questions: list[str] = [
        "VPN 접속할 때 OTP가 틀렸다고 나와",
        "집에서 일하는 날 전자결재를 하려면 뭐가 필요해?",
        "법인카드 한도가 얼마야?",
    ]
    for index, question in enumerate(questions):
        # 프롬프트 전체는 첫 질문만 출력한다.
        documents, result = ask(question, show_prompt=index == 0)
        print(f"\n질문: {question}")
        print(f"  검색된 FAQ: {[d.metadata['faq_id'] for d in documents]}")
        print(f"  답: {result.answer}")
        print(f"  출처: {result.sources}")


if __name__ == "__main__":
    main()
