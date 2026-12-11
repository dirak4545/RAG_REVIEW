"""1단계 확인 스크립트: FAQ를 읽고 청크로 자른 결과를 확인한다.

실행: uv run python -m practice.s1_split
"""

import sys
from collections import Counter

from langchain_core.documents import Document

from practice.s1_compare import print_comparison, verify
from rag.config import FAQ_PATH
from rag.loader import load_faq
from rag.splitter import split_by_faq, split_documents


def print_documents(documents: list[Document]) -> None:
    """Document의 개수, 글자 수, 메타데이터를 출력한다.

    매개 변수:
        documents (list[Document]): 읽어 온 Document 목록

    반환값:
        None
    """
    total: int = sum(len(doc.page_content) for doc in documents)
    print(f"[1] Document 개수: {len(documents)}개, 전체 글자 수: {total}자")
    for doc in documents:
        print(f"  {len(doc.page_content):4d}자  {doc.metadata}")


def print_chunks(chunks: list[Document]) -> None:
    """청크 수와 일부 청크의 내용을 출력한다.

    동작 과정:
        1. 전체 청크 수를 출력한다.
        2. 두 개 이상으로 나뉜 FAQ를 찾는다.
        3. 처음 두 청크와, 처음으로 나뉜 FAQ의 청크들을 출력한다.

    매개 변수:
        chunks (list[Document]): 잘린 청크 목록

    반환값:
        None
    """
    print(f"\n[2] 청크 수: {len(chunks)}개")

    # FAQ 번호별 청크 개수 (Counter: {faq_id(str): 개수(int)})
    counts = Counter(chunk.metadata["faq_id"] for chunk in chunks)
    split_ids: list[str] = [faq_id for faq_id, n in counts.items() if n > 1]
    print(f"둘 이상으로 나뉜 FAQ: {split_ids}")

    samples: list[Document] = chunks[:2]
    if split_ids:
        samples += [c for c in chunks if c.metadata["faq_id"] == split_ids[0]]

    for chunk in samples:
        print(f"\n--- {chunk.metadata['faq_id']} ({len(chunk.page_content)}자) ---")
        print(chunk.page_content)


def main() -> None:
    """FAQ를 읽고, 자르고, 결과를 출력한다.

    매개 변수:
        없음

    반환값:
        None
    """
    # 출력을 파일이나 다른 프로그램으로 넘겨도 한글이 깨지지 않게 한다.
    sys.stdout.reconfigure(encoding="utf-8")

    documents: list[Document] = load_faq()
    print_documents(documents)
    recursive: list[Document] = split_documents(documents)
    print_chunks(recursive)

    text: str = FAQ_PATH.read_text(encoding="utf-8-sig")
    by_faq: list[Document] = split_by_faq(text)
    print_comparison(recursive, by_faq)
    if not verify(by_faq, text):
        sys.exit(1)


if __name__ == "__main__":
    main()
