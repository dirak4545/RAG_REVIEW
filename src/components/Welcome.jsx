import { BotIcon } from './Icons.jsx'

// 첫 화면에 보여 줄 추천 질문
const SUGGESTIONS = [
  { emoji: '🔐', label: 'VPN·OTP', question: 'VPN 접속할 때 OTP가 틀렸다고 나와' },
  { emoji: '🏠', label: '재택근무', question: '재택근무 날 집에서 전자결재 하려면 뭐가 필요해?' },
  { emoji: '💻', label: '장비 교체', question: '노트북은 언제 바꿔 줘?' },
  { emoji: '📮', label: '메일', question: '메일함 용량이 꽉 찼어' },
]

/**
 * 대화가 없을 때의 환영 화면.
 * @param {{disabled: boolean, onPick: (question: string) => void}} props
 *   disabled: 선택을 막을지, onPick: 추천 질문을 눌렀을 때 호출
 */
export default function Welcome({ disabled, onPick }) {
  return (
    <section className="welcome">
      <div className="hero"><BotIcon /></div>
      <h2>무엇을 도와드릴까요?</h2>
      <p>IT 헬프데스크 FAQ를 찾아 근거와 함께 답해 드려요.</p>
      <div className="cards">
        {SUGGESTIONS.map((item) => (
          <button key={item.label} type="button" className="card" disabled={disabled}
            onClick={() => onPick(item.question)}>
            <span className="emoji" aria-hidden="true">{item.emoji}</span>
            <strong>{item.label}</strong>
            <span>{item.question}</span>
          </button>
        ))}
      </div>
    </section>
  )
}
