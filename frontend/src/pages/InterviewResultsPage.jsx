import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import apiClient from '../utils/apiClient';

function InterviewResultsPage() {
  const navigate = useNavigate();
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedResult, setSelectedResult] = useState(null);
  const [scoreStats, setScoreStats] = useState(null);
  const [usingSampleData, setUsingSampleData] = useState(false);

  useEffect(() => {
    fetchInterviewResults();
  }, []);

  // Calculate statistics from results
  useEffect(() => {
    if (results.length === 0) {
      setScoreStats(null);
      return;
    }

    const scores = results
      .filter((r) => r.evaluation?.score)
      .map((r) => r.evaluation.score);

    if (scores.length === 0) {
      setScoreStats(null);
      return;
    }

    const avgScore = (
      scores.reduce((a, b) => a + b, 0) / scores.length
    ).toFixed(1);
    const maxScore = Math.max(...scores);
    const minScore = Math.min(...scores);

    setScoreStats({
      average: avgScore,
      highest: maxScore,
      lowest: minScore,
      total: results.length,
    });
  }, [results]);

  useEffect(() => {
    if (results.length === 0) {
      setSelectedResult(null);
      return;
    }

    if (!selectedResult) {
      setSelectedResult(results[0]);
    }
  }, [results, selectedResult]);

  const fetchInterviewResults = async () => {
    try {
      setLoading(true);
      const response = await apiClient.get('/interview/history');
      const payload = Array.isArray(response.data) ? response.data : [];

      if (payload.length === 0) {
        setError(
          'No interviews found. Complete an interview to see results here.'
        );
        setResults([]);
        setUsingSampleData(false);
      } else {
        setResults(payload);
        setUsingSampleData(false);
        setError(null);
      }
    } catch (err) {
      console.error('Failed to fetch interview history:', err);
      setError(
        err.response?.status === 404
          ? 'No interviews found. Complete an interview to see results here.'
          : 'Unable to load interview history. Please try again.'
      );
      setResults([]);
      setUsingSampleData(false);
    } finally {
      setLoading(false);
    }
  };

  const generateMockResults = () => {
    // Generate mock interview results for demo
    return [
      {
        id: 1,
        date: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000).toISOString(),
        questions_count: 5,
        duration_seconds: 450,
        evaluation: {
          score: 8.2,
          average_answer_quality: 8.0,
          strengths: ['Clear communication', 'Good technical knowledge'],
          improvements: ['More specific examples', 'Better time management'],
          tips: ['Use STAR method', 'Prepare examples'],
        },
      },
      {
        id: 2,
        date: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString(),
        questions_count: 5,
        duration_seconds: 420,
        evaluation: {
          score: 7.5,
          average_answer_quality: 7.3,
          strengths: ['Well-structured answers', 'Professional tone'],
          improvements: ['Add more details', 'Reduce filler words'],
          tips: ['Practice more technical questions'],
        },
      },
      {
        id: 3,
        date: new Date(Date.now() - 14 * 24 * 60 * 60 * 1000).toISOString(),
        questions_count: 5,
        duration_seconds: 480,
        evaluation: {
          score: 8.8,
          average_answer_quality: 8.5,
          strengths: ['Excellent communication', 'Strong technical foundation'],
          improvements: ['Nothing significant'],
          tips: ['Consider advanced topics'],
        },
      },
    ];
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      weekday: 'short',
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60);
    return `${mins} min`;
  };

  const getScoreColor = (score) => {
    if (score >= 8.5) return 'text-green-600 dark:text-green-400';
    if (score >= 7.5) return 'text-blue-600 dark:text-blue-400';
    if (score >= 6.5) return 'text-yellow-600 dark:text-yellow-400';
    return 'text-red-600 dark:text-red-400';
  };

  const getScoreBgColor = (score) => {
    if (score >= 8.5) return 'bg-green-50 dark:bg-green-900/20';
    if (score >= 7.5) return 'bg-blue-50 dark:bg-blue-900/20';
    if (score >= 6.5) return 'bg-yellow-50 dark:bg-yellow-900/20';
    return 'bg-red-50 dark:bg-red-900/20';
  };

  if (loading) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-8 shadow dark:border-slate-700 dark:bg-slate-800">
        <LoadingSpinner message="Loading your interview results..." />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <header>
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-slate-900 dark:text-slate-100">
              Interview Results
            </h1>
            <p className="mt-2 text-slate-600 dark:text-slate-300">
              Track your progress and review past interviews
            </p>
          </div>
          <button
            onClick={() => navigate('/interview')}
            className="px-6 py-2 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-lg hover:from-purple-700 hover:to-pink-700 transition-all font-medium"
          >
            New Interview
          </button>
        </div>
      </header>

      {error && (
        <Notification
          type="error"
          message={error}
          onDismiss={() => setError(null)}
        />
      )}

      {usingSampleData && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800 dark:border-amber-500/40 dark:bg-amber-500/10 dark:text-amber-200">
          Displaying sample results. Connect to the internet and retry to view
          your interview history.
        </div>
      )}

      {/* Stats Cards */}
      {scoreStats && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="rounded-lg border border-slate-200 bg-white p-6 shadow dark:border-slate-700 dark:bg-slate-800">
            <p className="text-sm font-medium text-slate-600 dark:text-slate-400">
              Total Interviews
            </p>
            <p className="mt-2 text-3xl font-bold text-slate-900 dark:text-slate-100">
              {scoreStats.total}
            </p>
          </div>

          <div className="rounded-lg border border-slate-200 bg-white p-6 shadow dark:border-slate-700 dark:bg-slate-800">
            <p className="text-sm font-medium text-slate-600 dark:text-slate-400">
              Average Score
            </p>
            <p
              className={`mt-2 text-3xl font-bold ${getScoreColor(scoreStats.average)}`}
            >
              {scoreStats.average}
            </p>
          </div>

          <div className="rounded-lg border border-slate-200 bg-white p-6 shadow dark:border-slate-700 dark:bg-slate-800">
            <p className="text-sm font-medium text-slate-600 dark:text-slate-400">
              Highest Score
            </p>
            <p className="mt-2 text-3xl font-bold text-green-600 dark:text-green-400">
              {scoreStats.highest}
            </p>
          </div>

          <div className="rounded-lg border border-slate-200 bg-white p-6 shadow dark:border-slate-700 dark:bg-slate-800">
            <p className="text-sm font-medium text-slate-600 dark:text-slate-400">
              Lowest Score
            </p>
            <p className="mt-2 text-3xl font-bold text-red-600 dark:text-red-400">
              {scoreStats.lowest}
            </p>
          </div>
        </div>
      )}

      {/* Results List and Detail View */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Results List */}
        <div className="lg:col-span-1 space-y-4">
          <h2 className="text-lg font-semibold text-slate-900 dark:text-slate-100">
            Interview History
          </h2>
          <div className="space-y-3 max-h-96 overflow-y-auto">
            {results.length > 0 ? (
              results.map((result) => (
                <button
                  key={result.id}
                  onClick={() => setSelectedResult(result)}
                  className={`w-full text-left rounded-lg border p-4 transition-all ${
                    selectedResult?.id === result.id
                      ? 'border-purple-600 bg-purple-50 dark:border-purple-400 dark:bg-purple-900/20'
                      : 'border-slate-200 bg-white hover:border-slate-300 dark:border-slate-700 dark:bg-slate-800 dark:hover:border-slate-600'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <p className="text-sm font-medium text-slate-900 dark:text-slate-100">
                        {formatDate(result.date)}
                      </p>
                      <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">
                        {result.questions_count} questions •{' '}
                        {formatDuration(result.duration_seconds)}
                      </p>
                    </div>
                    <div
                      className={`ml-3 px-3 py-1 rounded-full text-sm font-bold ${getScoreColor(
                        result.evaluation.score
                      )} ${getScoreBgColor(result.evaluation.score)}`}
                    >
                      {result.evaluation.score}
                    </div>
                  </div>
                </button>
              ))
            ) : (
              <div className="space-y-4 rounded-lg border border-dashed border-slate-300 bg-slate-50 p-6 text-center dark:border-slate-600 dark:bg-slate-800/50">
                <p className="text-sm text-slate-600 dark:text-slate-400">
                  No interviews yet. Kick off a new practice session to see
                  results here.
                </p>
                <button
                  type="button"
                  onClick={() => navigate('/interview')}
                  className="inline-flex items-center justify-center rounded-lg bg-gradient-to-r from-purple-600 to-pink-600 px-4 py-2 text-sm font-semibold text-white shadow hover:from-purple-700 hover:to-pink-700"
                >
                  Start mock interview
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Detail View */}
        <div className="lg:col-span-2">
          {selectedResult ? (
            <div className="space-y-6">
              {/* Score Card */}
              <div
                className={`rounded-lg border-2 p-8 ${getScoreBgColor(
                  selectedResult.evaluation.score
                )} border-purple-200 dark:border-purple-700`}
              >
                <div className="text-center">
                  <p className="text-sm font-medium text-slate-600 dark:text-slate-400">
                    Overall Score
                  </p>
                  <p
                    className={`mt-3 text-5xl font-bold ${getScoreColor(
                      selectedResult.evaluation.score
                    )}`}
                  >
                    {selectedResult.evaluation.score}
                    <span className="text-2xl ml-2">/10</span>
                  </p>
                </div>
              </div>

              {/* Interview Details */}
              <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-800">
                <h3 className="font-semibold text-slate-900 dark:text-slate-100 mb-4">
                  Interview Details
                </h3>
                <div className="space-y-3 text-sm">
                  <div className="flex justify-between">
                    <span className="text-slate-600 dark:text-slate-400">
                      Date:
                    </span>
                    <span className="font-medium text-slate-900 dark:text-slate-100">
                      {formatDate(selectedResult.date)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-600 dark:text-slate-400">
                      Questions:
                    </span>
                    <span className="font-medium text-slate-900 dark:text-slate-100">
                      {selectedResult.questions_count}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-600 dark:text-slate-400">
                      Duration:
                    </span>
                    <span className="font-medium text-slate-900 dark:text-slate-100">
                      {formatDuration(selectedResult.duration_seconds)}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-600 dark:text-slate-400">
                      Avg Answer Quality:
                    </span>
                    <span className="font-medium text-slate-900 dark:text-slate-100">
                      {selectedResult.evaluation.average_answer_quality}/10
                    </span>
                  </div>
                </div>
              </div>

              {/* Strengths */}
              <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-800">
                <h3 className="font-semibold text-slate-900 dark:text-slate-100 mb-4 flex items-center">
                  <span className="text-green-600 dark:text-green-400 mr-2">
                    ✓
                  </span>
                  Strengths
                </h3>
                <ul className="space-y-2">
                  {selectedResult.evaluation.strengths.map((strength, idx) => (
                    <li
                      key={idx}
                      className="text-sm text-slate-700 dark:text-slate-300 flex items-start"
                    >
                      <span className="text-green-600 dark:text-green-400 mr-2">
                        •
                      </span>
                      {strength}
                    </li>
                  ))}
                </ul>
              </div>

              {/* Improvements */}
              <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-800">
                <h3 className="font-semibold text-slate-900 dark:text-slate-100 mb-4 flex items-center">
                  <span className="text-blue-600 dark:text-blue-400 mr-2">
                    →
                  </span>
                  Areas for Improvement
                </h3>
                <ul className="space-y-2">
                  {selectedResult.evaluation.improvements.map(
                    (improvement, idx) => (
                      <li
                        key={idx}
                        className="text-sm text-slate-700 dark:text-slate-300 flex items-start"
                      >
                        <span className="text-blue-600 dark:text-blue-400 mr-2">
                          •
                        </span>
                        {improvement}
                      </li>
                    )
                  )}
                </ul>
              </div>

              {/* Tips */}
              <div className="rounded-lg border border-slate-200 bg-white p-6 dark:border-slate-700 dark:bg-slate-800">
                <h3 className="font-semibold text-slate-900 dark:text-slate-100 mb-4 flex items-center">
                  <span className="text-blue-600 dark:text-blue-400 mr-2">
                    💡
                  </span>
                  Tips for Next Time
                </h3>
                <ul className="space-y-2">
                  {selectedResult.evaluation.tips.map((tip, idx) => (
                    <li
                      key={idx}
                      className="text-sm text-slate-700 dark:text-slate-300 flex items-start"
                    >
                      <span className="text-blue-600 dark:text-blue-400 mr-2">
                        •
                      </span>
                      {tip}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          ) : (
            <div className="rounded-lg border border-dashed border-slate-300 bg-slate-50 p-12 text-center dark:border-slate-600 dark:bg-slate-800/50">
              <p className="text-slate-600 dark:text-slate-400">
                Select an interview from the list to view details
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default InterviewResultsPage;
