import React from 'react'
import Link from 'next/link'
import { ArrowLeft, Shield } from 'lucide-react'
interface AdminLayoutProps {
  children: React.ReactNode
}
export function AdminLayout({ children }: AdminLayoutProps) {
  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-900">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-20 h-20 mx-auto flex items-center justify-center">
          <img src="/chat.png" alt="Logo" className="w-14 h-14" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-slate-900 leading-none">
                Admin Panel
              </h1>
              <p className="text-xs text-slate-500 mt-0.5">
                Knowledge Base Management
              </p>
            </div>
          </div>

          <Link
            href="/"
            className="flex items-center gap-2 text-sm font-medium text-slate-600 hover:text-orange-600 transition-colors"
          >
            <ArrowLeft size={16} />
            Back to Chat
          </Link>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>
    </div>
  )
}
