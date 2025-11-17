import React, { useState, useRef } from 'react'
import { Upload, Loader } from 'lucide-react'
import toast from 'react-hot-toast'

interface DocumentUploadProps {
  onUpload: (file: File) => Promise<void>
  isLoading?: boolean
}

export const DocumentUpload: React.FC<DocumentUploadProps> = ({
  onUpload,
  isLoading = false,
}) => {
  const [dragActive, setDragActive] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  const handleFile = async (file: File) => {
    if (!file.name.endsWith('.pdf')) {
      toast.error('Please upload a PDF file')
      return
    }

    if (file.size > 50 * 1024 * 1024) {
      toast.error('File size must be less than 50MB')
      return
    }

    try {
      await onUpload(file)
      toast.success('Document uploaded successfully!')
      if (inputRef.current) inputRef.current.value = ''
    } catch (error) {
      toast.error('Failed to upload document')
      console.error(error)
    }
  }

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(e.type === 'dragenter' || e.type === 'dragover')
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    const files = e.dataTransfer.files
    if (files.length > 0) {
      handleFile(files[0])
    }
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.currentTarget.files
    if (files && files.length > 0) {
      handleFile(files[0])
    }
  }

  return (
    <div
      onDragEnter={handleDrag}
      onDragLeave={handleDrag}
      onDragOver={handleDrag}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
      className={`relative border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
        dragActive
          ? 'border-blue-400 bg-blue-500/10'
          : 'border-slate-500 hover:border-slate-400 bg-slate-700/50'
      } ${isLoading ? 'opacity-50 cursor-not-allowed' : ''}`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf"
        onChange={handleChange}
        disabled={isLoading}
        className="hidden"
      />

      {isLoading ? (
        <Loader className="mx-auto mb-2 animate-spin" size={32} />
      ) : (
        <Upload className="mx-auto mb-2" size={32} />
      )}

      <p className="font-semibold">
        {isLoading ? 'Processing document...' : 'Drop PDF here or click to upload'}
      </p>
      <p className="text-sm text-slate-400 mt-1">Maximum 50MB</p>
    </div>
  )
}
