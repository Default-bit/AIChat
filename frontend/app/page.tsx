"use client";

import React, { useEffect, useState, useRef, useCallback } from 'react';
import { ChatLayout } from '../components/chat/ChatLayout';
import { MessageBubble } from '../components/chat/MessageBubble';
import { ChatInput } from '../components/chat/ChatInput';
import { EmptyState } from '../components/chat/EmptyState';
import { Modal } from '../components/ui/Modal';
import FileUploader from '../components/FileUploader';
import { BACKEND_URL } from '../lib/config';
import { Session } from '../components/chat/SessionSidebar';

// Generate or retrieve persistent user ID for cross-session memory
function getUserId(): string {
  if (typeof window === 'undefined') return 'anonymous';
  let userId = localStorage.getItem('aichat_user_id');
  if (!userId) {
    userId = `user-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
    localStorage.setItem('aichat_user_id', userId);
  }
  return userId;
}

// Generate a new user ID (for testing different users)
function generateNewUserId(): string {
  const newId = `user-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  localStorage.setItem('aichat_user_id', newId);
  return newId;
}

export default function ChatPage() {
  // State
  const [messages, setMessages] = useState<any[]>([]);
  const [sessionId, setSessionId] = useState(`session-${Date.now()}`);
  const [userId, setUserId] = useState<string>('anonymous');
  const [loading, setLoading] = useState(false);
  const [showUploader, setShowUploader] = useState(false);
  const [streamStatus, setStreamStatus] = useState<'idle' | 'thinking' | 'generating'>('idle');

  // Sessions State
  const [sessions, setSessions] = useState<Session[]>([]);
  const [isLoadingSessions, setIsLoadingSessions] = useState(true);

  // Controls State
  const [model, setModel] = useState('gpt-4o-mini');
  const [temperature, setTemperature] = useState(0.7);
  const [thinkingMode, setThinkingMode] = useState(false);
  const [topP, setTopP] = useState(1.0);
  const [topK, setTopK] = useState(50);

  // Initialize userId on mount
  useEffect(() => {
    const id = getUserId();
    console.log('User ID loaded:', id);
    setUserId(id);
  }, []);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Scroll to bottom
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({
      behavior: 'smooth',
    });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Load sessions list
  const loadSessions = useCallback(async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/chat/sessions`);
      if (!response.ok) throw new Error('Failed to load sessions');
      const data = await response.json();
      setSessions(data.sessions);
    } catch (error) {
      console.error('Failed to load sessions:', error);
    } finally {
      setIsLoadingSessions(false);
    }
  }, []);

  // Load sessions on mount
  useEffect(() => {
    loadSessions();
  }, [loadSessions]);

  // Load history when session changes
  useEffect(() => {
    loadHistory();
  }, [sessionId]);

  async function loadHistory() {
    setLoading(true);
    try {
      const response = await fetch(`${BACKEND_URL}/chat/history/${sessionId}`);
      if (!response.ok) throw new Error('Failed to load');
      const data = await response.json();
      const parsedMessages = data.history.map((item: string) => {
        const [role, ...contentParts] = item.split(':');
        return {
          role: role,
          content: contentParts.join(':'),
        };
      });
      setMessages(parsedMessages);
    } catch (error) {
      console.error('Failed to load history:', error);
      setMessages([]);
    } finally {
      setLoading(false);
    }
  }

  async function clearHistory() {
    if (!confirm('Clear history for this session?')) return;
    try {
      await fetch(`${BACKEND_URL}/chat/history/${sessionId}`, {
        method: 'DELETE',
      });
      setMessages([]);
      // Refresh sessions list
      loadSessions();
    } catch (error) {
      console.error('Failed to clear history:', error);
    }
  }

  function handleNewSession() {
    const newId = `session-${Date.now()}`;
    setSessionId(newId);
    setMessages([]);
  }

  function handleSwitchUser() {
    if (!confirm('Switch to a new user? This will create a fresh user with no memories.')) return;
    const newId = generateNewUserId();
    console.log('🔑 Switched to new user:', newId);
    setUserId(newId);
    handleNewSession(); // Also start a fresh session
  }

  async function handleDeleteSession(targetSessionId: string) {
    if (!confirm('Delete this session?')) return;
    try {
      await fetch(`${BACKEND_URL}/chat/sessions/${targetSessionId}`, {
        method: 'DELETE',
      });
      // Refresh sessions list
      await loadSessions();
      // If we deleted the current session, create a new one
      if (targetSessionId === sessionId) {
        handleNewSession();
      }
    } catch (error) {
      console.error('Failed to delete session:', error);
    }
  }

  async function handleSend(input: string, file?: File) {
    // Upload file first if attached
    let fileInfo: { name: string; chunks: number } | null = null;
    
    if (file) {
      try {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('session_id', sessionId);
        
        const uploadResponse = await fetch(`${BACKEND_URL}/documents/upload`, {
          method: 'POST',
          body: formData,
        });
        
        if (uploadResponse.ok) {
          const data = await uploadResponse.json();
          fileInfo = { name: file.name, chunks: data.chunks_stored };
        }
      } catch (error) {
        console.error('File upload failed:', error);
      }
    }

    const userMessage = input.trim() || (fileInfo ? `Uploaded: ${fileInfo.name}` : '');
    if (!userMessage) return;

    // Build display content with file attachment info
    const displayContent = fileInfo 
      ? `📎 **${fileInfo.name}** _(${fileInfo.chunks} chunks indexed)_\n\n${input}`
      : input;

    setMessages((prev) => [
      ...prev,
      {
        role: 'user',
        content: displayContent,
      },
    ]);

    // Optimistic update for assistant message
    const newAssistant = {
      role: 'assistant',
      content: '',
      status: thinkingMode ? 'thinking' : 'generating',
    };
    setMessages((prev) => [...prev, newAssistant]);
    setStreamStatus(thinkingMode ? 'thinking' : 'generating');

    const msgIndex = messages.length + 1; // +1 because we added user message

    try {
      console.log('Sending message with user_id:', userId);
      const response = await fetch(`${BACKEND_URL}/chat/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userMessage,
          session_id: sessionId,
          user_id: userId,
          model,
          temperature,
          top_p: topP,
          top_k: topK,
          thinking_mode: thinkingMode,
        }),
      });

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) return;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const text = decoder.decode(value, { stream: true });
        const lines = text.split('\n\n').filter((l) => l.startsWith('data: '));

        lines.forEach((line) => {
          const rawChunk = line.replace('data: ', '');
          // JSON parse to handle structured events
          let parsed: any;
          try {
            parsed = JSON.parse(rawChunk);
          } catch {
            parsed = { type: 'text', content: rawChunk }; // fallback
          }
          
          // Handle status events
          if (parsed.type === 'status') {
            setStreamStatus(parsed.status);
            setMessages((prev) => {
              const updated = [...prev];
              if (updated[msgIndex]) {
                updated[msgIndex] = {
                  ...updated[msgIndex],
                  status: parsed.status,
                };
              }
              return updated;
            });
            return;
          }
          
          // Handle text content
          const chunk = parsed.type === 'text' ? parsed.content : parsed;
          setMessages((prev) => {
            const updated = [...prev];
            // Safety check
            if (updated[msgIndex]) {
              updated[msgIndex] = {
                ...updated[msgIndex],
                content: updated[msgIndex].content + chunk,
                status: 'generating',
              };
            }
            return updated;
          });
        });
      }
      
      // Stream complete
      setStreamStatus('idle');
      setMessages((prev) => {
        const updated = [...prev];
        if (updated[msgIndex]) {
          updated[msgIndex] = {
            ...updated[msgIndex],
            status: undefined,
          };
        }
        return updated;
      });
      // Refresh sessions list to update titles
      loadSessions();
    } catch (error) {
      console.error('Error sending message:', error);
      setMessages((prev) => {
        const updated = [...prev];
        if (updated[msgIndex]) {
          updated[msgIndex] = {
            ...updated[msgIndex],
            content:
              updated[msgIndex].content +
              '\n\n*[Error: Failed to get response]*',
          };
        }
        return updated;
      });
    }
  }

  return (
    <ChatLayout
      sessionId={sessionId}
      setSessionId={setSessionId}
      userId={userId}
      onSwitchUser={handleSwitchUser}
      onClearHistory={clearHistory}
      sessions={sessions}
      onNewSession={handleNewSession}
      onDeleteSession={handleDeleteSession}
      isLoadingSessions={isLoadingSessions}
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
    >
      <div className="flex flex-col h-full">
        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          <div className="max-w-4xl mx-auto">
            {messages.length === 0 ? (
              <EmptyState />
            ) : (
              <>
                {messages.map((msg, i) => (
                  <MessageBubble
                    key={i}
                    role={msg.role}
                    content={msg.content}
                    status={msg.status}
                  />
                ))}
                {/* Invisible element to scroll to */}
                <div ref={messagesEndRef} />
              </>
            )}
          </div>
        </div>

        {/* Input Area */}
        <ChatInput
          onSend={handleSend}
          isLoading={streamStatus !== 'idle'}
        />
      </div>

      {/* Upload Modal - kept for admin or bulk uploads */}
      <Modal
        isOpen={showUploader}
        onClose={() => setShowUploader(false)}
        title="Upload Document"
      >
        <FileUploader
          sessionId={sessionId}
          onUploaded={() => {
            setTimeout(() => setShowUploader(false), 1500);
          }}
        />
      </Modal>
    </ChatLayout>
  );
}
