"""1단계 비교 모듈: 두 분할 방법의 결과를 나란히 보여 주고 검증한다."""

from langchain_core.documents import Document


def print_comparison(recursive: list[Document], by_faq: list[Document]) -> None:
    """두 방법의 청크 수, 가장 긴 청크, 메타데이터를 나란히 출력한다.

    매개 변수:
        recursive (list[Document]): A안 (RecursiveCharacterTextSplitter) 청크 목록
        by_faq (list[Document]): B안 (split_by_faq) 청크 목록

    반환값:
        None
    """
    print("\n[3] 두 방법 비교")
    for name, chunks in (("A. Recursive", recursive), ("B. split_by_faq", by_faq)):
        longest: int = max(len(c.page_content) for c in chunks)
        print(f"\n{name}: 청크 {len(chunks)}개, 가장 긴 청크 {longest}자")
        for chunk in chunks[7:10]:  # 분류가 보이는 VPN 항목 몇 개
            print(f"  {chunk.metadata}")

    # 같은 FAQ(FAQ-201)의 내용 앞부분을 비교한다.
    for name, chunks in (("A", recursive), ("B", by_faq)):
        sample = next(c for c in chunks if c.metadata["faq_id"] == "FAQ-201")
        print(f"\n--- {name}의 FAQ-201 ---\n{sample.page_content[:80]}...")


def verify(chunks: list[Document], text: str) -> bool:
    """split_by_faq()의 결과가 요건을 지키는지 검사한다.

    매개 변수:
        chunks (list[Document]): split_by_faq()가 만든 청크 목록
        text (str): FAQ 원문

    반환값:
        bool: 모든 검사를 통과하면 True
    """
    lines: list[str] = text.splitlines()
    faq_count: int = sum(line.startswith("### FAQ-") for line in lines)
    ids: set[str] = {c.metadata["faq_id"] for c in chunks}

    # 검사 이름(str) -> 통과 여부(bool)
    checks: dict[str, bool] = {
        "FAQ 하나 = 청크 하나": len(chunks) == len(ids) == faq_count,
        "머리말이 버려짐": not any("관리부서" in c.page_content for c in chunks),
        "분류 제목이 청크에 섞이지 않음": not any(
            line.startswith("## ")
            for c in chunks
            for line in c.page_content.splitlines()
        ),
        "메타데이터가 faq_id, title, category": all(
            set(c.metadata) == {"faq_id", "title", "category"}
            and all(c.metadata.values())
            for c in chunks
        ),
        "내용이 [분류] ### FAQ-번호로 시작": all(
            c.page_content.startswith(
                f"[{c.metadata['category']}] ### {c.metadata['faq_id']} "
            )
            for c in chunks
        ),
    }

    print("\n[4] split_by_faq() 검증")
    for name, passed in checks.items():
        print(f"  {'통과' if passed else '실패'}: {name}")
    return all(checks.values())
