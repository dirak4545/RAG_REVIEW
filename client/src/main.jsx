import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import './styles/base.css'
import './styles/top.css'
import './styles/welcome.css'
import './styles/chat.css'

// 앱의 시작점: #root 요소에 App 컴포넌트를 그린다.
createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
