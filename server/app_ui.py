"""FAQ 챗봇 화면 (Streamlit).

실행: uv run streamlit run app_ui.py   (API 서버를 먼저 켠다)
"""

import streamlit as st

import ui_client

ALL = "전체"


def show_message(message: dict) -> None:
    """대화 한 건을 화면에 그린다. 근거 FAQ는 답 아래에 작게 표시한다.

    매개 변수:
        message (dict): {"role": str, "content": str, "sources": list[dict]}

    반환값:
        None
    """
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        for source in message.get("sources", []):
            st.caption(f"📄 근거: {source['faq_id']} · {source['title']}")


def main() -> None:
    """사이드바와 채팅 화면을 그리고 질문을 처리한다.

    동작 과정:
        1. 분류 목록을 가져온다. 실패하면 안내 문구를 보여 주고 멈춘다.
        2. 지금까지의 대화를 다시 그린다.
        3. 새 질문이 있으면 API를 부르고 답을 기록에 추가한다.

    매개 변수:
        없음

    반환값:
        None
    """
    st.set_page_config(page_title="IT 헬프데스크 FAQ", page_icon="💬")
    st.title("💬 IT 헬프데스크 FAQ 챗봇")

    try:
        categories: list[str] = ui_client.get_categories()
    except ui_client.ApiError as error:
        st.error(str(error))
        st.stop()

    choice: str = st.sidebar.selectbox("분류", [ALL, *categories])

    # 대화 기록은 session_state에 두어야 다시 그려도 남는다.
    messages: list[dict] = st.session_state.setdefault("messages", [])
    for message in messages:
        show_message(message)

    question: str | None = st.chat_input("궁금한 점을 물어보세요")
    if not question or not question.strip():
        return

    messages.append({"role": "user", "content": question})
    show_message(messages[-1])
    try:
        with st.spinner("FAQ를 찾는 중..."):
            result = ui_client.ask(question, None if choice == ALL else choice)
        reply = {
            "role": "assistant",
            "content": result["answer"],
            "sources": result["sources"],
        }
    except ui_client.ApiError as error:
        reply = {"role": "assistant", "content": f"⚠️ {error}"}
    messages.append(reply)
    show_message(reply)


main()
