import React from 'react'
import { BookOpen } from 'lucide-react'

interface HeaderProps {
  docCount?: number
}

export const Header: React.FC<HeaderProps> = ({ docCount = 0 }) => {
  return (
    <header className="bg-gradient-to-r from-blue-600 to-blue-800 text-white py-6 px-6">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        <div className="flex items-center gap-3">
          <BookOpen size={32} />
          <div>
            <h1 className="text-3xl font-bold">Cerevyn</h1>
            <p className="text-blue-100 text-sm">Document Intelligence Platform</p>
          </div>
        </div>
        <div className="text-right">
          <p className="text-blue-100">Documents</p>
          <p className="text-2xl font-bold">{docCount}</p>
        </div>
      </div>
    </header>
  )
}
