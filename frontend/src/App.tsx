import React from 'react'
import { ChatPage } from './pages/ChatPage'
import { Toaster } from 'react-hot-toast'

function App() {
  return (
    <>
      <ChatPage />
      <Toaster position="top-right" />
    </>
  )
}

export default App
