import React from 'react'
import Link from 'next/link'
import { motion } from 'framer-motion'
import {
  MessageSquarePlus,
  MessageSquare,
  Search,
  Trash2,
  Settings,
  X,
  UserPlus,
} from 'lucide-react'

export interface Session {
  id: string
  title: string
}

interface SessionSidebarProps {
  sessionId: string
  setSessionId: (id: string) => void
  userId: string
  onSwitchUser: () => void
  onClearHistory: () => void
  sessions: Session[]
  onNewSession: () => void
  onDeleteSession: (sessionId: string) => void
  isLoadingSessions?: boolean
}

export function SessionSidebar({
  sessionId,
  setSessionId,
  userId,
  onSwitchUser,
  onClearHistory,
  sessions,
  onNewSession,
  onDeleteSession,
  isLoadingSessions = false,
}: SessionSidebarProps) {
  return (
    <aside className="w-[280px] bg-slate-900 flex flex-col border-r border-slate-800 h-full text-slate-300">
      {/* Header */}
      <div className="p-4 border-b border-slate-800">
        <div className="flex items-center gap-2 mb-6">
          <img src="/chat.png" alt="Logo" className="w-8 h-8" />
          <span className="text-lg font-semibold text-white tracking-tight">
            AIChat
          </span>
        </div>

        <button
          onClick={onNewSession}
          className="w-full flex items-center gap-2 bg-slate-800 hover:bg-slate-700 text-white px-4 py-2.5 rounded-lg transition-colors border border-slate-700"
        >
          <MessageSquarePlus size={18} />
          <span className="text-sm font-medium">New Chat</span>
        </button>
      </div>

      {/* Session List */}
      <div className="flex-1 overflow-y-auto py-4 px-2 space-y-1">
        <div className="px-2 mb-2 text-xs font-semibold text-slate-500 uppercase tracking-wider">
          User ID
        </div>

        <div className="px-2 mb-4">
          <div className="flex items-center gap-2 bg-emerald-900/30 p-2 rounded border border-emerald-700/50">
            <span className="text-xs text-emerald-400 font-mono truncate flex-1" title={userId}>
              🧠 {userId.slice(0, 18)}...
            </span>
            <button
              onClick={onSwitchUser}
              className="p-1 hover:bg-emerald-800/50 rounded transition-colors"
              title="Switch to new user (for testing)"
            >
              <UserPlus size={14} className="text-emerald-400" />
            </button>
          </div>
        </div>

        <div className="px-2 mb-2 text-xs font-semibold text-slate-500 uppercase tracking-wider">
          Current Session
        </div>

        <div className="px-2 mb-6">
          <div className="flex items-center gap-2 bg-slate-800/50 p-2 rounded border border-slate-700/50">
            <span className="text-xs text-slate-400 font-mono">ID:</span>
            <input
              value={sessionId}
              onChange={(e) => setSessionId(e.target.value)}
              className="bg-transparent border-none text-sm text-white focus:ring-0 w-full p-0"
            />
          </div>
        </div>

        <div className="px-2 mb-2 text-xs font-semibold text-slate-500 uppercase tracking-wider">
          Recent Chats
        </div>

        {isLoadingSessions ? (
          <div className="px-3 py-2 text-sm text-slate-500">Loading sessions...</div>
        ) : sessions.length === 0 ? (
          <div className="px-3 py-2 text-sm text-slate-500">No sessions yet</div>
        ) : (
          sessions.map((session) => (
            <div
              key={session.id}
              className={`group w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-colors ${
                sessionId === session.id
                  ? 'bg-slate-800 text-white'
                  : 'hover:bg-slate-800/50 text-slate-400 hover:text-slate-200'
              }`}
            >
              <button
                onClick={() => setSessionId(session.id)}
                className="flex items-center gap-3 flex-1 min-w-0"
              >
                <MessageSquare size={16} className="flex-shrink-0" />
                <span className="truncate">{session.title}</span>
              </button>
              <button
                onClick={(e) => {
                  e.stopPropagation()
                  onDeleteSession(session.id)
                }}
                className="opacity-0 group-hover:opacity-100 p-1 hover:text-red-400 transition-all"
                title="Delete session"
              >
                <X size={14} />
              </button>
            </div>
          ))
        )}
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-slate-800 space-y-2">
        <button
          onClick={onClearHistory}
          className="w-full flex items-center gap-2 px-3 py-2 text-sm text-slate-400 hover:text-red-400 hover:bg-red-950/30 rounded-lg transition-colors"
        >
          <Trash2 size={16} />
          <span>Clear Current History</span>
        </button>

        <Link
          href="/admin"
          className="w-full flex items-center gap-2 px-3 py-2 text-sm text-slate-400 hover:text-white hover:bg-slate-800 rounded-lg transition-colors"
        >
          <Settings size={16} />
          <span>Admin Panel</span>
        </Link>
      </div>
    </aside>
  )
}
