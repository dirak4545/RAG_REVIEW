import { useCallback, useEffect, useRef, useState } from 'react'
import { ask, getCategories } from './api.js'
import CategoryChips, { ALL } from './components/CategoryChips.jsx'
import ChatInput from './components/ChatInput.jsx'
import Header from './components/Header.jsx'
import Message, { Typing } from './components/Message.jsx'
import Welcome from './components/Welcome.jsx'

/** 챗봇 화면 전체. 분류 선택, 대화 기록, 입력창을 관리한다. */
export default function App() {
  const [categories, setCategories] = useState([]) // string[]
  const [category, setCategory] = useState(ALL) // string
  const [messages, setMessages] = useState([]) // {role, content, sources?}[]
  const [loading, setLoading] = useState(false) // 답을 기다리는 중인지
  const [serverError, setServerError] = useState('') // 서버 연결 안내 문구
  const bottom = useRef(null) // 새 메시지가 오면 여기로 스크롤한다

  // 분류 목록을 가져온다. 실패하면 서버가 꺼졌다는 안내를 보여 준다.
  const loadCategories = useCallback(() => {
    getCategories()
      .then((list) => {
        setCategories(list)
        setServerError('')
      })
      .catch((error) => setServerError(error.message))
  }, [])

  useEffect(loadCategories, [loadCategories])
  useEffect(() => {
    if (messages.length) bottom.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  /** @param {string} question 보낼 질문 */
  async function send(question) {
    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setLoading(true)
    let reply
    try {
      const result = await ask(question, category === ALL ? null : category)
      reply = { role: 'assistant', content: result.answer, sources: result.sources }
    } catch (error) {
      reply = { role: 'assistant', content: `⚠️ ${error.message}` }
    }
    setMessages((prev) => [...prev, reply])
    setLoading(false)
  }

  const blocked = loading || Boolean(serverError)

  return (
    <div className="app">
      <div className="top">
        <Header online={!serverError} canReset={messages.length > 0 && !loading}
          onReset={() => setMessages([])} />
        <CategoryChips categories={categories} value={category} onChange={setCategory} />
      </div>
      <main className="chat">
        {serverError && (
          <div className="alert" role="alert">
            <p>{serverError}</p>
            <button type="button" onClick={loadCategories}>다시 연결</button>
          </div>
        )}
        {messages.length === 0 && <Welcome disabled={blocked} onPick={send} />}
        {messages.map((message, index) => (
          <Message key={index} {...message} />
        ))}
        {loading && <Typing />}
        <div ref={bottom} className="anchor" />
      </main>
      <ChatInput disabled={blocked} onSend={send} />
    </div>
  )
}
