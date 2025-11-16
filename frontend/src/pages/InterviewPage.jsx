import { useEffect, useState, useRef } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import apiClient from '../utils/apiClient';

function InterviewPage() {
  const [session, setSession] = useState(null);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [answer, setAnswer] = useState('');
  const [transcript, setTranscript] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Timer state
  const [timeRemaining, setTimeRemaining] = useState(90);
  const [isTimeUp, setIsTimeUp] = useState(false);
  const timerRef = useRef(null);

  useEffect(() => {
    startInterview();
  }, []);

  // Timer effect
  useEffect(() => {
    if (!currentQuestion || isTimeUp) return;

    timerRef.current = setInterval(() => {
      setTimeRemaining((prev) => {
        if (prev <= 1) {
          setIsTimeUp(true);
          clearInterval(timerRef.current);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [currentQuestion, isTimeUp]);

  // Reset timer when question changes
  useEffect(() => {
    if (currentQuestion) {
      setTimeRemaining(currentQuestion.suggested_time_seconds || 90);
      setIsTimeUp(false);
    }
  }, [currentQuestion]);

  const startInterview = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiClient.post('/interview/start', {
        role: 'Software Engineer',
        region: 'Africa',
      });
      setSession(response.data);
      setCurrentIndex(0);
      setCurrentQuestion(response.data.questions[0]);
      setTranscript([]);
      setAnswer('');
    } catch (err) {
      setError(err.response?.data?.detail || 'Unable to start interview.');
    } finally {
      setLoading(false);
    }
  };

  const submitAnswer = async (event) => {
    event.preventDefault();
    if (!session || !currentQuestion) return;

    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.post('/interview/answer', {
        session_id: session.session_id,
        question_id: currentQuestion.id,
        answer: answer || '(No response provided)',
      });

      // Add to transcript
      setTranscript((prev) => [
        ...prev,
        {
          id: currentQuestion.id,
          question: currentQuestion.question,
          answer,
          feedback: response.data.feedback,
          critique: response.data.critique,
          followUp: response.data.follow_up_question,
          timeSpent: currentQuestion.suggested_time_seconds - timeRemaining,
        },
      ]);

      // Move to next question
      setAnswer('');
      const nextIndex = currentIndex + 1;
      if (nextIndex < session.questions.length) {
        setCurrentIndex(nextIndex);
        setCurrentQuestion(session.questions[nextIndex]);
        setTimeRemaining(
          session.questions[nextIndex].suggested_time_seconds || 90
        );
        setIsTimeUp(false);
      } else {
        setCurrentQuestion(null);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Unable to evaluate answer.');
    } finally {
      setLoading(false);
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-3xl font-bold text-slate-900 dark:text-slate-100">
          AI Interview Practice
        </h1>
        <p className="mt-2 max-w-3xl text-slate-600 dark:text-slate-300">
          Multi-turn interview with real-time feedback and AI critique. Answer
          each question within the time limit and receive detailed scoring.
        </p>
      </header>

      {error && (
        <Notification
          type="error"
          message={error}
          onDismiss={() => setError(null)}
        />
      )}

      {loading && !session && (
        <div className="rounded-lg border border-slate-200 bg-white p-8 shadow dark:border-slate-700 dark:bg-slate-800">
          <LoadingSpinner message="Starting interview session..." />
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Chat/Questions Column */}
        <div className="lg:col-span-2 space-y-6">
          {/* Current Question */}
          {session && currentQuestion && (
            <div className="rounded-lg border border-slate-200 bg-white p-6 shadow dark:border-slate-700 dark:bg-slate-800">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <span className="text-sm font-semibold text-slate-500 dark:text-slate-400">
                    Question {currentIndex + 1} of {session.questions.length}
                  </span>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-2">
                    {currentQuestion.question}
                  </h2>
                  <p className="text-sm text-slate-600 dark:text-slate-300 mt-2">
                    Topic:{' '}
                    <span className="font-semibold">
                      {currentQuestion.topic}
                    </span>
                  </p>
                </div>

                {/* Timer */}
                <div
                  className={`text-center p-4 rounded-lg font-mono font-bold text-2xl ${
                    isTimeUp
                      ? 'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-400'
                      : timeRemaining <= 15
                        ? 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-400'
                        : 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400'
                  }`}
                >
                  {formatTime(timeRemaining)}
                  {isTimeUp && <p className="text-sm font-normal">Time's up</p>}
                </div>
              </div>

              {/* Answer Form */}
              <form onSubmit={submitAnswer} className="mt-6 space-y-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                    Your Answer
                  </label>
                  <textarea
                    value={answer}
                    onChange={(e) => setAnswer(e.target.value)}
                    disabled={isTimeUp || loading}
                    placeholder="Think clearly and structure your response. Use the STAR method for behavioral questions."
                    rows="6"
                    className="w-full px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg bg-white dark:bg-slate-700 text-slate-900 dark:text-white disabled:opacity-50 disabled:cursor-not-allowed focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>

                <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
                  <span>
                    {answer.length} characters
                    {answer.trim() === '' && ' (empty)'}
                  </span>
                  <span>
                    Time:{' '}
                    {formatTime(currentQuestion.suggested_time_seconds || 90)}
                  </span>
                </div>

                <div className="flex gap-3 justify-end">
                  <button
                    type="button"
                    onClick={startInterview}
                    className="px-4 py-2 border border-slate-300 dark:border-slate-600 rounded-lg text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-700 transition"
                  >
                    Restart Interview
                  </button>
                  <button
                    type="submit"
                    disabled={loading || isTimeUp}
                    className="px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-semibold rounded-lg transition"
                  >
                    {loading
                      ? 'Submitting...'
                      : isTimeUp
                        ? "Time's Up"
                        : 'Submit Answer'}
                  </button>
                </div>
              </form>
            </div>
          )}

          {/* Interview Complete */}
          {session && !currentQuestion && (
            <div className="rounded-lg border border-green-200 dark:border-green-800 bg-green-50 dark:bg-green-900/30 p-8 text-center">
              <h2 className="text-2xl font-bold text-green-900 dark:text-green-100 mb-4">
                Interview Complete!
              </h2>
              <p className="text-green-700 dark:text-green-300 mb-6">
                You've completed all {session.questions.length} questions.
                Review your responses and feedback below.
              </p>
              <button
                onClick={startInterview}
                className="px-6 py-2 bg-green-600 hover:bg-green-700 text-white font-semibold rounded-lg"
              >
                Start New Interview
              </button>
            </div>
          )}

          {/* Transcript / Chat History */}
          {transcript.length > 0 && (
            <div className="space-y-4">
              <h3 className="text-xl font-bold text-slate-900 dark:text-slate-100">
                Interview History
              </h3>
              {transcript.map((entry, idx) => (
                <div
                  key={idx}
                  className="rounded-lg border border-slate-200 dark:border-slate-700 bg-white/40 dark:bg-slate-800/40 p-6 space-y-3"
                >
                  {/* Question */}
                  <div>
                    <p className="text-sm font-semibold text-slate-500 dark:text-slate-400">
                      Question {idx + 1}
                    </p>
                    <p className="text-slate-900 dark:text-slate-100 font-medium mt-1">
                      {entry.question}
                    </p>
                  </div>

                  {/* User's Answer */}
                  <div className="bg-blue-50 dark:bg-blue-900/20 rounded p-3">
                    <p className="text-sm font-semibold text-blue-900 dark:text-blue-300 mb-2">
                      Your Answer:
                    </p>
                    <p className="text-sm text-blue-800 dark:text-blue-200">
                      {entry.answer || '(No response provided)'}
                    </p>
                  </div>

                  {/* AI Critique */}
                  {entry.critique && (
                    <div className="bg-purple-50 dark:bg-purple-900/20 rounded p-4 space-y-3">
                      <div className="flex items-center justify-between">
                        <p className="font-semibold text-purple-900 dark:text-purple-300">
                          AI Critique
                        </p>
                        <span className="text-lg font-bold text-purple-700 dark:text-purple-300">
                          {entry.critique.overall_score}/100
                        </span>
                      </div>

                      {/* Criteria Scores */}
                      <div className="grid grid-cols-2 gap-2 text-xs">
                        {Object.entries(entry.critique.criteria_scores).map(
                          ([key, value]) => (
                            <div key={key} className="flex justify-between">
                              <span className="capitalize text-purple-800 dark:text-purple-200">
                                {key}:
                              </span>
                              <span className="font-semibold text-purple-700 dark:text-purple-300">
                                {value}/100
                              </span>
                            </div>
                          )
                        )}
                      </div>

                      {/* Strengths */}
                      {entry.critique.strengths &&
                        entry.critique.strengths.length > 0 && (
                          <div>
                            <p className="text-sm font-semibold text-green-700 dark:text-green-300 mb-1">
                              ✓ Strengths:
                            </p>
                            <ul className="text-sm text-purple-800 dark:text-purple-200 space-y-1">
                              {entry.critique.strengths.map((s, i) => (
                                <li key={i}>• {s}</li>
                              ))}
                            </ul>
                          </div>
                        )}

                      {/* Weaknesses */}
                      {entry.critique.weaknesses &&
                        entry.critique.weaknesses.length > 0 && (
                          <div>
                            <p className="text-sm font-semibold text-red-700 dark:text-red-300 mb-1">
                              ✗ Weaknesses:
                            </p>
                            <ul className="text-sm text-purple-800 dark:text-purple-200 space-y-1">
                              {entry.critique.weaknesses.map((w, i) => (
                                <li key={i}>• {w}</li>
                              ))}
                            </ul>
                          </div>
                        )}

                      {/* Actionable Tips */}
                      {entry.critique.actionable_tips &&
                        entry.critique.actionable_tips.length > 0 && (
                          <div>
                            <p className="text-sm font-semibold text-blue-700 dark:text-blue-300 mb-1">
                              💡 Tips:
                            </p>
                            <ul className="text-sm text-purple-800 dark:text-purple-200 space-y-1">
                              {entry.critique.actionable_tips.map((tip, i) => (
                                <li key={i}>• {tip}</li>
                              ))}
                            </ul>
                          </div>
                        )}

                      {/* Suggested Answer */}
                      {entry.critique.suggested_answer && (
                        <div className="mt-3 pt-3 border-t border-purple-200 dark:border-purple-800">
                          <p className="text-sm font-semibold text-purple-900 dark:text-purple-300 mb-2">
                            📋 Suggested Outline:
                          </p>
                          <p className="text-sm text-purple-800 dark:text-purple-200 italic">
                            {entry.critique.suggested_answer}
                          </p>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Feedback */}
                  {entry.feedback && !entry.critique && (
                    <div className="bg-slate-100 dark:bg-slate-700/50 rounded p-3">
                      <p className="text-xs font-semibold text-slate-600 dark:text-slate-400 mb-1">
                        Score: {(entry.feedback.score * 100).toFixed(0)}%
                      </p>
                      <ul className="text-xs space-y-1 text-slate-700 dark:text-slate-300">
                        {entry.feedback.feedback &&
                          entry.feedback.feedback.map((f, i) => (
                            <li key={i}>• {f}</li>
                          ))}
                      </ul>
                    </div>
                  )}

                  {entry.timeSpent && (
                    <p className="text-xs text-slate-500 dark:text-slate-400">
                      Time spent: {Math.floor(entry.timeSpent / 60)}:
                      {(entry.timeSpent % 60).toString().padStart(2, '0')}
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Progress Sidebar */}
        {session && (
          <div className="lg:col-span-1">
            <div className="rounded-lg border border-slate-200 dark:border-slate-700 bg-white/40 dark:bg-slate-800/40 p-6 sticky top-20">
              <h3 className="font-bold text-slate-900 dark:text-slate-100 mb-4">
                Progress
              </h3>
              <div className="space-y-3">
                {session.questions.map((q, idx) => (
                  <div key={idx} className="flex items-center gap-3">
                    <div
                      className={`w-8 h-8 rounded-full flex items-center justify-center font-semibold text-sm ${
                        idx < currentIndex
                          ? 'bg-green-500 text-white'
                          : idx === currentIndex
                            ? 'bg-blue-500 text-white'
                            : 'bg-slate-300 dark:bg-slate-600 text-slate-700 dark:text-slate-300'
                      }`}
                    >
                      {idx + 1}
                    </div>
                    <p
                      className={`text-sm ${
                        idx <= currentIndex
                          ? 'text-slate-900 dark:text-slate-100 font-medium'
                          : 'text-slate-500 dark:text-slate-400'
                      }`}
                    >
                      {q.topic}
                    </p>
                  </div>
                ))}
              </div>

              {transcript.length > 0 && (
                <div className="mt-6 pt-6 border-t border-slate-300 dark:border-slate-600">
                  <p className="text-xs font-semibold text-slate-500 dark:text-slate-400 mb-2">
                    Average Score
                  </p>
                  <p className="text-3xl font-bold text-slate-900 dark:text-slate-100">
                    {transcript.length > 0
                      ? Math.round(
                          (transcript.reduce(
                            (sum, t) =>
                              sum +
                              (t.critique?.overall_score ||
                                t.feedback?.score * 100 ||
                                0),
                            0
                          ) /
                            transcript.length) *
                            100
                        ) / 100
                      : 'N/A'}
                  </p>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default InterviewPage;
