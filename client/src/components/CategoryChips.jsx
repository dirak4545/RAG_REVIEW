export const ALL = '전체'

/**
 * 옆으로 넘겨서 고르는 분류 칩.
 * @param {{categories: string[], value: string, onChange: (v: string) => void}} props
 *   categories: 분류 목록, value: 선택된 분류, onChange: 선택이 바뀔 때 호출
 */
export default function CategoryChips({ categories, value, onChange }) {
  return (
    <nav className="chips" aria-label="분류">
      {[ALL, ...categories].map((name) => (
        <button
          key={name}
          type="button"
          className={name === value ? 'chip active' : 'chip'}
          aria-pressed={name === value}
          onClick={() => onChange(name)}
        >
          {name}
        </button>
      ))}
    </nav>
  )
}
