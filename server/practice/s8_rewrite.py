"""8단계 확인 스크립트: 질문 재정의가 검색을 개선하는지 평가셋으로 비교한다.

실행: uv run python -m practice.s8_rewrite   (API 서버를 끄고 실행한다)
"""

import json
import sys

from langchain_qdrant import QdrantVectorStore

from practice.s7_eval import EVAL_PATH, TYPE_NAMES
from rag.config import TOP_K
from rag.rewriter import build_rewriter
from rag.store import get_vectorstore


def search_ids(store: QdrantVectorStore, queries: list[str]) -> list[list[str]]:
    """검색어마다 검색된 FAQ 번호 목록을 돌려준다.

    매개 변수:
        store (QdrantVectorStore): 검색할 저장소
        queries (list[str]): 검색어 목록

    반환값:
        list[list[str]]: 검색어와 같은 순서의 FAQ 번호 목록
    """
    return [
        [d.metadata["faq_id"] for d in store.similarity_search(q, k=TOP_K)]
        for q in queries
    ]


def print_score(name: str, cases: list[dict], results: list[list[str]]) -> None:
    """한 검색 방법의 유형별 점수를 출력한다.

    매개 변수:
        name (str): 검색 방법 이름
        cases (list[dict]): 평가 질문 목록
        results (list[list[str]]): 질문별 검색된 FAQ 번호

    반환값:
        None
    """
    print(f"\n{name}")
    for key, label in [*TYPE_NAMES.items(), (None, "전체")]:
        pairs = [(c, f) for c, f in zip(cases, results) if key in (None, c["type"])]
        top1: int = sum(f[0] in c["answer"] for c, f in pairs)
        topk: int = sum(bool(set(f) & set(c["answer"])) for c, f in pairs)
        n: int = len(pairs)
        print(f"  {label}: 1위 {top1}/{n} ({top1 / n:.0%}), 상위 {TOP_K}개 {topk}/{n} ({topk / n:.0%})")


def main() -> None:
    """세 가지 검색 방법의 점수를 비교하고, 달라진 질문을 출력한다.

    매개 변수:
        없음

    반환값:
        None
    """
    sys.stdout.reconfigure(encoding="utf-8")
    all_cases: list[dict] = json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    cases = [c for c in all_cases if c["type"] != "none"]
    originals: list[str] = [c["question"] for c in cases]
    rewritten: list[str] = build_rewriter().batch([{"question": q} for q in originals])
    # 원래 질문의 뜻을 잃지 않도록 두 문장을 이어 붙인 검색어
    combined: list[str] = [f"{o}\n{r}" for o, r in zip(originals, rewritten)]

    store = get_vectorstore()
    try:
        before = search_ids(store, originals)
        only = search_ids(store, rewritten)
        both = search_ids(store, combined)
    finally:
        store.client.close()

    print_score("A. 원래 질문", cases, before)
    print_score("B. 바꾼 질문", cases, only)
    print_score("C. 원래 + 바꾼 질문", cases, both)

    print("\n순위가 달라진 질문 (정답의 순위: A → B → C, '-'는 못 찾음)")
    for case, new, a, b, c in zip(cases, rewritten, before, only, both):
        ranks = [
            next((str(i + 1) for i, f in enumerate(found) if f in case["answer"]), "-")
            for found in (a, b, c)
        ]
        if len(set(ranks)) > 1:
            print(f"  {' → '.join(ranks)}  {case['question']}\n         바꾼 질문: {new}")


if __name__ == "__main__":
    main()
