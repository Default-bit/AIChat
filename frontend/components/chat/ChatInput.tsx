import React, { useEffect, useState, useRef } from 'react'
import { Send, Paperclip, X, FileText } from 'lucide-react'
import { Button } from '../ui/Button'

interface AttachedFile {
  file: File
  name: string
  size: string
}

interface ChatInputProps {
  onSend: (message: string, file?: File) => void
  isLoading: boolean
}

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

export function ChatInput({
  onSend,
  isLoading,
}: ChatInputProps) {
  const [input, setInput] = useState('')
  const [attachedFile, setAttachedFile] = useState<AttachedFile | null>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleSubmit = (e?: React.FormEvent) => {
    e?.preventDefault()
    if ((!input.trim() && !attachedFile) || isLoading) return
    onSend(input, attachedFile?.file)
    setInput('')
    setAttachedFile(null)
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      setAttachedFile({
        file,
        name: file.name,
        size: formatFileSize(file.size),
      })
    }
    // Reset input so same file can be selected again
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  const removeAttachment = () => {
    setAttachedFile(null)
  }

  const adjustHeight = () => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`
    }
  }

  useEffect(() => {
    adjustHeight()
  }, [input])

  return (
    <div className="p-4 bg-white border-t border-slate-200">
      <div className="max-w-4xl mx-auto relative">
        {/* Attached File Preview */}
        {attachedFile && (
          <div className="mb-2 flex items-center gap-2 p-2 bg-slate-100 rounded-lg border border-slate-200">
            <FileText size={18} className="text-[#5b42dc]" />
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-slate-700 truncate">{attachedFile.name}</p>
              <p className="text-xs text-slate-500">{attachedFile.size}</p>
            </div>
            <button
              onClick={removeAttachment}
              className="p-1 text-slate-400 hover:text-red-500 hover:bg-red-50 rounded transition-colors"
              title="Remove attachment"
            >
              <X size={16} />
            </button>
          </div>
        )}

        <div className="flex items-end gap-2 bg-slate-50 p-2 rounded-xl border border-slate-200 focus-within:ring-2 focus-within:ring-[#5b42dc]/20 focus-within:border-[#5b42dc] transition-all shadow-sm">
          {/* Hidden file input */}
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.txt,.md,.json"
            onChange={handleFileSelect}
            className="hidden"
          />
          
          <button
            onClick={() => fileInputRef.current?.click()}
            className={`p-2 rounded-lg transition-colors ${
              attachedFile 
                ? 'text-[#5b42dc] bg-[#5b42dc]/10' 
                : 'text-slate-400 hover:text-slate-600 hover:bg-slate-200'
            }`}
            title="Attach document (PDF, TXT, MD, JSON)"
          >
            <Paperclip size={20} />
          </button>

          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={attachedFile ? "Add a message about the file..." : "Type a message..."}
            className="flex-1 max-h-[200px] min-h-[44px] py-2.5 bg-transparent border-none focus:ring-0 resize-none text-slate-800 placeholder:text-slate-400"
            rows={1}
          />

          <Button
            onClick={() => handleSubmit()}
            disabled={(!input.trim() && !attachedFile) || isLoading}
            variant="primary"
            size="sm"
            className="mb-1"
          >
            <Send size={18} />
          </Button>
        </div>
        <div className="text-center mt-2">
          <p className="text-xs text-slate-400">
            Press{' '}
            <kbd className="font-sans px-1 py-0.5 bg-slate-100 border border-slate-200 rounded text-slate-500">
              Enter
            </kbd>{' '}
            to send,{' '}
            <kbd className="font-sans px-1 py-0.5 bg-slate-100 border border-slate-200 rounded text-slate-500">
              Shift + Enter
            </kbd>{' '}
            for new line
          </p>
        </div>
      </div>
    </div>
  )
}
