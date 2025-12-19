import React from 'react'
import { motion } from 'framer-motion'
import { MessageSquare, Code, FileText, Zap } from 'lucide-react'
export function EmptyState() {
  const suggestions = [
    {
      icon: <Code size={20} />,
      text: 'Refactor this React component',
      color: 'bg-blue-100 text-blue-600',
    },
    {
      icon: <FileText size={20} />,
      text: 'Summarize the uploaded document',
      color: 'bg-green-100 text-green-600',
    },
    {
      icon: <Zap size={20} />,
      text: 'Explain quantum computing',
      color: 'bg-purple-100 text-purple-600',
    },
    {
      icon: <MessageSquare size={20} />,
      text: 'Draft a professional email',
      color: 'bg-[#e8e3fc] text-[#5b42dc]',
    },
  ]
  return (
    <div className="h-full flex flex-col items-center justify-center p-8 text-center">
      <motion.div
        initial={{
          opacity: 0,
          scale: 0.9,
        }}
        animate={{
          opacity: 1,
          scale: 1,
        }}
        transition={{
          duration: 0.5,
        }}
        className="max-w-2xl w-full"
      >
        <div className="w-20 h-20 mx-auto flex items-center justify-center mb-8">
          <img src="/chat.png" alt="Logo" className="w-20 h-20" />
        </div>

        <h1 className="text-3xl font-bold text-slate-900 mb-4">
          Welcome to AIChat
        </h1>
        <p className="text-slate-500 text-lg mb-12 max-w-lg mx-auto">
          Your professional AI assistant. Select a model, upload documents, or
          start typing to begin.
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {suggestions.map((item, index) => (
            <motion.div
              key={index}
              initial={{
                opacity: 0,
                y: 20,
              }}
              animate={{
                opacity: 1,
                y: 0,
              }}
              transition={{
                delay: 0.1 * index,
              }}
              className="p-4 bg-white border border-slate-200 rounded-xl hover:border-[#5b42dc]/50 hover:shadow-md transition-all cursor-pointer text-left flex items-center gap-4 group"
            >
              <div
                className={`p-2 rounded-lg ${item.color} group-hover:scale-110 transition-transform`}
              >
                {item.icon}
              </div>
              <span className="text-slate-700 font-medium">{item.text}</span>
            </motion.div>
          ))}
        </div>
      </motion.div>
    </div>
  )
}
