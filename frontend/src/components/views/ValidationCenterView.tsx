import React, { useState, useEffect } from 'react';
import { CheckCircle2, AlertTriangle, Clock, Zap } from 'lucide-react';
import { api } from '../../services/api';
import { ValidationSummary } from '../../types';

export const ValidationCenterView: React.FC = () => {
  const [validation, setValidation] = useState<ValidationSummary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadValidation = async () => {
      try {
        const data = await api.getValidationSummary();
        setValidation(data);
      } catch (err) {
        console.error('Failed to load validation summary:', err);
      } finally {
        setLoading(false);
      }
    };
    loadValidation();
  }, []);

  if (loading) {
    return <div className="text-center py-12 text-slate-400">Loading validation data...</div>;
  }

  const stats = [
    {
      label: 'Total Questions Validated',
      value: validation?.total_questions || 0,
      icon: CheckCircle2,
      color: 'text-blue-400'
    },
    {
      label: 'Passed Validation',
      value: validation?.passed_questions || 0,
      icon: CheckCircle2,
      color: 'text-emerald-400'
    },
    {
      label: 'Rejected Questions',
      value: validation?.failed_questions || 0,
      icon: AlertTriangle,
      color: 'text-amber-400'
    },
    {
      label: 'Pass Rate',
      value: `${validation?.pass_rate || 0}%`,
      icon: Zap,
      color: 'text-purple-400'
    }
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Validation Center</h1>
        <p className="text-sm text-slate-400 mt-1">8-stage automated quality gating for all generated tasks</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {stats.map((stat, idx) => {
          const Icon = stat.icon;
          return (
            <div key={idx} className="panel-card p-4 border border-slate-700">
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs font-semibold text-slate-400">{stat.label}</span>
                <Icon className={`w-4 h-4 ${stat.color}`} />
              </div>
              <div className="text-2xl font-bold text-white">{stat.value}</div>
            </div>
          );
        })}
      </div>

      {/* Validation Pipeline */}
      <div className="panel-card p-6">
        <h2 className="text-lg font-semibold text-white mb-4">Validation Pipeline</h2>
        <div className="space-y-3">
          {[
            { stage: 'Image Quality', desc: 'Verify rendered image integrity' },
            { stage: 'Question Grammar', desc: 'Syntax and semantic validation' },
            { stage: 'Ground Truth Feasibility', desc: 'Verifiable without LLM' },
            { stage: 'No Answer Leakage', desc: 'Zero ground truth exposure' },
            { stage: 'Difficulty Consistency', desc: 'Proper difficulty classification' },
            { stage: 'Category Accuracy', desc: 'Correct reasoning category' },
            { stage: 'Task Uniqueness', desc: 'No duplicate question patterns' },
            { stage: 'Final Certification', desc: 'Approved for benchmarking' }
          ].map((item, idx) => (
            <div key={idx} className="flex items-center gap-3 p-3 bg-slate-900/50 rounded-lg border border-slate-800">
              <div className="w-8 h-8 rounded-full bg-cyan-500/20 border border-cyan-500/50 flex items-center justify-center text-xs font-semibold text-cyan-400">
                {idx + 1}
              </div>
              <div>
                <p className="text-sm font-medium text-white">{item.stage}</p>
                <p className="text-xs text-slate-400">{item.desc}</p>
              </div>
              <CheckCircle2 className="w-4 h-4 text-emerald-400 ml-auto" />
            </div>
          ))}
        </div>
      </div>

      {/* Validation Rules */}
      <div className="panel-card p-6">
        <h2 className="text-lg font-semibold text-white mb-4">Validation Rules</h2>
        <div className="space-y-2 text-sm text-slate-300">
          <p>✓ All questions must have verifiable ground truth without reference to external data</p>
          <p>✓ No question can contain the expected answer or hints in the question text</p>
          <p>✓ Ground truth must be deterministic and reproducible</p>
          <p>✓ Questions must map to exactly one reasoning category</p>
          <p>✓ Difficulty levels must match question complexity</p>
          <p>✓ Images must render without errors and be properly sized</p>
        </div>
      </div>
    </div>
  );
};
