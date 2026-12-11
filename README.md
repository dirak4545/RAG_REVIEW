# RAG_REVIEW — IT 헬프데스크 FAQ 챗봇

FAQ 문서를 근거로 답하는 RAG 챗봇입니다.

| 폴더 | 내용 |
| --- | --- |
| `server/` | RAG(Qdrant, LangChain), FastAPI, Streamlit 화면 |
| `client/` | React PWA (모바일 중심 화면) |

## 실행

### 1. 서버

`server/.env` 파일을 만듭니다.

```
OPENAI_API_KEY=본인의_키
MODEL_NAME=gpt-5.4-mini
EMBEDDING_MODEL=text-embedding-3-small
FAQ_PATH=data/helpdesk_faq.md
QDRANT_PATH=data/qdrant
COLLECTION_NAME=helpdesk_faq
TOP_K=3
API_URL=http://127.0.0.1:8000
```

```powershell
cd server
uv sync
uv run uvicorn api.main:app
```

Streamlit 화면은 다른 터미널의 `server` 폴더에서 `uv run streamlit run app_ui.py`로 켭니다.

### 2. 클라이언트

```powershell
cd client
npm install
npm run dev
```

http://localhost:5173 에서 확인합니다. (서버가 켜져 있어야 합니다.)
