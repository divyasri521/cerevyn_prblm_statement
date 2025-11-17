import axios, { AxiosInstance } from 'axios'
import { Document, ChatRequest, ChatResponse } from '../types'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

class APIClient {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })
  }

  // Document endpoints
  async uploadDocument(file: File): Promise<Document> {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await this.client.post<any>('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data.metadata
  }

  async getDocuments(): Promise<Document[]> {
    const response = await this.client.get<any>('/documents/list')
    return response.data.documents.map((d: any) => d.metadata)
  }

  async getDocument(documentId: string): Promise<Document> {
    const response = await this.client.get<any>(`/documents/${documentId}`)
    return response.data.metadata
  }

  async deleteDocument(documentId: string): Promise<void> {
    await this.client.delete(`/documents/${documentId}`)
  }

  async searchDocuments(query: string): Promise<Document[]> {
    const response = await this.client.get<any>('/documents/search/by-name', {
      params: { q: query },
    })
    return response.data.documents.map((d: any) => d.metadata)
  }

  // Chat endpoints
  async askQuestion(request: ChatRequest): Promise<ChatResponse> {
    const response = await this.client.post<ChatResponse>('/chat/ask', request)
    return response.data
  }

  async askQuestionStream(request: ChatRequest): Promise<ReadableStream> {
    const response = await fetch(`${API_BASE_URL}/chat/ask-stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
    
    if (!response.ok) throw new Error('Stream request failed')
    return response.body!
  }

  // Admin endpoints
  async getVersion(): Promise<any> {
    const response = await this.client.get('/admin/version')
    return response.data
  }

  async getStats(): Promise<any> {
    const response = await this.client.get('/admin/stats')
    return response.data
  }
}

export default new APIClient()
