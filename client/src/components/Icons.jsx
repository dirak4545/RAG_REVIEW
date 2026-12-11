// 선으로 그린 SVG 아이콘 모음. 색은 글자색(currentColor)을 따른다.

/** @param {{children: React.ReactNode}} props SVG 안에 그릴 도형 */
function Svg({ children }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {children}
    </svg>
  )
}

export const BotIcon = () => (
  <Svg>
    <rect x="4" y="8" width="16" height="12" rx="4" />
    <path d="M12 8V4M9 13v1M15 13v1" />
    <circle cx="12" cy="3.5" r="1" />
  </Svg>
)

export const SendIcon = () => (
  <Svg><path d="M12 19V5M6 11l6-6 6 6" /></Svg>
)

export const RefreshIcon = () => (
  <Svg><path d="M20 12a8 8 0 1 1-2.5-5.8M20 4v5h-5" /></Svg>
)

export const DocIcon = () => (
  <Svg><path d="M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6" /></Svg>
)
