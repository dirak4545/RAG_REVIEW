"""0단계 확인 스크립트: 일반 호출과 구조화 출력을 한 번씩 해 본다.

실행: uv run python -m practice.s0_first_call
"""

from langchain_core.messages import AIMessage

from rag.config import MODEL_NAME
from rag.llm import FaqAnswer, get_llm, get_structured_llm


def main() -> None:
    """같은 질문으로 두 번 호출하고 결과의 타입과 값을 출력한다.

    동작 과정:
        1. 일반 모델을 호출해 AIMessage를 받는다.
        2. 구조화 출력 모델을 호출해 FaqAnswer를 받는다.
        3. 각 결과의 타입과 값을 출력한다.

    매개 변수:
        없음

    반환값:
        None
    """
    question: str = "IT 헬프데스크가 하는 일을 한 문장으로 알려 줘."
    print(f"모델: {MODEL_NAME}")
    print(f"질문: {question}")

    print("\n[1] 일반 호출")
    response: AIMessage = get_llm().invoke(question)
    print(f"타입: {type(response).__name__}")
    # Responses API의 content는 블록 목록이므로 .text로 글자만 꺼낸다.
    print(f"값: {response.text}")

    print("\n[2] 구조화 출력")
    result: FaqAnswer = get_structured_llm().invoke(question)
    print(f"타입: {type(result).__name__}")
    print(f"값: {result}")
    print(f"answer ({type(result.answer).__name__}): {result.answer}")
    print(f"sources ({type(result.sources).__name__}): {result.sources}")


if __name__ == "__main__":
    main()
