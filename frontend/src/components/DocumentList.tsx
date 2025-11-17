import React from 'react'
import { Document } from '../types'
import { Trash2, FileText } from 'lucide-react'

interface DocumentListProps {
  documents: Document[]
  selectedIds: Set<string>
  onToggle: (docId: string) => void
  onDelete: (docId: string) => void
}

export const DocumentList: React.FC<DocumentListProps> = ({
  documents,
  selectedIds,
  onToggle,
  onDelete,
}) => {
  if (documents.length === 0) {
    return (
      <div className="text-center py-12 text-slate-400">
        <FileText size={48} className="mx-auto mb-4 opacity-50" />
        <p>No documents uploaded yet</p>
        <p className="text-sm mt-2">Upload a PDF to get started</p>
      </div>
    )
  }

  return (
    <div className="space-y-2">
      {documents.map((doc) => (
        <div
          key={doc.document_id}
          className="bg-slate-700 rounded-lg p-4 hover:bg-slate-600 transition-colors"
        >
          <div className="flex items-start gap-3">
            <input
              type="checkbox"
              checked={selectedIds.has(doc.document_id)}
              onChange={() => onToggle(doc.document_id)}
              className="mt-1 w-4 h-4 rounded border-slate-500 bg-slate-600 cursor-pointer"
            />
            <div className="flex-1 min-w-0">
              <h3 className="font-semibold text-white truncate">{doc.filename}</h3>
              <p className="text-xs text-slate-400 mt-1">
                {doc.page_count} pages • {doc.chunk_count} chunks
              </p>
              <p className="text-xs text-slate-500 mt-1">
                {(doc.file_size / 1024).toFixed(2)} KB
              </p>
            </div>
            <button
              onClick={() => onDelete(doc.document_id)}
              className="p-2 hover:bg-red-500/20 rounded transition-colors text-red-400 hover:text-red-300"
              title="Delete document"
            >
              <Trash2 size={18} />
            </button>
          </div>
        </div>
      ))}
    </div>
  )
}
