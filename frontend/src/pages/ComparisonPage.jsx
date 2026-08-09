import React, { useState, useEffect } from 'react';
import { getMatrixSummary, getStatistics, getCsvExportUrl } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { BarChart3, FileSpreadsheet } from 'lucide-react';

export default function ComparisonPage() {
  const [matrix, setMatrix] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getMatrixSummary(), getStatistics()]).then(([matrixData, statsData]) => {
      setMatrix(matrixData);
      setStats(statsData);
      setLoading(false);
    });
  }, []);

  const chunkSizeData = matrix
    .filter(m => !m.is_baseline && m.top_k === 5 && m.avg_correctness_pct !== null)
    .map(m => ({
      name: `${m.chunk_size} Tokens`,
      correctness: m.avg_correctness_pct,
      relevance: m.avg_context_relevance_pct,
      hallucination: m.hallucination_rate_pct
    }));

  const topKData = matrix
    .filter(m => !m.is_baseline && m.chunk_size === 500 && m.avg_correctness_pct !== null)
    .map(m => ({
      name: `K = ${m.top_k}`,
      correctness: m.avg_correctness_pct,
      relevance: m.avg_context_relevance_pct,
      hallucination: m.hallucination_rate_pct
    }));

  const baselineVsRag = matrix
    .filter(m => m.avg_correctness_pct !== null)
    .map(m => ({
      name: m.is_baseline ? 'Baseline LLM' : m.name.replace('RAG-', 'RAG '),
      correctness: m.avg_correctness_pct,
      type: m.is_baseline ? 'baseline' : 'rag',
    }));

  const hallucinationData = matrix
    .filter(m => m.hallucination_rate_pct !== null)
    .map(m => ({ name: m.name, rate: m.hallucination_rate_pct }));

  const relevanceData = matrix
    .filter(m => !m.is_baseline && m.avg_context_relevance_pct !== null)
    .map(m => ({ name: m.name, relevance: m.avg_context_relevance_pct }));

  if (loading) {
    return <div className="text-slate-400 text-sm p-8">Loading comparative analysis...</div>;
  }

  if (matrix.length === 0) {
    return (
      <div className="bg-slate-900 border border-slate-800 rounded-xl p-12 text-center text-slate-400">
        No results available yet. Run an experiment to generate results.
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-slate-900 p-6 rounded-xl border border-slate-800 shadow-md">
        <div>
          <h2 className="text-xl font-bold text-slate-100 flex items-center space-x-2">
            <BarChart3 className="w-5 h-5 text-cyan-400" />
            <span>Research Comparative Analysis</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Empirical comparison across chunk sizes, Top-K, and RAG vs. baseline. Similarity scores are separate from answer correctness.
          </p>
        </div>
        <a href={getCsvExportUrl()} download className="flex items-center space-x-2 bg-emerald-600 hover:bg-emerald-500 text-white px-4 py-2 rounded-lg text-xs font-bold">
          <FileSpreadsheet className="w-4 h-4" />
          <span>Export Summary CSV</span>
        </a>
      </div>

      {stats?.baseline_vs_best_rag && (
        <div className="bg-slate-900 border border-emerald-500/20 rounded-xl p-5 text-xs text-slate-300 space-y-1">
          <p><span className="text-emerald-400 font-bold">Baseline:</span> {stats.baseline_vs_best_rag.baseline_name} — {stats.baseline_vs_best_rag.baseline_correctness_pct ?? 'N/A'}% correctness</p>
          <p><span className="text-cyan-400 font-bold">Best RAG:</span> {stats.baseline_vs_best_rag.best_rag_name} — {stats.baseline_vs_best_rag.best_rag_correctness_pct ?? 'N/A'}% correctness</p>
          <p><span className="text-purple-400 font-bold">Improvement:</span> {stats.baseline_vs_best_rag.improvement_pp} percentage points</p>
          <p className="text-slate-500">{stats.baseline_vs_best_rag.note}</p>
        </div>
      )}

      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl overflow-x-auto">
        <h3 className="text-base font-bold text-slate-100 mb-4">Experimental Matrix Results</h3>
        <table className="w-full text-left text-xs border-collapse">
          <thead>
            <tr className="border-b border-slate-800 text-slate-400 font-bold uppercase bg-slate-950/60">
              <th className="p-3">Configuration</th>
              <th className="p-3">Chunk</th>
              <th className="p-3">Top-K</th>
              <th className="p-3">Correctness (%)</th>
              <th className="p-3">Std Dev</th>
              <th className="p-3">Context Rel.</th>
              <th className="p-3">Hallucination</th>
              <th className="p-3">Evaluated</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800 text-slate-300 font-mono">
            {matrix.map((row) => (
              <tr key={row.experiment_id} className="hover:bg-slate-800/40">
                <td className="p-3 font-sans font-bold text-slate-100">{row.name}</td>
                <td className="p-3">{row.is_baseline ? 'N/A' : row.chunk_size}</td>
                <td className="p-3">{row.is_baseline ? 'N/A' : row.top_k}</td>
                <td className="p-3 text-emerald-400 font-bold">{row.avg_correctness_pct ?? 'Pending'}</td>
                <td className="p-3">{row.std_correctness_pct ?? '—'}</td>
                <td className="p-3">{row.avg_context_relevance_pct ?? 'N/A'}</td>
                <td className="p-3 text-rose-400">{row.hallucination_rate_pct ?? 'Pending'}</td>
                <td className="p-3">{row.total_evaluated}/{row.total_questions}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <ChartCard title="Chart 1: Chunk Size vs Correctness" subtitle="Fixed Top-K = 5" data={chunkSizeData} bars={[
          { key: 'correctness', name: 'Correctness (%)', fill: '#38bdf8' },
          { key: 'relevance', name: 'Context Relevance (%)', fill: '#a855f7' },
        ]} />
        <ChartCard title="Chart 2: Top-K vs Correctness" subtitle="Fixed Chunk = 500" data={topKData} bars={[
          { key: 'correctness', name: 'Correctness (%)', fill: '#10b981' },
          { key: 'hallucination', name: 'Hallucination (%)', fill: '#f43f5e' },
        ]} />
        <ChartCard title="Chart 3: RAG vs Baseline" subtitle="Answer Correctness" data={baselineVsRag} bars={[
          { key: 'correctness', name: 'Correctness (%)', fill: '#22d3ee' },
        ]} />
        <ChartCard title="Chart 4: Hallucination Comparison" subtitle="Lower is better" data={hallucinationData} bars={[
          { key: 'rate', name: 'Hallucination Rate (%)', fill: '#fb7185' },
        ]} xKey="name" />
        <ChartCard title="Chart 5: Context Relevance" subtitle="RAG configurations only" data={relevanceData} bars={[
          { key: 'relevance', name: 'Context Relevance (%)', fill: '#818cf8' },
        ]} xKey="name" />
      </div>
    </div>
  );
}

function ChartCard({ title, subtitle, data, bars, xKey = 'name' }) {
  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
      <div className="flex justify-between items-center">
        <h4 className="text-sm font-bold text-slate-200">{title}</h4>
        <span className="text-[10px] text-slate-500 font-mono">{subtitle}</span>
      </div>
      <div className="h-64">
        {data.length === 0 ? (
          <div className="h-full flex items-center justify-center text-xs text-slate-500">No evaluated data for this chart yet.</div>
        ) : (
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey={xKey} stroke="#94a3b8" fontSize={10} />
              <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={11} />
              <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }} />
              <Legend />
              {bars.map(b => (
                <Bar key={b.key} dataKey={b.key} name={b.name} fill={b.fill} radius={[4, 4, 0, 0]} />
              ))}
            </BarChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
}
