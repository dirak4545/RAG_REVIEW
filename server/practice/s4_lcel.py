"""4단계 확인 스크립트: LCEL로 만든 RAG 체인을 확인한다.

실행: uv run python -m practice.s4_lcel
"""

import sys

from rag.chain import build_rag_chain
from rag.config import TOP_K
from rag.store import get_vectorstore


def main() -> None:
    """체인 그림을 출력하고 질문 세 개를 한꺼번에 실행한다.

    동작 과정:
        1. 저장소를 열고 체인을 만든다.
        2. 체인의 구조를 그림으로 출력한다.
        3. chain.batch로 세 질문을 실행해 결과를 출력한다.
        4. 저장소를 닫는다.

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
    store = get_vectorstore()
    try:
        chain = build_rag_chain(store, TOP_K)

        print("[1] 체인 그림")
        chain.get_graph().print_ascii()

        print("\n[2] chain.batch 결과")
        # 입력: list[dict], 결과: 같은 순서의 list[dict]
        results: list[dict] = chain.batch([{"question": q} for q in questions])
        for result in results:
            print(f"\n질문: {result['question']}")
            print(f"  결과 키: {list(result.keys())}")
            print(f"  검색된 faq_id: {[d.metadata['faq_id'] for d in result['docs']]}")
            print(f"  answer: {result['answer'].answer}")
            print(f"  sources: {result['answer'].sources}")
    finally:
        store.client.close()


if __name__ == "__main__":
    main()
