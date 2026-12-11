"""오류 처리: 처리 중 난 예외를 알맞은 HTTP 응답으로 바꾼다."""

import logging

import openai
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger("uvicorn.error")

# (예외 종류, 상태 코드, 사용자에게 보여 줄 문구). 구체적인 예외를 먼저 적는다.
ERROR_RESPONSES: list[tuple[type[Exception], int, str]] = [
    (openai.APIConnectionError, 503, "AI 서버에 연결하지 못했습니다. 잠시 후 다시 시도해 주세요."),
    (openai.RateLimitError, 503, "요청이 많습니다. 잠시 후 다시 시도해 주세요."),
    (openai.APIError, 502, "AI 서버가 오류를 돌려줬습니다. 잠시 후 다시 시도해 주세요."),
    (Exception, 500, "답변을 만드는 중 오류가 났습니다."),
]


async def handle_error(request: Request, error: Exception) -> JSONResponse:
    """예외 종류에 맞는 오류 응답을 만든다.

    매개 변수:
        request (Request): 오류가 난 요청
        error (Exception): 발생한 예외

    반환값:
        JSONResponse: {"detail": 안내 문구}. 내부 오류 내용은 로그에만 남긴다.
    """
    logger.error("%s 처리 실패: %s", request.url.path, type(error).__name__)
    for error_type, status, message in ERROR_RESPONSES:
        if isinstance(error, error_type):
            break
    return JSONResponse(status_code=status, content={"detail": message})


def register_error_handlers(app: FastAPI) -> None:
    """앱에 오류 처리 함수를 등록한다.

    매개 변수:
        app (FastAPI): 등록할 앱

    반환값:
        None
    """
    for error_type, _, _ in ERROR_RESPONSES:
        app.add_exception_handler(error_type, handle_error)
