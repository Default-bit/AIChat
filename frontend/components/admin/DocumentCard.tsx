import React from 'react'
import { FileText, Trash2, Database } from 'lucide-react'
import { Button } from '../ui/Button'
interface DocumentInfo {
  filename: string
  chunk_count: number
}
interface DocumentCardProps {
  doc: DocumentInfo
  onDelete: (filename: string) => void
  isDeleting: boolean
}
export function DocumentCard({ doc, onDelete, isDeleting }: DocumentCardProps) {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4 flex items-center justify-between hover:shadow-md transition-shadow group">
      <div className="flex items-center gap-4">
        <div className="w-10 h-10 bg-slate-100 rounded-lg flex items-center justify-center text-slate-500 group-hover:bg-[#e8e3fc] group-hover:text-[#5b42dc] transition-colors">
          <FileText size={20} />
        </div>
        <div>
          <h3 className="font-medium text-slate-900">{doc.filename}</h3>
          <div className="flex items-center gap-2 text-xs text-slate-500 mt-0.5">
            <Database size={12} />
            <span>{doc.chunk_count} chunks indexed</span>
          </div>
        </div>
      </div>

      <Button
        variant="ghost"
        size="sm"
        onClick={() => onDelete(doc.filename)}
        isLoading={isDeleting}
        className="text-slate-400 hover:text-red-500 hover:bg-red-50"
      >
        <Trash2 size={18} />
      </Button>
    </div>
  )
}
