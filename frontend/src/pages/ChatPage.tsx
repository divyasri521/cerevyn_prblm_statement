import React, { useEffect, useState } from 'react'
import { useAppStore } from '../store/appStore'
import api from '../services/api'
import { Header } from '../components/Header'
import { Footer } from '../components/Footer'
import { DocumentUpload } from '../components/DocumentUpload'
import { DocumentList } from '../components/DocumentList'
import { ChatInterface } from '../components/ChatInterface'
import { ChatMessage } from '../types'
import toast from 'react-hot-toast'

export const ChatPage: React.FC = () => {
  const {
    documents,
    messages,
    selectedDocuments,
    isLoading,
    setDocuments,
    addMessage,
    removeDocument,
    toggleDocument,
    setLoading,
  } = useAppStore()

  const [uploadLoading, setUploadLoading] = useState(false)

  // Load documents on mount
  useEffect(() => {
    loadDocuments()
  }, [])

  const loadDocuments = async () => {
    try {
      const docs = await api.getDocuments()
      setDocuments(docs)
    } catch (error) {
      console.error('Failed to load documents:', error)
    }
  }

  const handleUpload = async (file: File) => {
    setUploadLoading(true)
    try {
      const doc = await api.uploadDocument(file)
      setDocuments([...documents, doc])
    } finally {
      setUploadLoading(false)
    }
  }

  const handleDeleteDocument = async (docId: string) => {
    try {
      await api.deleteDocument(docId)
      removeDocument(docId)
      toast.success('Document deleted')
    } catch (error) {
      toast.error('Failed to delete document')
    }
  }

  const handleSendMessage = async (query: string) => {
    // Add user message
    const userMessage: ChatMessage = {
      id: `msg_${Date.now()}`,
      role: 'user',
      content: query,
      timestamp: new Date(),
    }
    addMessage(userMessage)

    setLoading(true)
    try {
      const response = await api.askQuestion({
        query,
        document_ids: selectedDocuments.size > 0 ? Array.from(selectedDocuments) : undefined,
        use_streaming: false,
      })

      const assistantMessage: ChatMessage = {
        id: `msg_${Date.now() + 1}`,
        role: 'assistant',
        content: response.answer,
        sources: response.sources,
        timestamp: new Date(),
      }
      addMessage(assistantMessage)
    } catch (error) {
      console.error('Error:', error)
      const errorMessage: ChatMessage = {
        id: `msg_${Date.now() + 1}`,
        role: 'assistant',
        content: 'Sorry, there was an error processing your question. Please try again.',
        timestamp: new Date(),
      }
      addMessage(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      <Header docCount={documents.length} />

      <main className="flex-1 max-w-7xl mx-auto w-full py-8 px-4">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-full">
          {/* Sidebar */}
          <div className="lg:col-span-1 space-y-6">
            <div className="bg-slate-800 rounded-lg p-6">
              <h2 className="text-xl font-bold text-white mb-4">Upload Document</h2>
              <DocumentUpload onUpload={handleUpload} isLoading={uploadLoading} />
            </div>

            <div className="bg-slate-800 rounded-lg p-6">
              <h2 className="text-xl font-bold text-white mb-4">Your Documents</h2>
              <DocumentList
                documents={documents}
                selectedIds={selectedDocuments}
                onToggle={toggleDocument}
                onDelete={handleDeleteDocument}
              />
            </div>
          </div>

          {/* Chat Area */}
          <div className="lg:col-span-2">
            <ChatInterface
              messages={messages}
              onSendMessage={handleSendMessage}
              isLoading={isLoading}
            />
          </div>
        </div>
      </main>

      <Footer />
    </div>
  )
}
