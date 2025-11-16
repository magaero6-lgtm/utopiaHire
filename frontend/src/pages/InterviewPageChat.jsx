import { useEffect, useState, useRef } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import apiClient from '../utils/apiClient';

/**
 * Chat-based Interview Component
 *
 * Features:
 * - Chat-like conversation flow (like ChatGPT)
 * - Answer evaluation in background while user continues
 * - Next question loads while previous is being evaluated
 * - Shows progress indicators
 * - Final results after all questions answered
 */
function InterviewPageChat() {
  // Session state
  const [session, setSession] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [interviewComplete, setInterviewComplete] = useState(false);
  const [results, setResults] = useState(null);

  // Current question state
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answer, setAnswer] = useState('');

  // Timer state
  const [timeRemaining, setTimeRemaining] = useState(90);
  const [isTimeUp, setIsTimeUp] = useState(false);
  const timerRef = useRef(null);

  // Progress state
  const [progress, setProgress] = useState(null);
  const pollIntervalRef = useRef(null);

  // Refs
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  // Auto-scroll to bottom
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Start interview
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

  // Poll for progress updates
  useEffect(() => {
    if (!session || interviewComplete) return;

    pollIntervalRef.current = setInterval(async () => {
      try {
        const response = await apiClient.get(
          `/interview/progress/${session.session_id}`
        );
        setProgress(response.data);

        // Add completed evaluations as messages
        const newEvaluations = response.data.completed_evaluations || {};
        for (const [questionId, result] of Object.entries(newEvaluations)) {
          // Check if we already have this evaluation message
          const hasMessage = messages.some(
            (m) => m.type === 'evaluation' && m.question_id === questionId
          );

          if (!hasMessage && result.critique) {
            setMessages((prev) => [
              ...prev,
              {
                type: 'evaluation',
                question_id: questionId,
                critique: result.critique,
                timestamp: result.completed_at,
              },
            ]);
          }
        }
      } catch (err) {
        // Silently fail - this is just polling
      }
    }, 1000); // Poll every 1 second

    return () => {
      if (pollIntervalRef.current) clearInterval(pollIntervalRef.current);
    };
  }, [session, interviewComplete, messages]);

  const startInterview = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await apiClient.post('/interview/start', {
        role: 'Software Engineer',
        region: 'Africa',
      });
      setSession(response.data);
      setCurrentQuestion(response.data.questions[0]);
      setCurrentIndex(0);

      // Add first question to messages
      setMessages([
        {
          type: 'question',
          question_id: response.data.questions[0].id,
          question: response.data.questions[0].question,
          timestamp: new Date().toISOString(),
        },
      ]);
    } catch (err) {
      setError(err.response?.data?.detail || 'Unable to start interview.');
    } finally {
      setLoading(false);
    }
  };

  const submitAnswer = async (e) => {
    e.preventDefault();
    if (!session || !currentQuestion || !answer.trim()) {
      setError('Please provide an answer.');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // Add user answer to messages
      const userAnswer = answer;
      setMessages((prev) => [
        ...prev,
        {
          type: 'answer',
          question_id: currentQuestion.id,
          answer: userAnswer,
          timestamp: new Date().toISOString(),
        },
      ]);

      // Submit answer (async - evaluation happens in background)
      const response = await apiClient.post('/interview/answer/async', {
        session_id: session.session_id,
        question_id: currentQuestion.id,
        answer: userAnswer,
      });

      // Clear input
      setAnswer('');

      if (response.data.is_last_question) {
        // All questions answered
        setInterviewComplete(true);

        // Add status message
        setMessages((prev) => [
          ...prev,
          {
            type: 'status',
            message: 'Interview complete! Processing all evaluations...',
            timestamp: new Date().toISOString(),
          },
        ]);

        // Fetch results (with retry for pending evaluations)
        setTimeout(() => fetchResults(), 2000);
      } else {
        // Load next question
        setCurrentQuestion(response.data.next_question);
        setCurrentIndex((prev) => prev + 1);

        // Add next question to messages
        setMessages((prev) => [
          ...prev,
          {
            type: 'loading',
            message: response.data.message,
            timestamp: new Date().toISOString(),
          },
          {
            type: 'question',
            question_id: response.data.next_question.id,
            question: response.data.next_question.question,
            timestamp: new Date().toISOString(),
          },
        ]);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Error submitting answer.');
    } finally {
      setLoading(false);
    }
  };

  const fetchResults = async () => {
    try {
      const response = await apiClient.get(
        `/interview/results/${session.session_id}`
      );
      setResults(response.data);

      // Add results message
      setMessages((prev) => [
        ...prev,
        {
          type: 'results',
          results: response.data,
          timestamp: new Date().toISOString(),
        },
      ]);
    } catch (err) {
      setError('Error fetching results.');
    }
  };

  const getTimerColor = () => {
    if (timeRemaining > 15) return 'text-green-600';
    if (timeRemaining > 5) return 'text-yellow-600';
    return 'text-red-600';
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  if (loading && !session) {
    return <LoadingSpinner message="Starting interview..." />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-blue-50 to-blue-100 p-4">
      <div className="max-w-3xl mx-auto h-screen flex flex-col">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-md p-4 mb-4">
          <h1 className="text-2xl font-bold text-blue-900">Interview Chat</h1>
          {progress && (
            <div className="mt-2 flex items-center gap-4 text-sm text-gray-600">
              <span>
                Questions: {progress.answers_submitted}/
                {progress.total_questions}
              </span>
              <div className="flex-1 bg-gray-200 rounded-full h-2">
                <div
                  className="bg-blue-600 h-2 rounded-full transition-all"
                  style={{
                    width: `${progress.progress_percent}%`,
                  }}
                ></div>
              </div>
              <span className="font-semibold">
                {progress.progress_percent}%
              </span>
            </div>
          )}
        </div>

        {/* Messages Container */}
        <div className="flex-1 overflow-y-auto bg-white rounded-lg shadow-md p-4 mb-4 space-y-4">
          {messages.map((msg, idx) => (
            <div key={idx}>
              {msg.type === 'question' && (
                <div className="flex justify-start">
                  <div className="bg-blue-100 text-blue-900 p-4 rounded-lg max-w-2xl">
                    <div className="text-sm font-semibold text-blue-600 mb-1">
                      Interviewer
                    </div>
                    <p className="text-lg">{msg.question}</p>
                    <div className="mt-2 text-xs text-blue-700 flex items-center gap-2">
                      <span className={`font-bold ${getTimerColor()}`}>
                        ⏱️ {formatTime(timeRemaining)}
                      </span>
                    </div>
                  </div>
                </div>
              )}

              {msg.type === 'answer' && (
                <div className="flex justify-end">
                  <div className="bg-green-100 text-green-900 p-4 rounded-lg max-w-2xl">
                    <div className="text-sm font-semibold text-green-600 mb-1">
                      You
                    </div>
                    <p>{msg.answer}</p>
                  </div>
                </div>
              )}

              {msg.type === 'loading' && (
                <div className="flex justify-start">
                  <div className="bg-gray-100 text-gray-600 p-4 rounded-lg text-sm italic">
                    ⏳ {msg.message}
                  </div>
                </div>
              )}

              {msg.type === 'status' && (
                <div className="flex justify-center">
                  <div className="bg-yellow-100 text-yellow-800 p-3 rounded-lg text-sm text-center">
                    {msg.message}
                  </div>
                </div>
              )}

              {msg.type === 'evaluation' && msg.critique && (
                <div className="flex justify-start">
                  <div className="bg-purple-50 border-l-4 border-purple-500 p-4 rounded-lg max-w-2xl">
                    <div className="text-sm font-semibold text-purple-700 mb-2">
                      ✅ Evaluation Complete
                    </div>
                    <div className="space-y-2">
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-2xl text-purple-600">
                          {msg.critique.overall_score}/100
                        </span>
                        <div className="flex-1">
                          <div className="text-xs text-gray-600 space-y-1">
                            <div>
                              Clarity: {msg.critique.criteria_scores.clarity}
                              /100
                            </div>
                            <div>
                              Relevance:{' '}
                              {msg.critique.criteria_scores.relevance}/100
                            </div>
                            <div>
                              Structure:{' '}
                              {msg.critique.criteria_scores.structure}/100
                            </div>
                          </div>
                        </div>
                      </div>
                      {msg.critique.strengths?.length > 0 && (
                        <div className="mt-2">
                          <p className="text-xs font-semibold text-green-700">
                            Strengths:
                          </p>
                          <ul className="text-xs text-green-700 ml-3 mt-1">
                            {msg.critique.strengths.slice(0, 2).map((s, i) => (
                              <li key={i}>• {s}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                      {msg.critique.weaknesses?.length > 0 && (
                        <div>
                          <p className="text-xs font-semibold text-orange-700">
                            Areas to Improve:
                          </p>
                          <ul className="text-xs text-orange-700 ml-3 mt-1">
                            {msg.critique.weaknesses.slice(0, 2).map((w, i) => (
                              <li key={i}>• {w}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              )}

              {msg.type === 'results' && msg.results && (
                <div className="flex justify-center">
                  <div className="bg-green-50 border-2 border-green-500 p-6 rounded-lg max-w-2xl w-full">
                    <h2 className="text-2xl font-bold text-green-900 mb-4">
                      🎉 Interview Complete!
                    </h2>

                    <div className="bg-white p-4 rounded-lg mb-4">
                      <div className="text-center">
                        <div className="text-4xl font-bold text-green-600">
                          {Math.round(msg.results.overall_score)}/100
                        </div>
                        <p className="text-sm text-gray-600 mt-2">
                          Overall Score
                        </p>
                      </div>

                      <div className="grid grid-cols-2 gap-2 mt-4">
                        {Object.entries(
                          msg.results.average_score_by_criteria
                        ).map(([criterion, score]) => (
                          <div
                            key={criterion}
                            className="bg-gray-50 p-2 rounded"
                          >
                            <div className="text-xs font-semibold text-gray-700 capitalize">
                              {criterion}
                            </div>
                            <div className="text-lg font-bold text-blue-600">
                              {Math.round(score)}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>

                    {msg.results.strengths?.length > 0 && (
                      <div className="mb-4">
                        <h3 className="font-semibold text-green-900 mb-2">
                          ✅ Key Strengths:
                        </h3>
                        <ul className="text-sm text-green-800 space-y-1">
                          {msg.results.strengths.map((s, i) => (
                            <li key={i}>• {s}</li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {msg.results.recommendations?.length > 0 && (
                      <div>
                        <h3 className="font-semibold text-blue-900 mb-2">
                          💡 Recommendations:
                        </h3>
                        <ul className="text-sm text-blue-800 space-y-1">
                          {msg.results.recommendations.map((r, i) => (
                            <li key={i}>• {r}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          ))}
          <div ref={messagesEndRef} />
        </div>

        {/* Error Message */}
        {error && (
          <Notification
            type="error"
            message={error}
            onClose={() => setError(null)}
          />
        )}

        {/* Input Area */}
        {!interviewComplete && currentQuestion && (
          <form
            onSubmit={submitAnswer}
            className="bg-white rounded-lg shadow-md p-4"
          >
            <textarea
              ref={textareaRef}
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
              placeholder="Type your answer here... (or press Ctrl+Enter to submit)"
              disabled={isTimeUp || loading}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && e.ctrlKey) {
                  submitAnswer(e);
                }
              }}
              className="w-full p-3 border-2 border-gray-300 rounded-lg focus:border-blue-500 focus:outline-none resize-none"
              rows="3"
            />
            <div className="mt-3 flex items-center justify-between">
              <span className={`font-bold text-lg ${getTimerColor()}`}>
                Time: {formatTime(timeRemaining)}
              </span>
              <button
                type="submit"
                disabled={isTimeUp || loading || !answer.trim()}
                className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-bold py-2 px-6 rounded-lg transition"
              >
                {loading ? 'Submitting...' : 'Submit Answer'}
              </button>
            </div>
            {isTimeUp && (
              <div className="mt-2 text-red-600 font-semibold text-center">
                ⏰ Time's up! Please submit your answer.
              </div>
            )}
          </form>
        )}

        {/* Results Summary */}
        {interviewComplete && results && (
          <div className="bg-white rounded-lg shadow-md p-4 text-center">
            <button
              onClick={() => window.location.reload()}
              className="bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-6 rounded-lg"
            >
              Start New Interview
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default InterviewPageChat;
