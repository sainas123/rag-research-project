import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import Dashboard from './pages/Dashboard';
import CorpusPage from './pages/CorpusPage';
import QuestionsPage from './pages/QuestionsPage';
import ExperimentConfigPage from './pages/ExperimentConfigPage';
import EvaluationPage from './pages/EvaluationPage';
import ComparisonPage from './pages/ComparisonPage';
import { getSystemStatus, getDocuments, getQuestions, getExperiments, getMatrixSummary } from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [systemStatus, setSystemStatus] = useState(null);
  const [docs, setDocs] = useState([]);
  const [questions, setQuestions] = useState([]);
  const [experiments, setExperiments] = useState([]);
  const [summaryData, setSummaryData] = useState([]);

  const loadAllData = async () => {
    try {
      const [statusRes, docsRes, questRes, expsRes, summaryRes] = await Promise.all([
        getSystemStatus(),
        getDocuments(),
        getQuestions(),
        getExperiments(),
        getMatrixSummary()
      ]);
      setSystemStatus(statusRes);
      setDocs(docsRes);
      setQuestions(questRes);
      setExperiments(expsRes);
      setSummaryData(summaryRes);
    } catch (err) {
      console.error('Failed to load initial data:', err);
    }
  };

  useEffect(() => {
    loadAllData();
    const interval = setInterval(loadAllData, 10000); // Polling every 10s for experiment updates
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} systemStatus={systemStatus} />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'dashboard' && (
          <Dashboard summaryData={summaryData} docs={docs} questions={questions} experiments={experiments} systemStatus={systemStatus} />
        )}
        {activeTab === 'corpus' && (
          <CorpusPage docs={docs} refreshDocs={loadAllData} />
        )}
        {activeTab === 'questions' && (
          <QuestionsPage questions={questions} refreshQuestions={loadAllData} />
        )}
        {activeTab === 'experiment' && (
          <ExperimentConfigPage refreshExperiments={loadAllData} />
        )}
        {activeTab === 'evaluation' && (
          <EvaluationPage experiments={experiments} />
        )}
        {activeTab === 'analytics' && (
          <ComparisonPage />
        )}
      </main>

      {/* Footer */}
      <footer className="bg-slate-900 border-t border-slate-800 py-4 text-center text-xs text-slate-400 font-mono">
        Indira Gandhi Delhi Technical University for Women (IGDTUW) • RAG Evaluation Research Platform
      </footer>
    </div>
  );
}
