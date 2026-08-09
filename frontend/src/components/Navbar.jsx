import React from 'react';
import { LayoutDashboard, FileText, HelpCircle, Sliders, CheckSquare, BarChart3, Cpu, Server } from 'lucide-react';

const navItems = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'corpus', label: 'PDF Corpus', icon: FileText },
  { id: 'questions', label: '100 Benchmark Qs', icon: HelpCircle },
  { id: 'experiment', label: 'Experiment Control', icon: Sliders },
  { id: 'evaluation', label: 'Human Evaluation', icon: CheckSquare },
  { id: 'analytics', label: 'Results & Charts', icon: BarChart3 },
];

export default function Navbar({ activeTab, setActiveTab, systemStatus }) {
  return (
    <header className="bg-slate-900 border-b border-slate-800 sticky top-0 z-50 shadow-lg">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          
          {/* Logo & Research Header */}
          <div className="flex items-center space-x-3">
            <div className="w-9 h-9 rounded-lg bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center font-bold text-white shadow-md">
              RAG
            </div>
            <div>
              <h1 className="text-base font-bold text-slate-100 leading-tight">
                RAG Performance Analysis System
              </h1>
              <p className="text-xs text-cyan-400 font-medium">
                IGDTUW AI/ML Research Platform
              </p>
            </div>
          </div>

          {/* Navigation Items */}
          <nav className="flex space-x-1 sm:space-x-2">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`flex items-center space-x-2 px-3 py-2 rounded-md text-xs font-semibold transition-all ${
                    isActive
                      ? 'bg-cyan-600/20 text-cyan-400 border border-cyan-500/30 shadow-inner'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* System Status Pill */}
          <div className="flex items-center space-x-2 bg-slate-950 px-3 py-1.5 rounded-full border border-slate-800 text-xs">
            <Cpu className="w-3.5 h-3.5 text-cyan-400" />
            <span className="text-slate-300 font-mono">Qwen2.5 (Local)</span>
            <div className={`w-2 h-2 rounded-full ${systemStatus?.ollama_available ? 'bg-emerald-500 animate-pulse' : 'bg-amber-500'}`} />
          </div>

        </div>
      </div>
    </header>
  );
}
