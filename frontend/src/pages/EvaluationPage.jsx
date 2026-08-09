import React, { useState, useEffect } from 'react';
import { getResults, saveEvaluation } from '../services/api';
import { CheckSquare, Save, CheckCircle2, XCircle, FileText, ChevronLeft, ChevronRight } from 'lucide-react';

export default function EvaluationPage({ experiments }) {
  const [selectedExpId, setSelectedExpId] = useState('');
  const [results, setResults] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [saving, setSaving] = useState(false);

  // Form annotation state
  const [correctness, setCorrectness] = useState(3);
  const [relevance, setRelevance] = useState(3);
  const [faithfulness, setFaithfulness] = useState(3);
  const [hallucination, setHallucination] = useState(0);
  const [notes, setNotes] = useState('');

  useEffect(() => {
    if (experiments.length > 0 && !selectedExpId) {
      setSelectedExpId(experiments[0].experiment_id);
    }
  }, [experiments]);

  useEffect(() => {
    if (selectedExpId) {
      getResults(selectedExpId).then((data) => {
        setResults(data);
        setCurrentIndex(0);
      });
    }
  }, [selectedExpId]);

  const currentResult = results[currentIndex];

  useEffect(() => {
    if (currentResult) {
      setCorrectness(currentResult.correctness_score !== null ? currentResult.correctness_score : 3);
      setRelevance(currentResult.context_relevance_score !== null ? currentResult.context_relevance_score : 3);
      setFaithfulness(currentResult.faithfulness_score !== null ? currentResult.faithfulness_score : 3);
      setHallucination(currentResult.hallucination !== null ? currentResult.hallucination : 0);
      setNotes(currentResult.evaluation_notes || '');
    }
  }, [currentResult]);

  const handleSaveEvaluation = async () => {
    if (!currentResult) return;
    setSaving(true);
    try {
      await saveEvaluation({
        result_id: currentResult.id,
        correctness_score: parseFloat(correctness),
        context_relevance_score: parseFloat(relevance),
        faithfulness_score: parseFloat(faithfulness),
        hallucination: parseInt(hallucination),
        evaluation_notes: notes
      });
      
      const updated = [...results];
      updated[currentIndex] = {
        ...updated[currentIndex],
        correctness_score: parseFloat(correctness),
        context_relevance_score: parseFloat(relevance),
        faithfulness_score: parseFloat(faithfulness),
        hallucination: parseInt(hallucination),
        evaluation_notes: notes
      };
      setResults(updated);
      alert('Evaluation saved successfully!');
    } catch (err) {
      alert('Failed to save evaluation: ' + err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      
      {/* Experiment Selector Bar */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-slate-900 p-6 rounded-xl border border-slate-800 shadow-md">
        <div>
          <h2 className="text-xl font-bold text-slate-100 flex items-center space-x-2">
            <CheckSquare className="w-5 h-5 text-emerald-400" />
            <span>Human Evaluation & Annotation Interface</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Qualitative and quantitative annotation interface for scoring Answer Correctness, Context Relevance, and Hallucinations.
          </p>
        </div>

        <select
          value={selectedExpId}
          onChange={(e) => setSelectedExpId(e.target.value)}
          className="bg-slate-950 border border-slate-700 text-slate-200 text-xs px-4 py-2.5 rounded-xl font-semibold focus:outline-none focus:border-cyan-500"
        >
          {experiments.map((e) => (
            <option key={e.experiment_id} value={e.experiment_id}>
              {e.name} ({e.completed_questions}/{e.total_questions} Qs)
            </option>
          ))}
        </select>
      </div>

      {/* Main Annotation Workspace */}
      {results.length === 0 ? (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-12 text-center text-slate-400">
          No run results found for the selected experiment. Run a benchmark experiment to evaluate results.
        </div>
      ) : (
        <div className="space-y-6">
          
          {/* Progress & Pagination Bar */}
          <div className="flex items-center justify-between bg-slate-900 px-6 py-3 rounded-xl border border-slate-800 text-xs">
            <span className="text-slate-300 font-semibold">
              Question {currentIndex + 1} of {results.length} ({currentResult.question_id})
            </span>

            <div className="flex items-center space-x-2">
              <button
                disabled={currentIndex === 0}
                onClick={() => setCurrentIndex(prev => prev - 1)}
                className="p-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg disabled:opacity-30 transition"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                disabled={currentIndex === results.length - 1}
                onClick={() => setCurrentIndex(prev => prev + 1)}
                className="p-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg disabled:opacity-30 transition"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Comparison View Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            
            {/* Left Box: Question, Ground Truth & Context */}
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
              <div className="space-y-1">
                <span className="text-[10px] font-bold uppercase tracking-wider text-cyan-400">Target Question:</span>
                <h3 className="text-base font-bold text-slate-100">{currentResult.question}</h3>
              </div>

              <div className="p-3 bg-slate-950 rounded-xl border border-slate-800 space-y-1">
                <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-400">Ground Truth Reference Answer:</span>
                <p className="text-xs text-slate-300 leading-relaxed">{currentResult.ground_truth_answer}</p>
              </div>

              {/* Retrieved Context Chunks */}
              <div className="space-y-2 pt-2">
                <span className="text-xs font-bold text-purple-400 uppercase tracking-wider">Retrieved Chunks Context:</span>
                <div className="space-y-2 max-h-60 overflow-y-auto pr-2">
                  {currentResult.retrieved_chunks && currentResult.retrieved_chunks.length > 0 ? (
                    currentResult.retrieved_chunks.map((c) => (
                      <div key={c.chunk_id} className="p-3 bg-slate-950 rounded-lg border border-slate-800 text-xs space-y-1">
                        <div className="flex justify-between font-mono text-[10px] text-slate-400">
                          <span className="text-cyan-400">Rank {c.rank} • {c.document_name} (Pg {c.page_number})</span>
                          <span className="text-purple-400">Similarity: {c.similarity_score}</span>
                        </div>
                        <p className="text-slate-300">{c.chunk_text}</p>
                      </div>
                    ))
                  ) : (
                    <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 text-xs text-slate-500 italic">
                      No retrieved context (Non-RAG Baseline mode).
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Right Box: Generated Answer & Scoring Controls */}
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-6 flex flex-col justify-between">
              
              <div className="space-y-4">
                <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider">Model Generated Answer:</span>
                <div className="p-4 bg-slate-950 rounded-xl border border-slate-800 text-xs text-slate-200 leading-relaxed min-h-[120px]">
                  {currentResult.generated_answer}
                </div>

                {/* Scoring Controls Form */}
                <div className="space-y-4 pt-4 border-t border-slate-800">
                  
                  {/* Correctness 0-3 */}
                  <div className="space-y-1.5">
                    <label className="text-xs font-bold text-slate-200 justify-between flex">
                      <span>Answer Correctness (0 to 3 scale):</span>
                      <span className="text-cyan-400 font-mono font-bold">
                        {correctness}/3 ({((correctness / 3) * 100).toFixed(0)}%)
                      </span>
                    </label>
                    <div className="grid grid-cols-4 gap-2">
                      {[0, 1, 2, 3].map((val) => (
                        <button
                          key={val}
                          type="button"
                          onClick={() => setCorrectness(val)}
                          className={`py-2 text-xs font-bold rounded-lg border transition ${
                            correctness === val
                              ? 'bg-cyan-500/20 text-cyan-400 border-cyan-500/40 shadow-inner'
                              : 'bg-slate-950 text-slate-400 border-slate-800 hover:bg-slate-800'
                          }`}
                        >
                          {val === 0 && '0 (Incorrect)'}
                          {val === 1 && '1 (Partial)'}
                          {val === 2 && '2 (Mostly)'}
                          {val === 3 && '3 (Full)'}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Context Relevance 0-3 */}
                  <div className="space-y-1.5">
                    <label className="text-xs font-bold text-slate-200 justify-between flex">
                      <span>Context Relevance (0 to 3 scale):</span>
                      <span className="text-purple-400 font-mono font-bold">{relevance}/3</span>
                    </label>
                    <div className="grid grid-cols-4 gap-2">
                      {[0, 1, 2, 3].map((val) => (
                        <button
                          key={val}
                          type="button"
                          onClick={() => setRelevance(val)}
                          className={`py-2 text-xs font-bold rounded-lg border transition ${
                            relevance === val
                              ? 'bg-purple-500/20 text-purple-400 border-purple-500/40 shadow-inner'
                              : 'bg-slate-950 text-slate-400 border-slate-800 hover:bg-slate-800'
                          }`}
                        >
                          {val === 0 && '0 (None)'}
                          {val === 1 && '1 (Slight)'}
                          {val === 2 && '2 (Mostly)'}
                          {val === 3 && '3 (High)'}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Faithfulness / Support 0-3 */}
                  <div className="space-y-1.5">
                    <label className="text-xs font-bold text-slate-200 justify-between flex">
                      <span>Faithfulness / Support (0 to 3 scale):</span>
                      <span className="text-teal-400 font-mono font-bold">{faithfulness}/3</span>
                    </label>
                    <div className="grid grid-cols-4 gap-2">
                      {[0, 1, 2, 3].map((val) => (
                        <button
                          key={val}
                          type="button"
                          onClick={() => setFaithfulness(val)}
                          className={`py-2 text-xs font-bold rounded-lg border transition ${
                            faithfulness === val
                              ? 'bg-teal-500/20 text-teal-400 border-teal-500/40 shadow-inner'
                              : 'bg-slate-950 text-slate-400 border-slate-800 hover:bg-slate-800'
                          }`}
                        >
                          {val}
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Hallucination Yes/No */}
                  <div className="space-y-1.5">
                    <label className="text-xs font-bold text-slate-200 block">Hallucinated Claims Detected?</label>
                    <div className="grid grid-cols-2 gap-2">
                      <button
                        type="button"
                        onClick={() => setHallucination(0)}
                        className={`py-2 text-xs font-bold rounded-lg border transition ${
                          hallucination === 0
                            ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500/40'
                            : 'bg-slate-950 text-slate-400 border-slate-800 hover:bg-slate-800'
                        }`}
                      >
                        No Hallucination ✓
                      </button>
                      <button
                        type="button"
                        onClick={() => setHallucination(1)}
                        className={`py-2 text-xs font-bold rounded-lg border transition ${
                          hallucination === 1
                            ? 'bg-rose-500/20 text-rose-400 border-rose-500/40'
                            : 'bg-slate-950 text-slate-400 border-slate-800 hover:bg-slate-800'
                        }`}
                      >
                        Yes (Hallucinated) ⚠
                      </button>
                    </div>
                  </div>

                  {/* Evaluation Notes */}
                  <input
                    type="text"
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    placeholder="Optional researcher notes..."
                    className="w-full bg-slate-950 border border-slate-800 text-slate-200 text-xs px-3 py-2 rounded-lg focus:outline-none focus:border-cyan-500"
                  />
                </div>
              </div>

              {/* Save Annotation Button */}
              <button
                onClick={handleSaveEvaluation}
                disabled={saving}
                className="w-full bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white py-3 rounded-xl text-xs font-bold shadow-lg flex items-center justify-center space-x-2 transition disabled:opacity-50 mt-4"
              >
                <Save className="w-4 h-4" />
                <span>{saving ? 'Saving Annotation...' : 'Save Annotation Score'}</span>
              </button>

            </div>

          </div>

        </div>
      )}

    </div>
  );
}
