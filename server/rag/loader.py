"""불러오기 모듈: FAQ 마크다운 파일을 Document 목록으로 읽는다."""

import re
from pathlib import Path

from langchain_core.documents import Document

from rag.config import FAQ_PATH

# "### FAQ-001 제목" 형태의 줄에서 번호와 제목을 꺼내는 정규식
FAQ_HEADING = re.compile(r"^### (FAQ-\d+) (.+)$")


def load_faq(path: Path = FAQ_PATH) -> list[Document]:
    """FAQ 파일을 읽어 FAQ 항목 하나당 Document 하나를 만든다.

    동작 과정:
        1. 파일을 UTF-8로 읽는다 (utf-8-sig는 파일 앞의 BOM도 제거한다).
        2. 한 줄씩 보면서 "## " 줄은 분류(category)로 기억한다.
        3. "### FAQ-번호 제목" 줄을 만나면 새 항목을 시작한다.
        4. 그 아래 줄들은 현재 항목의 본문으로 모은다.
        5. 모은 항목들을 Document로 바꾼다.

    매개 변수:
        path (Path): FAQ 마크다운 파일 경로. 기본값은 .env의 FAQ_PATH

    반환값:
        list[Document]: 각 Document의 구성
            page_content (str): "FAQ-번호 제목"과 본문
            metadata (dict[str, str]): faq_id, title, category, source
    """
    text: str = path.read_text(encoding="utf-8-sig")

    category: str = ""
    # 항목 목록. 각 항목은 (메타데이터, 본문 줄 목록)
    items: list[tuple[dict[str, str], list[str]]] = []
    # 지금 본문을 모으는 중인 줄 목록. 항목 밖이면 None
    body: list[str] | None = None

    for line in text.splitlines():
        heading = FAQ_HEADING.match(line)
        if heading:
            faq_id, title = heading.group(1), heading.group(2).strip()
            metadata = {
                "faq_id": faq_id,
                "title": title,
                "category": category,
                "source": path.name,
            }
            body = [f"{faq_id} {title}"]
            items.append((metadata, body))
        elif line.startswith("## "):
            # 새 분류가 시작되면 이전 항목은 끝난 것이다.
            category = line.removeprefix("## ").strip()
            body = None
        elif body is not None:
            body.append(line)

    return [
        Document(page_content="\n".join(lines).strip(), metadata=metadata)
        for metadata, lines in items
    ]
