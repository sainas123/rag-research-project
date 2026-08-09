import React, { useState } from 'react';
import { testSingleQuestion, runExperiment, runPrimaryMatrix } from '../services/api';
import { Sliders, Play, Search, Zap, Grid3X3 } from 'lucide-react';

export default function ExperimentConfigPage({ refreshExperiments }) {
  // Sliders state
  const [chunkSize, setChunkSize] = useState(500);
  const [topK, setTopK] = useState(5);
  const [isBaseline, setIsBaseline] = useState(false);
  const [expName, setExpName] = useState('Experiment Run');

  // Single Question Test state
  const [singleQuestion, setSingleQuestion] = useState('What is supervised learning?');
  const [singleResult, setSingleResult] = useState(null);
  const [singleLoading, setSingleLoading] = useState(false);

  // Batch Benchmark state
  const [benchmarkRunning, setBenchmarkRunning] = useState(false);
  const [matrixRunning, setMatrixRunning] = useState(false);

  const handleSingleTest = async () => {
    if (!singleQuestion.trim()) return;
    setSingleLoading(true);
    setSingleResult(null);

    try {
      const res = await testSingleQuestion({
        question: singleQuestion,
        chunk_size: chunkSize,
        top_k: topK,
        is_baseline: isBaseline,
        llm_model: 'qwen2.5:1.5b'
      });
      setSingleResult(res);
    } catch (err) {
      alert('Test failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setSingleLoading(false);
    }
  };

  const handleRunMatrix = async () => {
    if (!confirm('Launch all 7 primary experiment configurations? This runs 100 questions × 7 configs via local LLM and may take a long time.')) return;
    setMatrixRunning(true);
    try {
      const res = await runPrimaryMatrix(true);
      alert(res.message);
      await refreshExperiments();
    } catch (err) {
      alert('Matrix launch failed: ' + err.message);
    } finally {
      setMatrixRunning(false);
    }
  };

  const handleRunBenchmark = async () => {
    setBenchmarkRunning(true);
    try {
      const name = `${isBaseline ? 'Baseline-LLM' : `RAG-${chunkSize}-K${topK}`}`;
      await runExperiment({
        name: name,
        chunk_size: chunkSize,
        chunk_overlap: Math.round(chunkSize * 0.1),
        top_k: topK,
        is_baseline: isBaseline,
        llm_model: 'qwen2.5:1.5b',
        embedding_model: 'all-MiniLM-L6-v2'
      });
      alert(`Benchmark execution launched for '${name}'! Track progress in the Results dashboard.`);
      await refreshExperiments();
    } catch (err) {
      alert('Failed to launch benchmark: ' + err.message);
    } finally {
      setBenchmarkRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      
      {/* Configuration Sliders Card */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-6">
        <div className="flex items-center justify-between border-b border-slate-800 pb-4">
          <div>
            <h2 className="text-xl font-bold text-slate-100 flex items-center space-x-2">
              <Sliders className="w-5 h-5 text-cyan-400" />
              <span>Experiment Configuration Setup</span>
            </h2>
            <p className="text-xs text-slate-400 mt-1">
              Select independent variables for document chunking and retrieval window size.
            </p>
          </div>

          <div className="flex items-center space-x-2 bg-slate-950 px-3 py-1.5 rounded-lg border border-slate-800">
            <input
              type="checkbox"
              id="baselineToggle"
              checked={isBaseline}
              onChange={(e) => setIsBaseline(e.target.checked)}
              className="accent-cyan-500 rounded"
            />
            <label htmlFor="baselineToggle" className="text-xs font-semibold text-slate-300 cursor-pointer select-none">
              Baseline Mode (No RAG / Pure LLM)
            </label>
          </div>
        </div>

        {/* Sliders Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          
          {/* Chunk Size Slider */}
          <div className={`space-y-3 p-4 rounded-xl border transition ${isBaseline ? 'opacity-40 pointer-events-none bg-slate-950/40 border-slate-800' : 'bg-slate-950/60 border-slate-800'}`}>
            <div className="flex items-center justify-between">
              <label className="text-xs font-bold text-slate-200 uppercase tracking-wider">
                Document Chunk Size
              </label>
              <span className="px-3 py-1 bg-cyan-500/20 text-cyan-400 border border-cyan-500/30 text-xs font-mono font-bold rounded-md">
                {chunkSize} tokens
              </span>
            </div>
            <input
              type="range"
              min="200"
              max="1000"
              step="300" // Snap between 200, 500, 1000 (roughly 200 -> 500 -> 1000)
              value={chunkSize}
              onChange={(e) => {
                const val = parseInt(e.target.value);
                if (val < 350) setChunkSize(200);
                else if (val < 750) setChunkSize(500);
                else setChunkSize(1000);
              }}
              className="w-full h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-cyan-400"
            />
            <div className="flex justify-between text-[10px] text-slate-400 font-mono">
              <span>200 tokens (Fine)</span>
              <span>500 tokens (Balanced)</span>
              <span>1000 tokens (Macro)</span>
            </div>
          </div>

          {/* Top-K Slider */}
          <div className={`space-y-3 p-4 rounded-xl border transition ${isBaseline ? 'opacity-40 pointer-events-none bg-slate-950/40 border-slate-800' : 'bg-slate-950/60 border-slate-800'}`}>
            <div className="flex items-center justify-between">
              <label className="text-xs font-bold text-slate-200 uppercase tracking-wider">
                Retrieval Top-K Window
              </label>
              <span className="px-3 py-1 bg-purple-500/20 text-purple-400 border border-purple-500/30 text-xs font-mono font-bold rounded-md">
                K = {topK} chunks
              </span>
            </div>
            <input
              type="range"
              min="3"
              max="10"
              step="1"
              value={topK}
              onChange={(e) => {
                const val = parseInt(e.target.value);
                if (val < 4) setTopK(3);
                else if (val < 8) setTopK(5);
                else setTopK(10);
              }}
              className="w-full h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-purple-400"
            />
            <div className="flex justify-between text-[10px] text-slate-400 font-mono">
              <span>K = 3</span>
              <span>K = 5 (Standard)</span>
              <span>K = 10</span>
            </div>
          </div>

        </div>

        {/* Static Controlled Model Info */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs pt-2">
          <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
            <span className="text-slate-500 font-medium block text-[10px]">Embedding Model</span>
            <span className="text-slate-200 font-mono font-semibold">all-MiniLM-L6-v2</span>
          </div>
          <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
            <span className="text-slate-500 font-medium block text-[10px]">Local LLM</span>
            <span className="text-slate-200 font-mono font-semibold">Qwen2.5:1.5b</span>
          </div>
          <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
            <span className="text-slate-500 font-medium block text-[10px]">Vector Search</span>
            <span className="text-slate-200 font-mono font-semibold">FAISS IndexFlatIP</span>
          </div>
          <div className="p-3 bg-slate-950 rounded-lg border border-slate-800">
            <span className="text-slate-500 font-medium block text-[10px]">Chunk Overlap</span>
            <span className="text-slate-200 font-mono font-semibold">{isBaseline ? '0%' : '10% Proportional'}</span>
          </div>
        </div>
      </div>

      {/* Quick Single Question Test Section */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
        <h3 className="text-base font-bold text-slate-100 flex items-center space-x-2">
          <Search className="w-4 h-4 text-cyan-400" />
          <span>Quick Single Question Debug Mode</span>
        </h3>

        <div className="flex gap-3">
          <input
            type="text"
            value={singleQuestion}
            onChange={(e) => setSingleQuestion(e.target.value)}
            placeholder="Type a sample question..."
            className="flex-1 bg-slate-950 border border-slate-700 text-slate-200 text-xs px-4 py-2.5 rounded-xl focus:outline-none focus:border-cyan-500"
          />
          <button
            onClick={handleSingleTest}
            disabled={singleLoading}
            className="bg-cyan-600 hover:bg-cyan-500 text-white px-5 py-2.5 rounded-xl text-xs font-semibold shadow-md flex items-center space-x-2 transition disabled:opacity-50"
          >
            <Play className="w-4 h-4" />
            <span>{singleLoading ? 'Running...' : 'Run Single Test'}</span>
          </button>
        </div>

        {/* Single Test Output Results */}
        {singleResult && (
          <div className="mt-4 p-5 bg-slate-950 rounded-xl border border-slate-800 space-y-4">
            <div className="flex items-center justify-between text-xs text-slate-400 border-b border-slate-800 pb-2">
              <span className="font-semibold text-slate-300">Test Execution Output</span>
              <span className="font-mono">Total Latency: {singleResult.total_latency}s (Ret: {singleResult.retrieval_latency}s | Gen: {singleResult.generation_latency}s)</span>
            </div>

            {/* Retrieved Chunks */}
            {!isBaseline && singleResult.retrieved_chunks && (
              <div className="space-y-2">
                <span className="text-xs font-bold text-cyan-400 uppercase tracking-wider">
                  Retrieved Top-{topK} Context Chunks ({singleResult.retrieved_chunks.length} found):
                </span>
                <div className="space-y-2 max-h-48 overflow-y-auto pr-2">
                  {singleResult.retrieved_chunks.map((c) => (
                    <div key={c.chunk_id} className="p-3 bg-slate-900 rounded-lg border border-slate-800 text-xs space-y-1">
                      <div className="flex justify-between font-mono text-[10px] text-slate-400">
                        <span className="text-cyan-400 font-bold">Rank {c.rank} • {c.document_name} (Page {c.page_number})</span>
                        <span className="text-purple-400">Similarity Score: {c.similarity_score}</span>
                      </div>
                      <p className="text-slate-300">{c.chunk_text}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Generated LLM Answer */}
            <div className="space-y-1">
              <span className="text-xs font-bold text-emerald-400 uppercase tracking-wider">
                Generated LLM Answer:
              </span>
              <div className="p-4 bg-slate-900 rounded-lg border border-slate-800 text-xs text-slate-200 leading-relaxed font-sans">
                {singleResult.generated_answer}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Run Full Benchmark + Primary Matrix */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="bg-gradient-to-r from-slate-900 via-cyan-950/30 to-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl flex flex-col justify-between">
          <div>
            <h3 className="text-base font-bold text-slate-100">Run Single Configuration Benchmark</h3>
            <p className="text-xs text-slate-400 mt-1">
              Evaluates all {100} benchmark questions under the currently selected configuration only.
            </p>
          </div>
          <button
            onClick={handleRunBenchmark}
            disabled={benchmarkRunning}
            className="mt-4 bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-white px-6 py-3 rounded-xl text-xs font-bold shadow-lg flex items-center justify-center space-x-2 transition disabled:opacity-50"
          >
            <Zap className="w-4 h-4" />
            <span>{benchmarkRunning ? 'Launching...' : 'Run Benchmark'}</span>
          </button>
        </div>

        <div className="bg-gradient-to-r from-slate-900 via-purple-950/30 to-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl flex flex-col justify-between">
          <div>
            <h3 className="text-base font-bold text-slate-100">Run Primary Experiment Matrix (7 Configs)</h3>
            <p className="text-xs text-slate-400 mt-1">
              Launches Baseline + RAG-200-K5 + RAG-500-K5 + RAG-1000-K5 + RAG-500-K3 + RAG-500-K10 on the same 100 questions.
            </p>
          </div>
          <button
            onClick={handleRunMatrix}
            disabled={matrixRunning}
            className="mt-4 bg-gradient-to-r from-purple-500 to-indigo-600 hover:from-purple-400 hover:to-indigo-500 text-white px-6 py-3 rounded-xl text-xs font-bold shadow-lg flex items-center justify-center space-x-2 transition disabled:opacity-50"
          >
            <Grid3X3 className="w-4 h-4" />
            <span>{matrixRunning ? 'Launching Matrix...' : 'Run Full Research Matrix'}</span>
          </button>
        </div>
      </div>

    </div>
  );
}
