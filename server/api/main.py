"""FAQ 챗봇 API 서버.

실행: uv run uvicorn api.main:app
문서: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI

from api.core.errors import register_error_handlers
from api.core.lifespan import lifespan
from api.routers.faq import router

app = FastAPI(title="에이랩 IT 헬프데스크 FAQ API", lifespan=lifespan)
register_error_handlers(app)
app.include_router(router)
