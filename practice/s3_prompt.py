"""3단계 프롬프트 모듈: 시스템 프롬프트와 메시지 조립 함수."""

from langchain_core.documents import Document
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

# FAQ에 답이 없을 때 쓰는 정해진 문구
NOT_FOUND = "FAQ에서 찾을 수 없습니다. 헬프데스크(내선 2580)로 문의해 주세요."

# 시스템 프롬프트 틀. {context} 자리에 검색된 FAQ가 들어간다.
SYSTEM_PROMPT = """당신은 에이랩 IT 헬프데스크 FAQ 챗봇입니다.

규칙:
1. 아래 FAQ에 있는 내용만 근거로 답합니다.
2. 답에 쓴 FAQ 번호(예: FAQ-201)를 sources에 적습니다.
3. FAQ에 답이 없으면 지어내지 말고, answer에 "{not_found}"라고만 답하고 \
sources는 빈 목록으로 둡니다.

[FAQ]
{context}"""


def build_messages(question: str, documents: list[Document]) -> list[BaseMessage]:
    """검색된 FAQ를 시스템 프롬프트에 붙여 메시지를 조립한다.

    매개 변수:
        question (str): 사용자의 질문
        documents (list[Document]): 검색된 FAQ 청크 목록

    반환값:
        list[BaseMessage]: [시스템 메시지, 사용자 메시지]
    """
    # 청크 내용에는 분류와 FAQ 번호가 이미 들어 있다.
    context: str = "\n\n".join(doc.page_content for doc in documents)
    system: str = SYSTEM_PROMPT.format(not_found=NOT_FOUND, context=context)
    return [SystemMessage(content=system), HumanMessage(content=question)]
