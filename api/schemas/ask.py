"""요청·응답 스키마: API가 주고받는 데이터의 형태를 정의한다."""

from typing import Annotated

from pydantic import BaseModel, StringConstraints

# 앞뒤 공백을 지운 뒤 1글자 이상이어야 하는 문자열. 어기면 422 응답이 나간다.
Question = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class AskRequest(BaseModel):
    """POST /ask 요청.

    필드:
        question (str): 사용자의 질문. 빈 문자열이나 공백만 있으면 거절한다.
        category (str | None): 이 분류 안에서만 검색. 없으면 전체 검색
    """

    question: Question
    category: str | None = None


class Source(BaseModel):
    """답의 근거가 된 FAQ 하나.

    필드:
        faq_id (str): FAQ 번호. 예: "FAQ-202"
        title (str): FAQ 질문 제목
    """

    faq_id: str
    title: str


class AskResponse(BaseModel):
    """POST /ask 응답.

    필드:
        answer (str): 답변
        sources (list[Source]): 근거 FAQ 목록. 근거가 없으면 빈 목록
    """

    answer: str
    sources: list[Source]


class CategoriesResponse(BaseModel):
    """GET /categories 응답.

    필드:
        categories (list[str]): 분류 이름 목록
    """

    categories: list[str]
