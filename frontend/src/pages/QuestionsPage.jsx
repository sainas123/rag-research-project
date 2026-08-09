import React, { useState } from 'react';
import { createQuestion, updateQuestion, deleteQuestion, importQuestionsFile } from '../services/api';
import { HelpCircle, Plus, BookOpen, Layers, Upload, Pencil, Trash2, X } from 'lucide-react';

const questionTypes = ['factual', 'conceptual', 'contextual', 'multi-sentence', 'numerical', 'comparative', 'multi-part'];
const emptyForm = {
  question: '',
  source_document: '',
  source_pages: '1',
  ground_truth_answer: '',
  question_type: 'factual',
};

export default function QuestionsPage({ questions, refreshQuestions }) {
  const [selectedType, setSelectedType] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [importing, setImporting] = useState(false);

  const filteredQuestions = questions.filter(q => {
    const matchesType = selectedType === 'all' || q.question_type === selectedType;
    const matchesSearch = q.question.toLowerCase().includes(searchTerm.toLowerCase()) ||
                          q.ground_truth_answer.toLowerCase().includes(searchTerm.toLowerCase()) ||
                          q.source_document.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesType && matchesSearch;
  });

  const openCreate = () => {
    setEditingId(null);
    setForm(emptyForm);
    setShowForm(true);
  };

  const openEdit = (q) => {
    setEditingId(q.question_id);
    setForm({
      question: q.question,
      source_document: q.source_document,
      source_pages: Array.isArray(q.source_pages) ? q.source_pages.join(', ') : String(q.source_pages),
      ground_truth_answer: q.ground_truth_answer,
      question_type: q.question_type,
    });
    setShowForm(true);
  };

  const handleSave = async () => {
    const payload = {
      ...form,
      source_pages: form.source_pages.split(',').map(s => parseInt(s.trim(), 10)).filter(n => !Number.isNaN(n)),
    };
    try {
      if (editingId) {
        await updateQuestion(editingId, payload);
      } else {
        await createQuestion(payload);
      }
      setShowForm(false);
      await refreshQuestions();
    } catch (err) {
      alert('Save failed: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleDelete = async (id) => {
    if (!confirm('Delete this question from the benchmark dataset?')) return;
    try {
      await deleteQuestion(id);
      await refreshQuestions();
    } catch (err) {
      alert('Delete failed: ' + err.message);
    }
  };

  const handleImport = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setImporting(true);
    try {
      const fd = new FormData();
      fd.append('file', file);
      await importQuestionsFile(fd, false);
      await refreshQuestions();
      alert('Questions imported successfully.');
    } catch (err) {
      alert('Import failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setImporting(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-slate-900 p-6 rounded-xl border border-slate-800 shadow-md">
        <div>
          <h2 className="text-xl font-bold text-slate-100">Benchmark Evaluation Dataset</h2>
          <p className="text-xs text-slate-400 mt-1">
            Fixed research question set with verified ground-truth answers. Import JSON/CSV or add questions manually.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <input
            type="text"
            placeholder="Search questions or answers..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="bg-slate-950 border border-slate-700 text-slate-200 text-xs px-3 py-2 rounded-lg focus:outline-none focus:border-cyan-500 w-64"
          />
          <label className="flex items-center space-x-2 bg-slate-800 hover:bg-slate-700 text-slate-200 px-3 py-2 rounded-lg text-xs font-semibold border border-slate-700 cursor-pointer">
            <Upload className="w-4 h-4" />
            <span>{importing ? 'Importing...' : 'Import JSON/CSV'}</span>
            <input type="file" accept=".json,.csv" onChange={handleImport} className="hidden" disabled={importing} />
          </label>
          <button onClick={openCreate} className="flex items-center space-x-2 bg-cyan-600 hover:bg-cyan-500 text-white px-3 py-2 rounded-lg text-xs font-semibold">
            <Plus className="w-4 h-4" />
            <span>Add Question</span>
          </button>
        </div>
      </div>

      {showForm && (
        <div className="bg-slate-900 border border-cyan-500/30 rounded-xl p-6 space-y-4">
          <div className="flex justify-between items-center">
            <h3 className="text-sm font-bold text-slate-100">{editingId ? `Edit ${editingId}` : 'New Question'}</h3>
            <button onClick={() => setShowForm(false)} className="text-slate-400 hover:text-slate-200"><X className="w-4 h-4" /></button>
          </div>
          <textarea value={form.question} onChange={(e) => setForm({ ...form, question: e.target.value })} placeholder="Question text" className="w-full bg-slate-950 border border-slate-700 rounded-lg p-3 text-xs text-slate-200" rows={2} />
          <div className="grid grid-cols-2 gap-3">
            <input value={form.source_document} onChange={(e) => setForm({ ...form, source_document: e.target.value })} placeholder="Source PDF filename" className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-200" />
            <input value={form.source_pages} onChange={(e) => setForm({ ...form, source_pages: e.target.value })} placeholder="Source pages (comma-separated)" className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-200" />
          </div>
          <select value={form.question_type} onChange={(e) => setForm({ ...form, question_type: e.target.value })} className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-200">
            {questionTypes.map(t => <option key={t} value={t}>{t}</option>)}
          </select>
          <textarea value={form.ground_truth_answer} onChange={(e) => setForm({ ...form, ground_truth_answer: e.target.value })} placeholder="Verified ground-truth answer" className="w-full bg-slate-950 border border-slate-700 rounded-lg p-3 text-xs text-slate-200" rows={3} />
          <button onClick={handleSave} className="bg-emerald-600 hover:bg-emerald-500 text-white px-4 py-2 rounded-lg text-xs font-bold">Save Question</button>
        </div>
      )}

      <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-3">
        {['all', ...questionTypes].map((type) => (
          <button
            key={type}
            onClick={() => setSelectedType(type)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold uppercase tracking-wider transition ${
              selectedType === type
                ? 'bg-cyan-500/20 text-cyan-400 border border-cyan-500/30'
                : 'bg-slate-900 text-slate-400 border border-slate-800 hover:bg-slate-800 hover:text-slate-200'
            }`}
          >
            {type}
          </button>
        ))}
      </div>

      <div className="space-y-4">
        {filteredQuestions.map((q) => (
          <div key={q.question_id} className="bg-slate-900 border border-slate-800 rounded-xl p-5 shadow-md space-y-3 hover:border-slate-700 transition">
            <div className="flex items-start justify-between">
              <div className="flex items-center space-x-3">
                <span className="px-2.5 py-1 bg-cyan-500/10 text-cyan-400 border border-cyan-500/20 font-mono text-xs font-bold rounded-md">
                  {q.question_id}
                </span>
                <h3 className="font-semibold text-slate-100 text-sm">{q.question}</h3>
              </div>
              <div className="flex items-center space-x-2">
                <span className="px-2 py-0.5 bg-slate-800 text-slate-300 text-[10px] font-semibold uppercase tracking-wider rounded border border-slate-700">
                  {q.question_type}
                </span>
                <button onClick={() => openEdit(q)} className="text-slate-400 hover:text-cyan-400 p-1"><Pencil className="w-3.5 h-3.5" /></button>
                <button onClick={() => handleDelete(q.question_id)} className="text-slate-400 hover:text-rose-400 p-1"><Trash2 className="w-3.5 h-3.5" /></button>
              </div>
            </div>

            <div className="bg-slate-950/70 p-3 rounded-lg border border-slate-800/80 space-y-1">
              <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-400">Verified Ground Truth Answer:</span>
              <p className="text-xs text-slate-300 leading-relaxed">{q.ground_truth_answer}</p>
            </div>

            <div className="flex items-center space-x-4 text-xs text-slate-400 font-mono pt-1">
              <div className="flex items-center space-x-1">
                <BookOpen className="w-3.5 h-3.5 text-slate-500" />
                <span>Source: {q.source_document}</span>
              </div>
              <div className="flex items-center space-x-1">
                <Layers className="w-3.5 h-3.5 text-slate-500" />
                <span>Pages: {Array.isArray(q.source_pages) ? q.source_pages.join(', ') : q.source_pages}</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
