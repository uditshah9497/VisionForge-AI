import React, { useState } from 'react';
import { Plus, Upload, RefreshCw, Download, AlertCircle } from 'lucide-react';
import { api } from '../../services/api';
import { Dataset } from '../../types';

interface SyntheticStudioViewProps {
  datasets: Dataset[];
  selectedDataset: any;
  onRefresh: () => void;
}

export const SyntheticStudioView: React.FC<SyntheticStudioViewProps> = ({
  datasets,
  selectedDataset,
  onRefresh
}) => {
  const [generating, setGenerating] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    domain: 'Assembly',
    image_family: 'Standard',
    image_count: 50,
    components_per_scene: 5,
    difficulty: 'medium',
    defect_types: ['missing_component', 'misalignment'],
    lighting: 'neutral',
    seed: 42
  });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: name === 'image_count' || name === 'components_per_scene' || name === 'seed'
        ? parseInt(value, 10)
        : value
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setGenerating(true);
    setError('');
    setSuccess('');

    try {
      await api.generateDataset(formData);
      setSuccess('Dataset generation started! Check back in a few moments.');
      setFormData({
        name: '',
        description: '',
        domain: 'Assembly',
        image_family: 'Standard',
        image_count: 50,
        components_per_scene: 5,
        difficulty: 'medium',
        defect_types: ['missing_component', 'misalignment'],
        lighting: 'neutral',
        seed: 42
      });
      setTimeout(onRefresh, 2000);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Synthetic Studio</h1>
          <p className="text-sm text-slate-400 mt-1">Generate parametric industrial assembly benchmark datasets</p>
        </div>
        <button
          onClick={onRefresh}
          className="p-2 hover:bg-slate-800 rounded-lg text-slate-400 hover:text-slate-200 transition-colors"
        >
          <RefreshCw className="w-5 h-5" />
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Generation Form */}
        <div className="lg:col-span-2 panel-card p-6 space-y-4">
          <h2 className="text-lg font-semibold text-white">Create New Synthetic Dataset</h2>

          {error && (
            <div className="p-3 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-sm flex items-start gap-2">
              <AlertCircle className="w-4 h-4 mt-0.5 flex-shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {success && (
            <div className="p-3 bg-emerald-500/10 border border-emerald-500/30 rounded text-emerald-400 text-sm">
              {success}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-2">Dataset Name</label>
                <input
                  type="text"
                  name="name"
                  value={formData.name}
                  onChange={handleInputChange}
                  required
                  placeholder="e.g., Assembly-Q4-Industrial"
                  className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm placeholder-slate-500 focus:border-cyan-500 focus:outline-none transition-colors"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-2">Domain</label>
                <select
                  name="domain"
                  value={formData.domain}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm focus:border-cyan-500 focus:outline-none transition-colors"
                >
                  <option>Assembly</option>
                  <option>Manufacturing</option>
                  <option>Inspection</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-2">Description</label>
              <input
                type="text"
                name="description"
                value={formData.description}
                onChange={handleInputChange}
                placeholder="Optional description"
                className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm placeholder-slate-500 focus:border-cyan-500 focus:outline-none transition-colors"
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-2">Image Family</label>
                <select
                  name="image_family"
                  value={formData.image_family}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm focus:border-cyan-500 focus:outline-none transition-colors"
                >
                  <option>Standard</option>
                  <option>Premium</option>
                  <option>Minimal</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-2">Difficulty</label>
                <select
                  name="difficulty"
                  value={formData.difficulty}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm focus:border-cyan-500 focus:outline-none transition-colors"
                >
                  <option value="easy">Easy</option>
                  <option value="medium">Medium</option>
                  <option value="hard">Hard</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-2">Image Count</label>
                <input
                  type="number"
                  name="image_count"
                  value={formData.image_count}
                  onChange={handleInputChange}
                  min="10"
                  max="500"
                  className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm focus:border-cyan-500 focus:outline-none transition-colors"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-2">Components/Scene</label>
                <input
                  type="number"
                  name="components_per_scene"
                  value={formData.components_per_scene}
                  onChange={handleInputChange}
                  min="2"
                  max="15"
                  className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm focus:border-cyan-500 focus:outline-none transition-colors"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-2">Seed</label>
                <input
                  type="number"
                  name="seed"
                  value={formData.seed}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm focus:border-cyan-500 focus:outline-none transition-colors"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={generating}
              className="w-full px-4 py-2.5 bg-cyan-500 hover:bg-cyan-400 disabled:opacity-50 text-black font-semibold rounded-lg transition-colors flex items-center justify-center gap-2"
            >
              <Plus className="w-4 h-4" />
              {generating ? 'Generating...' : 'Generate Dataset'}
            </button>
          </form>
        </div>

        {/* Recent Datasets */}
        <div className="panel-card p-6 space-y-4">
          <h2 className="text-lg font-semibold text-white">Recent Datasets</h2>
          <div className="space-y-2">
            {datasets.slice(0, 5).map(ds => (
              <div key={ds.id} className="p-3 bg-slate-900/50 rounded-lg border border-slate-800 hover:border-slate-700 cursor-pointer transition-colors">
                <p className="text-sm font-medium text-white truncate">{ds.name}</p>
                <p className="text-xs text-slate-400 mt-1">{ds.num_scenes} scenes • Seed: {ds.seed}</p>
              </div>
            ))}
            {datasets.length === 0 && (
              <p className="text-xs text-slate-400 text-center py-6">No datasets yet</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
