import React, { useState } from 'react';
import { askAI, formatAIResponse } from '../utils/aiClient';

export default function AskAI() {
  const [query, setQuery] = useState('');
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleAsk = async (e) => {
    e.preventDefault();
    if (!query.trim()) {
      setError('Please enter a question.');
      return;
    }

    setLoading(true);
    setError(null);
    setResponse(null);

    try {
      const result = await askAI(query);
      const formatted = formatAIResponse(result);
      setResponse(formatted);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          err.message ||
          'Failed to get answer from AI.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-slate-800 rounded-lg p-6 shadow">
        <h2 className="text-2xl font-bold mb-4 text-slate-900 dark:text-white">
          Ask AI
        </h2>
        <form onSubmit={handleAsk} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              Your Question
            </label>
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask anything about the platform or related topics..."
              rows="4"
              className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-700 text-slate-900 dark:text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-semibold py-2 px-4 rounded-lg transition"
          >
            {loading ? 'Asking AI...' : 'Ask AI'}
          </button>
        </form>

        {error && (
          <div className="mt-4 p-4 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 rounded text-red-700 dark:text-red-400">
            {error}
          </div>
        )}

        {response && (
          <div className="mt-6 space-y-4">
            <div className="bg-slate-50 dark:bg-slate-700 p-4 rounded-lg">
              <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">
                Answer
              </h3>
              <p className="text-slate-700 dark:text-slate-300 whitespace-pre-wrap">
                {response.answer}
              </p>
              <p className="text-sm text-slate-500 dark:text-slate-400 mt-3">
                Model: {response.model}
              </p>
            </div>

            {response.citations && response.citations.length > 0 && (
              <div className="bg-blue-50 dark:bg-blue-900/30 p-4 rounded-lg">
                <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">
                  Citations
                </h3>
                <ul className="space-y-2">
                  {response.citations.map((citation, idx) => (
                    <li
                      key={idx}
                      className="text-sm text-slate-700 dark:text-slate-300"
                    >
                      <span className="font-mono bg-slate-200 dark:bg-slate-700 px-2 py-1 rounded">
                        [{citation.id}]
                      </span>
                      {citation.snippet && (
                        <p className="mt-1 text-xs text-slate-600 dark:text-slate-400 italic">
                          "{citation.snippet.substring(0, 100)}..."
                        </p>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
