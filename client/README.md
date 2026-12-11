# IT 헬프데스크 FAQ 챗봇 앱 (React PWA)

`rag_review`의 FAQ API를 쓰는 설치형 웹앱입니다.

## 실행

1. API 서버 (`D:\rag_review`에서): `uv run uvicorn api.main:app`
2. 앱 (이 폴더에서):
   - 처음 한 번: `npm install`
   - 개발: `npm run dev` → http://localhost:5173
   - 설치(PWA) 확인: `npm run build` 후 `npm run preview` → http://localhost:4173

API 주소가 다르면 `.env`에 `API_URL=http://주소:포트`를 적습니다.
