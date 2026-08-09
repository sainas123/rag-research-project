import React from 'react';
import MetricCard from '../components/MetricCard';
import { FileText, HelpCircle, Activity, Award, ShieldAlert, Zap, Loader2 } from 'lucide-react';

export default function Dashboard({ summaryData, docs, questions, experiments, systemStatus }) {
  const completedExps = summaryData.filter(e => e.avg_correctness_pct !== null);
  const bestExp = completedExps.length > 0 
    ? [...completedExps].sort((a, b) => b.avg_correctness_pct - a.avg_correctness_pct)[0]
    : null;

  const runningExps = experiments.filter(e => e.status === 'running');

  return (
    <div className="space-y-6">
      
      {/* Header Banner */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl relative overflow-hidden">
        <div className="absolute right-0 top-0 w-96 h-96 bg-cyan-500/5 rounded-full blur-3xl pointer-events-none" />
        <div className="relative z-10 space-y-2">
          <span className="px-3 py-1 bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 text-xs font-semibold rounded-full uppercase tracking-wider">
            IGDTUW Research Platform
          </span>
          <h2 className="text-2xl font-bold text-slate-100">
            RAG Performance & Evaluation Experimentation Platform
          </h2>
          <p className="text-slate-400 text-sm max-w-3xl leading-relaxed">
            Systematic study evaluating the impact of document chunk size (200, 500, 1000 tokens), retrieval Top-K (3, 5, 10), 
            and RAG vs. non-RAG baseline pipelines on document-grounded question answering accuracy and hallucination rates.
          </p>
        </div>
      </div>

      {/* Primary KPI Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Document Corpus"
          value={`${docs.length} PDFs`}
          subtitle="Processed & Vector Indexed"
          icon={FileText}
          color="cyan"
        />
        <MetricCard
          title="Benchmark Dataset"
          value={`${questions.length} Questions`}
          subtitle="7 Research Categories"
          icon={HelpCircle}
          color="purple"
        />
        <MetricCard
          title="Completed Runs"
          value={`${experiments.length} Experiments`}
          subtitle="Controlled Matrix"
          icon={Activity}
          color="emerald"
        />
        <MetricCard
          title="Best Config (Dataset)"
          value={bestExp ? `${bestExp.avg_correctness_pct}%` : 'No results yet'}
          subtitle={bestExp ? `${bestExp.name} — best on current evaluation dataset` : 'Run benchmark to generate results'}
          icon={Award}
          color="amber"
        />
      </div>

      {/* Running Experiments Progress */}
      {runningExps.length > 0 && (
        <div className="bg-slate-900 border border-cyan-500/30 rounded-xl p-6 space-y-4">
          <h3 className="text-sm font-bold text-cyan-400 flex items-center space-x-2">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span>Running Experiments</span>
          </h3>
          {runningExps.map((exp) => {
            const pct = exp.total_questions ? Math.round((exp.completed_questions / exp.total_questions) * 100) : 0;
            return (
              <div key={exp.experiment_id} className="space-y-2">
                <div className="flex justify-between text-xs text-slate-300">
                  <span className="font-semibold">{exp.name}</span>
                  <span className="font-mono">Question {exp.completed_questions} / {exp.total_questions} ({pct}%)</span>
                </div>
                <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
                  <div className="h-full bg-cyan-500 transition-all duration-500" style={{ width: `${pct}%` }} />
                </div>
                {!exp.is_baseline && (
                  <p className="text-[10px] text-slate-500 font-mono">
                    Chunk: {exp.chunk_size} tokens | Top-K: {exp.top_k} | LLM: {exp.llm_model}
                  </p>
                )}
              </div>
            );
          })}
        </div>
      )}

      {bestExp && (
        <div className="bg-emerald-950/30 border border-emerald-500/20 rounded-xl p-5 text-xs text-slate-300">
          <span className="font-bold text-emerald-400">Best-performing configuration on the current evaluation dataset: </span>
          {bestExp.name} — Answer Correctness {bestExp.avg_correctness_pct}%
          {bestExp.hallucination_rate_pct !== null && ` | Hallucination Rate ${bestExp.hallucination_rate_pct}%`}
          {bestExp.avg_context_relevance_pct !== null && ` | Context Relevance ${bestExp.avg_context_relevance_pct}%`}
          <p className="text-slate-500 mt-1">This reflects your corpus, question set, and experimental conditions — not a universal optimum.</p>
        </div>
      )}

      {!bestExp && experiments.length === 0 && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 text-center text-slate-400 text-sm">
          No results available yet. Run an experiment to generate results.
        </div>
      )}

      {/* Research Matrix Summary Overview */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold text-slate-200">
            Primary Controlled Experiment Matrix
          </h3>
          <span className="text-xs text-slate-400">7 Primary Configurations</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
          <div className="p-4 rounded-lg bg-slate-950/60 border border-slate-800 space-y-2">
            <div className="flex items-center space-x-2 text-cyan-400 font-bold">
              <Zap className="w-4 h-4" />
              <span>Experiment 1: Chunk Size</span>
            </div>
            <p className="text-slate-400">Fixed Top-K = 5. Evaluates 200, 500, and 1000 token chunk sizes with proportional overlap.</p>
          </div>

          <div className="p-4 rounded-lg bg-slate-950/60 border border-slate-800 space-y-2">
            <div className="flex items-center space-x-2 text-purple-400 font-bold">
              <Activity className="w-4 h-4" />
              <span>Experiment 2: Retrieval Top-K</span>
            </div>
            <p className="text-slate-400">Fixed Chunk Size = 500 tokens. Evaluates retrieval window sizes K = 3, 5, and 10 chunks.</p>
          </div>

          <div className="p-4 rounded-lg bg-slate-950/60 border border-slate-800 space-y-2">
            <div className="flex items-center space-x-2 text-emerald-400 font-bold">
              <ShieldAlert className="w-4 h-4" />
              <span>Experiment 3: RAG vs. Baseline</span>
            </div>
            <p className="text-slate-400">Compares best RAG setup against pure LLM without retrieval on the exact same questions.</p>
          </div>
        </div>
      </div>

    </div>
  );
}
