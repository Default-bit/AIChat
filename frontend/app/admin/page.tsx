"use client";

import React, { useEffect, useState } from 'react';
import { AdminLayout } from '../../components/admin/AdminLayout';
import { DocumentCard } from '../../components/admin/DocumentCard';
import FileUploader from '../../components/FileUploader';
import { BACKEND_URL } from '../../lib/config';
import { RefreshCw, UploadCloud } from 'lucide-react';
import { Button } from '../../components/ui/Button';

interface DocumentInfo {
  filename: string;
  chunk_count: number;
}

export default function AdminPage() {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [loading, setLoading] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  async function fetchDocuments() {
    setLoading(true);
    try {
      const response = await fetch(`${BACKEND_URL}/admin/documents`);
      if (response.ok) {
        const data = await response.json();
        setDocuments(data);
      }
    } catch (error) {
      console.error('Failed to fetch documents:', error);
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(filename: string) {
    if (!confirm(`Are you sure you want to delete "${filename}"?`)) return;

    setDeletingId(filename);
    try {
      const response = await fetch(`${BACKEND_URL}/admin/documents/delete`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          filename,
        }),
      });

      if (response.ok) {
        await fetchDocuments();
      } else {
        const error = await response.json();
        alert(`Error: ${error.detail}`);
      }
    } catch (error) {
      console.error('Failed to delete document:', error);
      alert('Failed to delete document');
    } finally {
      setDeletingId(null);
    }
  }

  useEffect(() => {
    fetchDocuments();
  }, []);

  return (
    <AdminLayout>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Column: Upload */}
        <div className="lg:col-span-1 space-y-6">
          <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
            <div className="flex items-center gap-2 mb-4">
              <UploadCloud className="text-slate-700" size={24} />
              <h2 className="text-lg font-semibold text-slate-900">
                Upload Document
              </h2>
            </div>
            <p className="text-slate-500 text-sm mb-6">
              Add documents to the company knowledge base. These will be
              available for RAG queries.
            </p>
            <FileUploader
              sessionId="admin"
              onUploaded={() => fetchDocuments()}
              adminMode={true}
            />
          </div>
        </div>

        {/* Right Column: List */}
        <div className="lg:col-span-2">
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
            <div className="p-6 border-b border-slate-200 flex justify-between items-center bg-slate-50/50">
              <div>
                <h2 className="text-lg font-semibold text-slate-900">
                  Indexed Documents
                </h2>
                <p className="text-slate-500 text-sm">
                  Manage existing knowledge base files
                </p>
              </div>
              <Button
                variant="secondary"
                size="sm"
                onClick={fetchDocuments}
                isLoading={loading}
                icon={<RefreshCw size={16} />}
              >
                Refresh
              </Button>
            </div>

            <div className="p-6">
              {loading && documents.length === 0 ? (
                <div className="text-center py-12 text-slate-500">
                  Loading documents...
                </div>
              ) : documents.length === 0 ? (
                <div className="text-center py-12 bg-slate-50 rounded-lg border border-dashed border-slate-300">
                  <p className="text-slate-500">No documents uploaded yet.</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {documents.map((doc) => (
                    <DocumentCard
                      key={doc.filename}
                      doc={doc}
                      onDelete={handleDelete}
                      isDeleting={deletingId === doc.filename}
                    />
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </AdminLayout>
  );
}
