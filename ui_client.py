"""화면에서 FAQ API를 부르는 모듈."""

import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

# API 서버 주소 (str). .env의 API_URL에서 읽는다.
API_URL: str = os.getenv("API_URL", "")

SERVER_OFF = (
    "API 서버에 연결할 수 없습니다. 터미널에서 "
    "`uv run uvicorn api.main:app`으로 서버를 켠 뒤 새로고침해 주세요."
)


class ApiError(Exception):
    """API 호출 실패. 메시지는 화면에 그대로 보여 줄 수 있는 문장이다."""


def _request(method: str, path: str, **kwargs: object) -> dict:
    """API를 호출하고 JSON 응답을 돌려준다.

    매개 변수:
        method (str): HTTP 방식. "GET" 또는 "POST"
        path (str): 경로. 예: "/ask"
        **kwargs (object): httpx에 그대로 넘길 인자 (json 등)

    반환값:
        dict: 응답 본문

    예외:
        ApiError: 서버가 꺼져 있거나 오류 응답을 받았을 때
    """
    try:
        response = httpx.request(method, API_URL + path, timeout=60, **kwargs)
        response.raise_for_status()
    except httpx.HTTPStatusError as error:
        # 422의 detail은 목록이고, 서버 오류의 detail은 문장이다.
        detail = error.response.json().get("detail") if error.response.content else None
        message = detail if isinstance(detail, str) else "요청을 처리하지 못했습니다."
        raise ApiError(message) from error
    except httpx.HTTPError as error:
        raise ApiError(SERVER_OFF) from error
    return response.json()


def get_categories() -> list[str]:
    """분류 목록을 가져온다.

    반환값:
        list[str]: 분류 이름 목록
    """
    return _request("GET", "/categories")["categories"]


def ask(question: str, category: str | None) -> dict:
    """질문을 보내 답을 받는다.

    매개 변수:
        question (str): 사용자의 질문
        category (str | None): 검색할 분류. None이면 전체

    반환값:
        dict: {"answer": str, "sources": list[{"faq_id": str, "title": str}]}
    """
    return _request("POST", "/ask", json={"question": question, "category": category})
