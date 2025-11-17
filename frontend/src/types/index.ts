// Type definitions for the application

export interface Document {
  document_id: string
  filename: string
  status: string
  upload_date: string
  page_count: number
  chunk_count: number
  file_size: number
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  sources?: ChatSource[]
  timestamp: Date
}

export interface ChatSource {
  chunk_id: string
  document_id: string
  page_number: number
  content: string
  similarity_score: number
}

export interface ChatResponse {
  answer: string
  sources: ChatSource[]
  document_ids: string[]
  query: string
  response_time_ms: number
}

export interface ChatRequest {
  query: string
  document_ids?: string[]
  top_k?: number
  use_streaming?: boolean
}

export interface ApiError {
  detail: string
  status_code?: number
}
