import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig(({ mode }) => {
  // .env의 API_URL(FastAPI 주소)을 읽는다. 없으면 로컬 기본 주소를 쓴다.
  const env = loadEnv(mode, process.cwd(), '')
  // 브라우저의 /api/ask 요청을 FastAPI의 /ask로 넘긴다. (CORS 설정이 필요 없다)
  const proxy = {
    '/api': {
      target: env.API_URL || 'http://127.0.0.1:8000',
      rewrite: (path) => path.replace(/^\/api/, ''),
    },
  }

  return {
    server: { proxy },
    preview: { proxy },
    plugins: [
      react(),
      VitePWA({
        registerType: 'autoUpdate', // 새 버전이 있으면 자동으로 갱신한다
        manifest: {
          name: 'IT 헬프데스크 FAQ 챗봇',
          short_name: 'FAQ 챗봇',
          description: '에이랩 IT 헬프데스크 FAQ 챗봇',
          lang: 'ko',
          display: 'standalone',
          start_url: '/',
          theme_color: '#ff4b4b',
          background_color: '#ffffff',
          icons: [
            { src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
            { src: 'icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'any maskable' },
          ],
        },
        // API 요청은 캐시하지 않는다.
        workbox: { navigateFallbackDenylist: [/^\/api/] },
      }),
    ],
  }
})
