"""7단계 확인 스크립트: 평가셋으로 지금 챗봇의 성능을 잰다.

실행: uv run python -m practice.s7_eval   (API 서버를 끄고 실행한다)
"""

import json
import sys

from langchain_qdrant import QdrantVectorStore

from rag.chain import NOT_FOUND, build_rag_chain
from rag.config import BASE_DIR, TOP_K
from rag.store import get_vectorstore

EVAL_PATH = BASE_DIR / "data" / "eval_set.json"
# 질문 유형(str) -> 화면에 보여 줄 이름(str)
TYPE_NAMES = {"easy": "쉬운 질문", "paraphrase": "다른 단어 질문"}


def eval_search(store: QdrantVectorStore, cases: list[dict]) -> None:
    """정답 FAQ를 검색이 찾아내는지 잰다.

    동작 과정:
        1. 질문마다 FAQ를 TOP_K개 검색한다.
        2. 정답이 몇 번째에 있는지 확인한다.
        3. 유형별로 1위 비율과 상위 K 안 비율을 출력하고 실패를 모아 보여 준다.

    매개 변수:
        store (QdrantVectorStore): 검색할 저장소
        cases (list[dict]): {"type": str, "question": str, "answer": list[str]}

    반환값:
        None
    """
    # (유형, 질문, 정답 목록, 검색된 번호 목록)
    rows: list[tuple[str, str, list[str], list[str]]] = []
    for case in cases:
        docs = store.similarity_search(case["question"], k=TOP_K)
        found: list[str] = [doc.metadata["faq_id"] for doc in docs]
        rows.append((case["type"], case["question"], case["answer"], found))

    print(f"[1] 검색 성능 (k={TOP_K})")
    groups = [(name, [r for r in rows if r[0] == key]) for key, name in TYPE_NAMES.items()]
    for name, group in [*groups, ("전체", rows)]:
        top1: int = sum(found[0] in answer for _, _, answer, found in group)
        topk: int = sum(bool(set(found) & set(answer)) for _, _, answer, found in group)
        n: int = len(group)
        print(f"  {name}: 1위 {top1}/{n} ({top1 / n:.0%}), 상위 {TOP_K}개 안 {topk}/{n} ({topk / n:.0%})")

    print("\n[2] 정답이 1위가 아닌 질문")
    for _, question, answer, found in rows:
        if found[0] not in answer:
            mark = "순위 밀림" if set(found) & set(answer) else "검색 실패"
            print(f"  [{mark}] {question}\n      정답 {answer} / 검색 {found}")


def eval_not_found(store: QdrantVectorStore, cases: list[dict]) -> None:
    """FAQ에 없는 질문에 정해진 문구로 답하는지 잰다.

    매개 변수:
        store (QdrantVectorStore): 검색할 저장소
        cases (list[dict]): FAQ에 답이 없는 질문 목록

    반환값:
        None
    """
    chain = build_rag_chain(store, TOP_K)
    results: list[dict] = chain.batch([{"question": c["question"]} for c in cases])
    passed: int = sum(NOT_FOUND in r["answer"].answer for r in results)
    print(f"\n[3] FAQ에 없는 질문을 거절: {passed}/{len(results)}")
    for result in results:
        if NOT_FOUND not in result["answer"].answer:
            print(f"  실패: {result['question']} → {result['answer'].answer}")


def main() -> None:
    """평가셋을 읽어 검색과 거절 성능을 출력한다.

    매개 변수:
        없음

    반환값:
        None
    """
    sys.stdout.reconfigure(encoding="utf-8")
    cases: list[dict] = json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    store = get_vectorstore()
    try:
        eval_search(store, [c for c in cases if c["type"] != "none"])
        eval_not_found(store, [c for c in cases if c["type"] == "none"])
    finally:
        store.client.close()


if __name__ == "__main__":
    main()
