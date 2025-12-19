// "use client";

// import { useCallback } from "react";
// import { useDropzone } from "react-dropzone";
// import { BACKEND_URL } from "../lib/config";

// interface FileUploaderProps {
//   sessionId: string;
//   onUploaded: (data: unknown) => void;
//   adminMode?: boolean;
// }

// export default function FileUploader({ sessionId, onUploaded, adminMode = false}: FileUploaderProps) {
//   const onDrop = useCallback(async (acceptedFiles: File[]) => {
//     const file = acceptedFiles[0];
//     if (!file) return;

//     const formData = new FormData();
//     formData.append("file", file);

//     const uploadUrl = adminMode
//       ? `${BACKEND_URL}/admin/upload`
//       : `${BACKEND_URL}/documents/upload`;

//     if (!adminMode) {
//       formData.append("session_id", sessionId);
//     }

//     const res = await fetch(uploadUrl, {
//       method: "POST",
//       body: formData,
//     });


//     const data = await res.json();
//     onUploaded(data);
//   }, [sessionId]);

//   const { getRootProps, getInputProps, isDragActive } = useDropzone({ onDrop });

//   return (
//     <div
//       {...getRootProps()}
//       className="p-6 border-2 border-dashed rounded-xl text-center cursor-pointer bg-white"
//     >
//       <input {...getInputProps()} />
//       {isDragActive ? (
//         <p>Drop the file...</p>
//       ) : (
//         <p>Drag & drop or click to upload a document</p>
//       )}
//     </div>
//   );
// }


import React, { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, File, X, CheckCircle, AlertCircle } from 'lucide-react'
import { BACKEND_URL } from '../lib/config'
import { motion, AnimatePresence } from 'framer-motion'
interface FileUploaderProps {
  sessionId: string
  onUploaded: (data: any) => void
  adminMode?: boolean
}
export default function FileUploader({
  sessionId,
  onUploaded,
  adminMode = false,
}: FileUploaderProps) {
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)
  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      const file = acceptedFiles[0]
      if (!file) return
      setUploading(true)
      setError(null)
      setSuccess(false)
      const formData = new FormData()
      formData.append('file', file)
      formData.append('session_id', sessionId)
      try {
        const endpoint = adminMode
          ? `${BACKEND_URL}/admin/upload`
          : `${BACKEND_URL}/documents/upload`
        const response = await fetch(endpoint, {
          method: 'POST',
          body: formData,
        })
        if (!response.ok) {
          const errData = await response.json()
          throw new Error(errData.detail || 'Upload failed')
        }
        const data = await response.json()
        setSuccess(true)
        onUploaded(data)
      } catch (err: any) {
        setError(err.message)
      } finally {
        setUploading(false)
      }
    },
    [sessionId, onUploaded, adminMode],
  )
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    maxFiles: 1,
    accept: {
      'application/pdf': ['.pdf'],
      'text/plain': ['.txt', '.md'],
      'application/json': ['.json'],
    },
  })
  return (
    <div className="w-full">
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200 ${isDragActive ? 'border-[#5b42dc] bg-[#e8e3fc]' : 'border-slate-300 hover:border-[#5b42dc]/50 hover:bg-slate-50'}`}
      >
        <input {...getInputProps()} />

        <AnimatePresence mode="wait">
          {uploading ? (
            <motion.div
              initial={{
                opacity: 0,
              }}
              animate={{
                opacity: 1,
              }}
              exit={{
                opacity: 0,
              }}
              className="flex flex-col items-center"
            >
              <div className="w-12 h-12 border-4 border-[#e8e3fc] border-t-[#5b42dc] rounded-full animate-spin mb-4" />
              <p className="text-slate-600 font-medium">
                Uploading document...
              </p>
            </motion.div>
          ) : success ? (
            <motion.div
              initial={{
                opacity: 0,
                scale: 0.9,
              }}
              animate={{
                opacity: 1,
                scale: 1,
              }}
              exit={{
                opacity: 0,
              }}
              className="flex flex-col items-center"
            >
              <div className="w-12 h-12 bg-green-100 text-green-600 rounded-full flex items-center justify-center mb-4">
                <CheckCircle size={24} />
              </div>
              <p className="text-slate-900 font-medium">Upload Complete</p>
              <p className="text-slate-500 text-sm mt-1">
                Drag another file to replace
              </p>
            </motion.div>
          ) : (
            <motion.div
              initial={{
                opacity: 0,
              }}
              animate={{
                opacity: 1,
              }}
              exit={{
                opacity: 0,
              }}
              className="flex flex-col items-center"
            >
              <div className="w-12 h-12 bg-slate-100 text-slate-400 rounded-full flex items-center justify-center mb-4 group-hover:text-[#5b42dc] transition-colors">
                <Upload size={24} />
              </div>
              <p className="text-slate-900 font-medium mb-1">
                {isDragActive
                  ? 'Drop the file here'
                  : 'Click or drag file to upload'}
              </p>
              <p className="text-slate-500 text-xs">
                PDF, TXT, MD, JSON (Max 10MB)
              </p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {error && (
        <motion.div
          initial={{
            opacity: 0,
            y: 10,
          }}
          animate={{
            opacity: 1,
            y: 0,
          }}
          className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg flex items-center gap-2 text-red-700 text-sm"
        >
          <AlertCircle size={16} />
          <span>{error}</span>
        </motion.div>
      )}
    </div>
  )
}
