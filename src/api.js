// FAQ API를 부르는 모듈

export const SERVER_OFF =
  'API 서버에 연결할 수 없습니다. rag_review 폴더에서 "uv run uvicorn api.main:app"으로 서버를 켜 주세요.'

/**
 * API를 호출하고 JSON 응답을 돌려준다.
 * @param {string} path 경로. 예: '/ask'
 * @param {RequestInit} [options] fetch 옵션
 * @returns {Promise<object>} 응답 본문
 * @throws {Error} 화면에 그대로 보여 줄 수 있는 메시지를 담은 오류
 */
async function request(path, options) {
  let response
  try {
    response = await fetch(`/api${path}`, options)
  } catch {
    throw new Error(SERVER_OFF)
  }
  const body = await response.json().catch(() => null)
  if (response.ok && body) return body
  // FastAPI의 오류 문장이 있으면 그대로 쓴다.
  if (typeof body?.detail === 'string') throw new Error(body.detail)
  if (response.status === 422) throw new Error('요청을 처리하지 못했습니다.')
  // 서버가 꺼져 있으면 프록시가 본문 없는 오류를 돌려준다.
  throw new Error(SERVER_OFF)
}

/**
 * 분류 목록을 가져온다.
 * @returns {Promise<string[]>} 분류 이름 목록
 */
export async function getCategories() {
  const body = await request('/categories')
  return body.categories
}

/**
 * 질문을 보내 답을 받는다.
 * @param {string} question 사용자의 질문
 * @param {string|null} category 검색할 분류. null이면 전체
 * @returns {Promise<{answer: string, sources: {faq_id: string, title: string}[]}>}
 */
export function ask(question, category) {
  return request('/ask', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, category }),
  })
}
