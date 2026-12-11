"""질문 재정의 모듈: 사용자의 말을 검색에 유리한 표현으로 바꾼다."""

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable, RunnableLambda, RunnablePassthrough

from rag.llm import get_llm

REWRITE_PROMPT = """당신은 회사 IT 헬프데스크 FAQ를 검색하기 위한 검색어를 만듭니다.
사용자의 질문을 사내 IT 안내 문서에서 쓸 법한 표현의 한 문장으로 바꾸세요.

규칙:
1. 구어체, 비유, 줄임말은 정확한 IT 용어로 바꿉니다.
2. 겉으로 드러난 증상 뒤의 상황을 함께 적습니다.
3. 질문에 없는 사실을 지어내거나 답을 하지 않습니다.
4. 바꾼 문장만 출력합니다.

예시:
- "인터넷이 거북이야" → "네트워크 속도가 느릴 때 해결 방법"
- "마우스가 먹통이야" → "마우스 입력 장치 고장 시 조치 방법"
"""


def build_rewriter() -> Runnable[dict, str]:
    """질문을 검색용 문장으로 바꾸는 체인을 만든다.

    동작 과정:
        1. 질문을 재정의 프롬프트에 넣는다.
        2. 모델을 호출한다.
        3. 응답에서 글자만 꺼낸다.

    매개 변수:
        없음

    반환값:
        Runnable[dict, str]: 입력 {"question": str}, 출력 바뀐 질문(str)
    """
    prompt = ChatPromptTemplate.from_messages(
        [("system", REWRITE_PROMPT), ("human", "{question}")]
    )
    return prompt | get_llm() | StrOutputParser()


def build_search_query() -> Runnable[dict, str]:
    """원래 질문과 바꾼 질문을 이어 붙인 검색어를 만드는 체인.

    바꾼 질문만 쓰면 원래의 단서가 사라져서 둘을 함께 쓴다 (8단계 평가 결과).

    매개 변수:
        없음

    반환값:
        Runnable[dict, str]: 입력 {"question": str}, 출력 "원래 질문\n바꾼 질문"
    """
    join = RunnableLambda(lambda x: f"{x['question']}\n{x['rewritten']}")
    return RunnablePassthrough.assign(rewritten=build_rewriter()) | join
