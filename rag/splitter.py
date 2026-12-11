"""쪼개기 모듈: Document를 작은 청크로 자른다."""

import re

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# "## " 또는 "### "로 시작하는 줄 바로 앞에서 자르기 위한 정규식
SECTION_START = re.compile(r"^(?=###? )", re.MULTILINE)
# "### FAQ-201 질문 제목"에서 번호와 제목을 꺼내는 정규식
FAQ_TITLE = re.compile(r"### (FAQ-\d+) (.+)")


def split_by_faq(text: str) -> list[Document]:
    """FAQ 원문을 FAQ 하나당 청크 하나로 자른다.

    동작 과정:
        1. 원문을 "##", "###" 제목 줄을 기준으로 구역을 나눈다.
        2. "## 분류" 구역은 청크로 만들지 않고 분류 이름만 기억한다.
           그래서 분류 제목이 앞 FAQ 청크 끝에 붙지 않는다.
        3. FAQ 제목이 아닌 구역(첫 FAQ 앞의 머리말)은 버린다.
        4. FAQ 구역은 앞에 "[분류]"를 붙여 청크로 만든다.

    매개 변수:
        text (str): FAQ 마크다운 파일의 전체 내용

    반환값:
        list[Document]: 각 청크의 구성
            page_content (str): "[분류] ### FAQ-번호 제목"과 본문
            metadata (dict[str, str]): faq_id, title, category
    """
    category: str = ""
    chunks: list[Document] = []

    for section in SECTION_START.split(text):
        first_line: str = section.partition("\n")[0]
        if first_line.startswith("## "):
            category = first_line.removeprefix("## ").strip()
            continue

        match = FAQ_TITLE.match(first_line)
        if match is None:
            continue  # 머리말

        metadata = {
            "faq_id": match.group(1),
            "title": match.group(2).strip(),
            "category": category,
        }
        content: str = f"[{category}] {section.strip()}"
        chunks.append(Document(page_content=content, metadata=metadata))

    return chunks


def split_documents(
    documents: list[Document],
    chunk_size: int = 300,
    chunk_overlap: int = 50,
) -> list[Document]:
    """Document 목록을 청크 목록으로 자른다.

    동작 과정:
        1. 정해진 크기와 겹침으로 분할기를 만든다.
        2. 문단, 줄, 띄어쓰기 순서로 경계를 찾아 chunk_size 이하로 자른다.
        3. 각 청크는 원래 Document의 메타데이터를 그대로 물려받는다.

    매개 변수:
        documents (list[Document]): 자를 Document 목록
        chunk_size (int): 청크 하나의 최대 글자 수
        chunk_overlap (int): 이웃한 청크끼리 겹칠 수 있는 최대 글자 수

    반환값:
        list[Document]: 잘린 청크 목록
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    return splitter.split_documents(documents)
