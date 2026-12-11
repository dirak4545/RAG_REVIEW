"""LLM 모듈: 채팅 모델 객체와 답변 스키마를 만든다."""

from langchain_core.language_models import LanguageModelInput
from langchain_core.runnables import Runnable
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from rag.config import MODEL_NAME


class FaqAnswer(BaseModel):
    """FAQ 챗봇의 답변 스키마.

    필드:
        answer (str): 질문에 대한 답변
        sources (list[str]): 답변의 근거가 된 출처 목록. 근거가 없으면 빈 목록
    """

    answer: str = Field(description="질문에 대한 답변")
    sources: list[str] = Field(description="답변의 근거가 된 출처 목록. 없으면 빈 목록")


def get_llm() -> ChatOpenAI:
    """설정에 맞춘 ChatOpenAI 객체를 만들어 돌려준다.

    동작 과정:
        1. config에서 읽은 MODEL_NAME으로 모델을 지정한다.
        2. OpenAI Responses API를 사용하도록 설정한다.
        3. 추론 단계를 끈다 (effort="none").

    매개 변수:
        없음

    반환값:
        ChatOpenAI: invoke()로 호출할 수 있는 채팅 모델 객체
    """
    return ChatOpenAI(
        model=MODEL_NAME,  # str: 모델 이름
        use_responses_api=True,  # bool: Responses API 사용 여부
        reasoning={"effort": "none"},  # dict: 추론 강도 설정
    )


def get_structured_llm() -> Runnable[LanguageModelInput, FaqAnswer]:
    """FaqAnswer 형식으로 답하는 모델을 만들어 돌려준다.

    동작 과정:
        1. get_llm()으로 기본 채팅 모델을 만든다.
        2. with_structured_output()으로 출력 형식을 FaqAnswer로 고정한다.

    매개 변수:
        없음

    반환값:
        Runnable[LanguageModelInput, FaqAnswer]:
            invoke(질문)을 호출하면 FaqAnswer 객체를 돌려주는 실행 객체
    """
    return get_llm().with_structured_output(FaqAnswer)
