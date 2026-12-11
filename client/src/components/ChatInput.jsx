import { useState } from 'react'
import { SendIcon } from './Icons.jsx'

/**
 * 화면 아래에 고정된 질문 입력창.
 * @param {{disabled: boolean, onSend: (question: string) => void}} props
 *   disabled: 전송을 막을지, onSend: 질문을 보낼 때 호출
 */
export default function ChatInput({ disabled, onSend }) {
  const [text, setText] = useState('')

  /** @param {React.FormEvent} event 폼 제출 이벤트 */
  function submit(event) {
    event.preventDefault()
    const question = text.trim()
    if (!question || disabled) return // 빈 질문은 보내지 않는다
    setText('')
    onSend(question)
  }

  return (
    <form className="chat-input" onSubmit={submit}>
      <div className="field">
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="궁금한 점을 물어보세요"
          aria-label="질문"
          enterKeyHint="send"
        />
        <button type="submit" disabled={disabled || !text.trim()} aria-label="보내기">
          <SendIcon />
        </button>
      </div>
    </form>
  )
}
