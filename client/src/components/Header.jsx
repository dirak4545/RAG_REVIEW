import { BotIcon, RefreshIcon } from './Icons.jsx'

/**
 * 상단 헤더: 챗봇 이름, 연결 상태, 새 대화 버튼.
 * @param {{online: boolean, canReset: boolean, onReset: () => void}} props
 *   online: API 연결 여부, canReset: 지울 대화가 있는지, onReset: 대화 비우기
 */
export default function Header({ online, canReset, onReset }) {
  return (
    <header className="header">
      <div className="logo"><BotIcon /></div>
      <div className="title">
        <h1>IT 헬프데스크</h1>
        <p><span className={`dot ${online ? 'on' : ''}`} />{online ? '답변 가능' : '연결 안 됨'}</p>
      </div>
      <button type="button" className="reset" onClick={onReset} disabled={!canReset} aria-label="새 대화">
        <RefreshIcon />
      </button>
    </header>
  )
}
