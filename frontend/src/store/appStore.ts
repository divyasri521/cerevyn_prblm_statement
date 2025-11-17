import { create } from 'zustand'
import { Document, ChatMessage } from '../types'

interface AppStore {
  documents: Document[]
  setDocuments: (docs: Document[]) => void
  addDocument: (doc: Document) => void
  removeDocument: (docId: string) => void
  
  messages: ChatMessage[]
  addMessage: (message: ChatMessage) => void
  clearMessages: () => void
  
  selectedDocuments: Set<string>
  toggleDocument: (docId: string) => void
  clearSelectedDocuments: () => void
  
  isLoading: boolean
  setLoading: (loading: boolean) => void
}

export const useAppStore = create<AppStore>((set) => ({
  documents: [],
  setDocuments: (docs) => set({ documents: docs }),
  addDocument: (doc) => set((state) => ({ documents: [...state.documents, doc] })),
  removeDocument: (docId) => set((state) => ({
    documents: state.documents.filter(d => d.document_id !== docId),
  })),
  
  messages: [],
  addMessage: (message) => set((state) => ({ messages: [...state.messages, message] })),
  clearMessages: () => set({ messages: [] }),
  
  selectedDocuments: new Set(),
  toggleDocument: (docId) => set((state) => {
    const newSet = new Set(state.selectedDocuments)
    if (newSet.has(docId)) {
      newSet.delete(docId)
    } else {
      newSet.add(docId)
    }
    return { selectedDocuments: newSet }
  }),
  clearSelectedDocuments: () => set({ selectedDocuments: new Set() }),
  
  isLoading: false,
  setLoading: (loading) => set({ isLoading: loading }),
}))
