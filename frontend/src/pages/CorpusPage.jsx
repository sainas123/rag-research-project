import React, { useState } from 'react';
import { uploadDocument, deleteDocument, reindexCorpus } from '../services/api';
import { FileText, Upload, RefreshCw, Trash2, CheckCircle, Clock } from 'lucide-react';

export default function CorpusPage({ docs, refreshDocs }) {
  const [uploading, setUploading] = useState(false);
  const [reindexing, setReindexing] = useState(false);

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      await uploadDocument(formData);
      await refreshDocs();
    } catch (err) {
      alert('Upload failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this document from the corpus?')) return;
    try {
      await deleteDocument(id);
      await refreshDocs();
    } catch (err) {
      alert('Delete failed: ' + err.message);
    }
  };

  const handleReindex = async () => {
    setReindexing(true);
    try {
      await reindexCorpus();
      alert('Corpus re-indexed successfully across chunk sizes 200, 500, and 1000!');
      await refreshDocs();
    } catch (err) {
      alert('Re-indexing failed: ' + err.message);
    } finally {
      setReindexing(false);
    }
  };

  return (
    <div className="space-y-6">
      
      {/* Action Header */}
      <div className="flex items-center justify-between bg-slate-900 p-6 rounded-xl border border-slate-800 shadow-md">
        <div>
          <h2 className="text-xl font-bold text-slate-100">Document Corpus Manager</h2>
          <p className="text-xs text-slate-400 mt-1">
            Manage academic PDFs used for vector embedding generation and FAISS retrieval indexing.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={handleReindex}
            disabled={reindexing}
            className="flex items-center space-x-2 bg-slate-800 hover:bg-slate-700 text-slate-200 px-4 py-2 rounded-lg text-xs font-semibold border border-slate-700 transition disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${reindexing ? 'animate-spin' : ''}`} />
            <span>{reindexing ? 'Re-indexing...' : 'Re-index FAISS Corpus'}</span>
          </button>

          <label className="flex items-center space-x-2 bg-cyan-600 hover:bg-cyan-500 text-white px-4 py-2 rounded-lg text-xs font-semibold shadow-md cursor-pointer transition">
            <Upload className="w-4 h-4" />
            <span>{uploading ? 'Uploading...' : '+ Upload PDF'}</span>
            <input
              type="file"
              accept=".pdf"
              onChange={handleFileUpload}
              className="hidden"
              disabled={uploading}
            />
          </label>
        </div>
      </div>

      {/* Corpus Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {docs.map((doc) => (
          <div key={doc.id} className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-lg space-y-4 hover:border-slate-700 transition">
            <div className="flex items-start justify-between">
              <div className="flex items-center space-x-3">
                <div className="p-3 bg-cyan-500/10 text-cyan-400 rounded-lg border border-cyan-500/20">
                  <FileText className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="font-semibold text-slate-200 text-sm truncate max-w-[200px]" title={doc.name}>
                    {doc.name}
                  </h3>
                  <span className="text-xs text-slate-400 font-mono">{doc.id}</span>
                </div>
              </div>

              <button
                onClick={() => handleDelete(doc.id)}
                className="text-slate-500 hover:text-rose-400 p-1.5 rounded-lg hover:bg-rose-500/10 transition"
                title="Delete document"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>

            <div className="flex items-center justify-between text-xs text-slate-400 pt-3 border-t border-slate-800">
              <div className="flex items-center space-x-1">
                <Clock className="w-3.5 h-3.5" />
                <span>{doc.page_count} Pages</span>
              </div>

              <div className="flex items-center space-x-1 text-emerald-400 font-medium">
                <CheckCircle className="w-3.5 h-3.5" />
                <span className="capitalize">{doc.status}</span>
              </div>
            </div>
          </div>
        ))}
      </div>

    </div>
  );
}
