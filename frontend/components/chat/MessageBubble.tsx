import React, { useState, useMemo } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { tomorrow } from 'react-syntax-highlighter/dist/cjs/styles/prism'
import { motion } from 'framer-motion'
import { Bot, User, Copy, Check, Brain, Loader2 } from 'lucide-react'
interface MessageBubbleProps {
  role: 'user' | 'assistant'
  content: string
  status?: 'thinking' | 'generating'
}
export function MessageBubble({ role, content, status }: MessageBubbleProps) {
  const isUser = role === 'user'
  
  // Process content: convert escaped newlines to real newlines
  const displayContent = useMemo(() => {
    if (typeof content !== 'string') return ''
    return content.replace(/\\n/g, '\n').replace(/\r\n/g, '\n')
  }, [content])
  
  const [copied, setCopied] = useState(false)
  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }
  
  // Thinking/generating indicator for assistant
  const StatusIndicator = () => {
    if (isUser || !status) return null;
    
    if (status === 'thinking') {
      return (
        <div className="flex items-center gap-2 text-purple-600 mb-2">
          <Brain size={16} className="animate-pulse" />
          <span className="text-sm font-medium">Thinking deeply...</span>
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
          >
            <Loader2 size={14} />
          </motion.div>
        </div>
      );
    }
    
    if (status === 'generating' && !content) {
      return (
        <div className="flex items-center gap-2 text-slate-500 mb-2">
          <Loader2 size={14} className="animate-spin" />
          <span className="text-sm">Generating response...</span>
        </div>
      );
    }
    
    return null;
  };
  
  return (
    <motion.div
      initial={{
        opacity: 0,
        y: 10,
      }}
      animate={{
        opacity: 1,
        y: 0,
      }}
      className={`flex gap-4 ${isUser ? 'flex-row-reverse' : 'flex-row'} mb-6`}
    >
      {/* Avatar */}
      <div
        className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${isUser ? 'bg-[#5b42dc] text-white' : 'bg-slate-700 text-white'}`}
      >
        {isUser ? <User size={16} /> : <Bot size={16} />}
      </div>

      {/* Content */}
      <div
        className={`flex flex-col max-w-[85%] ${isUser ? 'items-end' : 'items-start'}`}
      >
        <StatusIndicator />
        <div
          className={`px-5 py-3.5 rounded-2xl shadow-sm ${isUser ? 'bg-[#5b42dc] text-white rounded-tr-sm' : 'bg-white text-slate-800 border border-slate-200 rounded-tl-sm'} ${status === 'thinking' ? 'border-purple-300 border-2' : ''}`}
        >
          <div
            className={`prose prose-sm max-w-none break-words ${isUser ? 'prose-invert' : 'prose-slate'}`}
          >
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                code({ inline, className, children, ...props }: any) {
                  const match = /language-(\w+)/.exec(className || '')
                  const codeString = String(children).replace(/\n$/, '')
                  return !inline && match ? (
                    <div className="relative group rounded-md overflow-hidden my-4 border border-slate-700/50">
                      <div className="absolute right-2 top-2 opacity-0 group-hover:opacity-100 transition-opacity z-10">
                        <button
                          onClick={() => handleCopy(codeString)}
                          className="p-1.5 bg-slate-700/80 text-slate-300 rounded hover:bg-slate-600 transition-colors"
                          title="Copy code"
                        >
                          {copied ? <Check size={14} /> : <Copy size={14} />}
                        </button>
                      </div>
                      <SyntaxHighlighter
                        style={tomorrow}
                        language={match[1]}
                        PreTag="div"
                        customStyle={{
                          margin: 0,
                          borderRadius: 0,
                        }}
                        {...props}
                      >
                        {codeString}
                      </SyntaxHighlighter>
                    </div>
                  ) : (
                    <code
                      className={`${isUser ? 'bg-[#7c63e8]/30' : 'bg-slate-100'} px-1.5 py-0.5 rounded text-xs font-mono`}
                      {...props}
                    >
                      {children}
                    </code>
                  )
                },
                table: ({ children }: any) => (
                  <div className="overflow-x-auto my-4">
                    <table className="min-w-full table-fixed divide-y divide-slate-200 border border-slate-200 rounded-lg">
                      {children}
                    </table>
                  </div>
                ),
                thead: ({ children }: any) => (
                  <thead className="bg-slate-50">{children}</thead>
                ),
                th: ({ children }: any) => (
                  <th className="px-4 py-2 text-left text-xs font-medium text-slate-500 uppercase tracking-wider break-words align-top">
                    {children}
                  </th>
                ),
                td: ({ children }: any) => (
                  <td className="px-4 py-2 whitespace-normal break-words text-sm border-t border-slate-100 align-top">
                    {children}
                  </td>
                ),
                a: ({ children, href }: any) => (
                  <a
                    href={href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="underline decoration-current underline-offset-2 hover:opacity-80"
                  >
                    {children}
                  </a>
                ),
              }}
            >
              {displayContent}
            </ReactMarkdown>
          </div>
        </div>
      </div>
    </motion.div>
  )
}
