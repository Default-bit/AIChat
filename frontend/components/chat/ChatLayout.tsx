import React, { useState } from 'react'
import { SessionSidebar, Session } from './SessionSidebar'
import { ControlsPanel } from './ControlsPanel'
import { Sliders } from 'lucide-react'

interface ChatLayoutProps {
  children: React.ReactNode
  sessionId: string
  setSessionId: (id: string) => void
  userId: string
  onSwitchUser: () => void
  onClearHistory: () => void
  // Session management props
  sessions: Session[]
  onNewSession: () => void
  onDeleteSession: (sessionId: string) => void
  isLoadingSessions?: boolean
  // Controls props
  model: string
  setModel: (model: string) => void
  temperature: number
  setTemperature: (val: number) => void
  topP: number
  setTopP: (val: number) => void
  topK: number
  setTopK: (val: number) => void
  thinkingMode: boolean
  setThinkingMode: (val: boolean) => void
}

export function ChatLayout({
  children,
  sessionId,
  setSessionId,
  userId,
  onSwitchUser,
  onClearHistory,
  sessions,
  onNewSession,
  onDeleteSession,
  isLoadingSessions = false,
  model,
  setModel,
  temperature,
  setTemperature,
  topP,
  setTopP,
  topK,
  setTopK,
  thinkingMode,
  setThinkingMode,
}: ChatLayoutProps) {
  const [controlsOpen, setControlsOpen] = useState(true)
  return (
    <div className="flex h-screen bg-slate-50 overflow-hidden font-sans text-slate-900">
      {/* Left Sidebar */}
      <SessionSidebar
        sessionId={sessionId}
        setSessionId={setSessionId}
        userId={userId}
        onSwitchUser={onSwitchUser}
        onClearHistory={onClearHistory}
        sessions={sessions}
        onNewSession={onNewSession}
        onDeleteSession={onDeleteSession}
        isLoadingSessions={isLoadingSessions}
      />

      {/* Main Content */}
      <main className="flex-1 flex flex-col min-w-0 relative">
        {/* Toggle for controls when closed */}
        {!controlsOpen && (
          <button
            onClick={() => setControlsOpen(true)}
            className="absolute top-4 right-4 z-20 p-2 bg-white border border-slate-200 rounded-lg shadow-sm text-slate-500 hover:text-[#5b42dc] transition-colors"
          >
            <Sliders size={20} />
          </button>
        )}

        {children}
      </main>

      {/* Right Sidebar */}
      <ControlsPanel
        isOpen={controlsOpen}
        toggleOpen={() => setControlsOpen(!controlsOpen)}
        model={model}
        setModel={setModel}
        temperature={temperature}
        setTemperature={setTemperature}
        topP={topP}
        setTopP={setTopP}
        topK={topK}
        setTopK={setTopK}
        thinkingMode={thinkingMode}
        setThinkingMode={setThinkingMode}
      />
    </div>
  )
}
