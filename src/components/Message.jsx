import { BotIcon, DocIcon } from './Icons.jsx'

/**
 * 대화 말풍선 하나. 답 아래에는 근거 FAQ를 카드로 표시한다.
 * @param {{role: 'user'|'assistant', content: string,
 *   sources?: {faq_id: string, title: string}[]}} props
 */
export default function Message({ role, content, sources = [] }) {
  return (
    <div className={`message ${role}`}>
      {role === 'assistant' && <div className="avatar"><BotIcon /></div>}
      <div className="body">
        <p className="bubble">{content}</p>
        {sources.map((source) => (
          <div className="source" key={source.faq_id}>
            <DocIcon />
            <span><b>{source.faq_id}</b>{source.title}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

/** 답을 기다리는 동안 보여 주는 점 세 개 애니메이션. */
export function Typing() {
  return (
    <div className="message assistant" role="status" aria-label="FAQ를 찾는 중">
      <div className="avatar"><BotIcon /></div>
      <p className="bubble typing"><i /><i /><i /></p>
    </div>
  )
}
