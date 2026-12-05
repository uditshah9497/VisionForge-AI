import React, { useState } from 'react';
import { Save, AlertCircle, CheckCircle2 } from 'lucide-react';

export const SettingsView: React.FC = () => {
  const [settings, setSettings] = useState({
    gemini_key: '',
    openai_key: '',
    anthropic_key: '',
    demo_mode: true,
    batch_size: 10,
    timeout: 60
  });

  const [saved, setSaved] = useState(false);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    setSettings(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? (e.target as HTMLInputElement).checked : value
    }));
  };

  const handleSave = () => {
    localStorage.setItem('visionforge-settings', JSON.stringify(settings));
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h1 className="text-2xl font-bold text-white">System Settings</h1>
        <p className="text-sm text-slate-400 mt-1">Configure VisionForge AI behavior and integrations</p>
      </div>

      {/* API Keys Section */}
      <div className="panel-card p-6 space-y-4">
        <h2 className="text-lg font-semibold text-white flex items-center gap-2">
          <span>🔑 API Keys</span>
          <span className="text-xs bg-blue-500/20 text-blue-400 px-2 py-1 rounded">Optional</span>
        </h2>
        <p className="text-sm text-slate-400">Leave empty to use Demo Adapter for local testing</p>

        <div className="space-y-3">
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-2">Google Gemini API Key</label>
            <input
              type="password"
              name="gemini_key"
              value={settings.gemini_key}
              onChange={handleInputChange}
              placeholder="Leave empty for demo mode"
              className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm placeholder-slate-500 focus:border-cyan-500 focus:outline-none transition-colors"
            />
            <p className="text-xs text-slate-500 mt-1">For Gemini 1.5 and 2.0 models</p>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-2">OpenAI API Key</label>
            <input
              type="password"
              name="openai_key"
              value={settings.openai_key}
              onChange={handleInputChange}
              placeholder="Leave empty for demo mode"
              className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm placeholder-slate-500 focus:border-cyan-500 focus:outline-none transition-colors"
            />
            <p className="text-xs text-slate-500 mt-1">For GPT-4o and other OpenAI models</p>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-2">Anthropic API Key</label>
            <input
              type="password"
              name="anthropic_key"
              value={settings.anthropic_key}
              onChange={handleInputChange}
              placeholder="Leave empty for demo mode"
              className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm placeholder-slate-500 focus:border-cyan-500 focus:outline-none transition-colors"
            />
            <p className="text-xs text-slate-500 mt-1">For Claude 3.5 Sonnet and other Anthropic models</p>
          </div>
        </div>
      </div>

      {/* Evaluation Settings */}
      <div className="panel-card p-6 space-y-4">
        <h2 className="text-lg font-semibold text-white">Evaluation Settings</h2>

        <div>
          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              name="demo_mode"
              checked={settings.demo_mode}
              onChange={handleInputChange}
              className="w-4 h-4 rounded bg-slate-900 border border-slate-700 text-cyan-500 focus:ring-2 focus:ring-cyan-500"
            />
            <span className="text-sm font-medium text-white">Demo Mode</span>
            <span className="text-xs bg-emerald-500/20 text-emerald-400 px-2 py-1 rounded">Offline</span>
          </label>
          <p className="text-xs text-slate-400 mt-2 ml-6">
            Use calibrated offline demo adapter instead of real model APIs. Useful for testing without consuming API credits.
          </p>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-300 mb-2">Batch Size (Questions per Run)</label>
          <input
            type="number"
            name="batch_size"
            value={settings.batch_size}
            onChange={handleInputChange}
            min="1"
            max="100"
            className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm focus:border-cyan-500 focus:outline-none transition-colors"
          />
          <p className="text-xs text-slate-500 mt-1">Number of questions to evaluate in each batch</p>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-300 mb-2">Model Timeout (seconds)</label>
          <input
            type="number"
            name="timeout"
            value={settings.timeout}
            onChange={handleInputChange}
            min="10"
            max="300"
            className="w-full px-3 py-2 bg-slate-900 border border-slate-700 rounded text-white text-sm focus:border-cyan-500 focus:outline-none transition-colors"
          />
          <p className="text-xs text-slate-500 mt-1">Maximum time to wait for model response</p>
        </div>
      </div>

      {/* Information */}
      <div className="panel-card p-6 bg-blue-500/5 border border-blue-500/20">
        <h3 className="font-semibold text-white flex items-center gap-2 mb-3">
          <AlertCircle className="w-4 h-4 text-blue-400" />
          <span>Demo Mode Information</span>
        </h3>
        <p className="text-sm text-slate-300">
          Demo Mode uses a fully calibrated offline simulator that replicates real model behavior without API calls.
          It's perfect for local development and testing. All results are clearly marked as demo data.
        </p>
      </div>

      {/* Save Button */}
      <div className="flex gap-3">
        <button
          onClick={handleSave}
          className="px-6 py-2.5 bg-cyan-500 hover:bg-cyan-400 text-black font-semibold rounded-lg transition-colors flex items-center gap-2"
        >
          <Save className="w-4 h-4" />
          Save Settings
        </button>
        {saved && (
          <div className="flex items-center gap-2 text-emerald-400 text-sm">
            <CheckCircle2 className="w-4 h-4" />
            <span>Settings saved!</span>
          </div>
        )}
      </div>
    </div>
  );
};
