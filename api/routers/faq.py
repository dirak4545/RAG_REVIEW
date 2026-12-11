"""FAQ 라우터: URL과 서비스를 연결한다."""

from fastapi import APIRouter, Request

from api.schemas.ask import AskRequest, AskResponse, CategoriesResponse
from api.services.ask_service import answer_question

router = APIRouter()


@router.post("/ask")
def ask(body: AskRequest, request: Request) -> AskResponse:
    """질문을 받아 FAQ를 근거로 답한다.

    매개 변수:
        body (AskRequest): 요청 본문 (question, category)
        request (Request): app.state의 체인을 꺼내기 위한 요청 객체

    반환값:
        AskResponse: 답변과 근거 FAQ
    """
    return answer_question(request.app.state.chain, body)


@router.get("/categories")
def categories(request: Request) -> CategoriesResponse:
    """화면의 분류 선택에 쓸 분류 목록을 돌려준다.

    매개 변수:
        request (Request): app.state의 목록을 꺼내기 위한 요청 객체

    반환값:
        CategoriesResponse: 분류 이름 목록
    """
    return CategoriesResponse(categories=request.app.state.categories)
