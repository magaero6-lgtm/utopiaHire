import { useEffect, useState, useRef, useCallback } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import apiClient from '../utils/apiClient';
import { useAuth } from '../context/AuthContext';

const GENERIC_STRENGTHS = new Set([
  'provided a response',
  'no substantive response provided',
  'attempted to respond',
]);

const GENERIC_WEAKNESSES = new Set([
  'consider more specific details',
  'provide at least a few sentences with relevant details',
  'carefully read and answer the question',
]);

const GENERIC_TIPS = new Set([
  'use the star method: situation, task, action, result',
  'include specific metrics and quantifiable outcomes',
  'outline your answer before speaking',
]);

function InterviewChatPage() {
  const { user } = useAuth();
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [answer, setAnswer] = useState('');
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [interviewComplete, setInterviewComplete] = useState(false);
  const [questionSequence, setQuestionSequence] = useState([]);
  const [queuedEvaluations, setQueuedEvaluations] = useState([]);
  const [answeredQuestions, setAnsweredQuestions] = useState([]);
  const [showFinalResults, setShowFinalResults] = useState(false);
  const [finalResultsPosted, setFinalResultsPosted] = useState(false);
  const [questionDetails, setQuestionDetails] = useState({});
  const [userAnswers, setUserAnswers] = useState({});

  // Voice features state
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [voiceSettings, setVoiceSettings] = useState({
    rate: 0.95,
    pitch: 1.0,
    volume: 1.0,
    voice: null,
  });
  const [availableVoices, setAvailableVoices] = useState([]);
  const [interimTranscript, setInterimTranscript] = useState('');
  const recognitionRef = useRef(null);
  const audioContextRef = useRef(null);

  // Timer state
  const [timeRemaining, setTimeRemaining] = useState(90);
  const [isTimeUp, setIsTimeUp] = useState(false);
  const [timerPaused, setTimerPaused] = useState(false);
  const timerRef = useRef(null);
  const messagesEndRef = useRef(null);
  const progressIntervalRef = useRef(null);

  // Auto-scroll to bottom
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Remove body scroll locking (we want a single page-level scrollbar)
  // If future requirement switches back to inner-only scroll, restore a single locking effect.

  // Keyboard shortcuts for better UX
  useEffect(() => {
    const handleKeyPress = (e) => {
      // Ctrl/Cmd + Enter to submit answer
      if (
        (e.ctrlKey || e.metaKey) &&
        e.key === 'Enter' &&
        answer.trim() &&
        !submitting &&
        currentQuestion
      ) {
        e.preventDefault();
        const form = document.querySelector('form');
        if (form)
          form.dispatchEvent(
            new Event('submit', { cancelable: true, bubbles: true })
          );
      }
      // Escape to clear answer
      if (e.key === 'Escape' && answer && !submitting) {
        e.preventDefault();
        if (window.confirm('Clear your current answer?')) {
          setAnswer('');
        }
      }
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, [answer, submitting, currentQuestion]);
  // Speech recognition & voices setup
  useEffect(() => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SR) {
      try {
        const recognition = new SR();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = 'en-US';

        recognition.onresult = (event) => {
          let interim = '';
          let finalTranscript = '';
          for (let i = event.resultIndex; i < event.results.length; i++) {
            const result = event.results[i];
            if (result.isFinal) {
              finalTranscript += result[0].transcript;
            } else {
              interim += result[0].transcript;
            }
          }
          setInterimTranscript(interim);
          if (finalTranscript) {
            setAnswer((prev) =>
              prev
                ? prev + ' ' + finalTranscript.trim()
                : finalTranscript.trim()
            );
          }
        };

        recognition.onerror = (event) => {
          if (event.error === 'no-speech') {
            setError('No speech detected. Please try again.');
          } else if (event.error === 'audio-capture') {
            setError('Microphone not accessible. Please check permissions.');
          } else if (event.error === 'not-allowed') {
            setError(
              'Microphone permission denied. Please enable it in browser settings.'
            );
          }
          setIsListening(false);
          setInterimTranscript('');
        };

        recognition.onend = () => {
          setIsListening(false);
          setInterimTranscript('');
        };
        recognition.onstart = () => {
          setInterimTranscript('Listening...');
        };
        recognitionRef.current = recognition;
      } catch (err) {
        console.error('Speech recognition init failed:', err);
      }
    }

    // Load voices for text-to-speech
    if ('speechSynthesis' in window) {
      const loadVoices = () => {
        const voices = window.speechSynthesis.getVoices();
        setAvailableVoices(voices);
        // Prefer female voices only (exclude male voices)
        const preferred =
          voices.find(
            (v) =>
              v.lang.startsWith('en') &&
              (v.name.includes('Google UK English Female') ||
               v.name.includes('Microsoft Zira') ||
               v.name.includes('Google US English')) &&
              !v.name.includes('David') &&
              !v.name.includes('Male')
          ) || voices.find((v) => 
            v.lang.startsWith('en') &&
            !v.name.includes('David') &&
            !v.name.includes('Male')
          );
        if (preferred) {
          setVoiceSettings((prev) => ({ ...prev, voice: preferred }));
        }
      };
      loadVoices();
      if (window.speechSynthesis.onvoiceschanged !== undefined) {
        window.speechSynthesis.onvoiceschanged = loadVoices;
      }
    }

    return () => {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch {}
      }
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  // Auto-start interview on mount (no persistence across page reloads)
  useEffect(() => {
    startInterview();
  }, []);

  // Save session state on changes (using sessionStorage for auto-clear on tab close)
  useEffect(() => {
    if (sessionId) {
      const state = {
        sessionId,
        messages,
        currentQuestion,
        questionSequence,
        answeredQuestions,
        questionDetails,
        userAnswers,
        interviewComplete,
        timestamp: Date.now(),
      };
      sessionStorage.setItem('interviewSession', JSON.stringify(state));
    }
  }, [
    sessionId,
    messages,
    currentQuestion,
    questionSequence,
    answeredQuestions,
    questionDetails,
    userAnswers,
    interviewComplete,
  ]);

  // Auto-save answer draft to prevent data loss
  useEffect(() => {
    if (answer && currentQuestion) {
      const draftKey = `draft_${sessionId}_${currentQuestion.id}`;
      sessionStorage.setItem(draftKey, answer);
    }
  }, [answer, sessionId, currentQuestion]);

  // Load draft on question change
  useEffect(() => {
    if (currentQuestion && sessionId) {
      const draftKey = `draft_${sessionId}_${currentQuestion.id}`;
      const savedDraft = sessionStorage.getItem(draftKey);
      if (savedDraft && !answer) {
        setAnswer(savedDraft);
      }
    }
  }, [currentQuestion, sessionId]);

  // Timer effect with pause support
  useEffect(() => {
    if (!currentQuestion || isTimeUp || timerPaused) return;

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
  }, [currentQuestion, isTimeUp, timerPaused]);

  // Toggle timer pause
  const toggleTimerPause = () => {
    setTimerPaused((prev) => !prev);
  };

  // Polling effect - check for evaluation results
  useEffect(() => {
    if (!sessionId || showFinalResults) return;

    progressIntervalRef.current = setInterval(async () => {
      try {
        const response = await apiClient.get(
          `/interview/progress/${sessionId}`
        );
        const { completed_evaluations } = response.data;

        if (completed_evaluations && completed_evaluations.length > 0) {
          setQueuedEvaluations((prev) => {
            const byId = new Map(prev.map((item) => [item.questionId, item]));

            completed_evaluations.forEach((eval_) => {
              if (!eval_.critique_result) return;
              if (!byId.has(eval_.question_id)) {
                byId.set(eval_.question_id, {
                  type: 'evaluation',
                  questionId: eval_.question_id,
                  critique: eval_.critique_result,
                });
              }
            });

            if (questionSequence.length > 0) {
              return questionSequence.map((id) => byId.get(id)).filter(Boolean);
            }

            return Array.from(byId.values());
          });
        }
      } catch (err) {
        // Silently fail on progress polling (network errors expected)
      }
    }, 2000); // Poll every 2 seconds to reduce server noise

    return () => {
      if (progressIntervalRef.current)
        clearInterval(progressIntervalRef.current);
    };
  }, [sessionId, showFinalResults, questionSequence]);

  useEffect(() => {
    if (!interviewComplete || showFinalResults) return;
    if (answeredQuestions.length === 0) return;
    
    // Wait for evaluations, but don't wait forever
    // Show results after 15 seconds even if not all evaluations arrived
    const timer = setTimeout(() => {
      if (queuedEvaluations.length > 0) {
        setShowFinalResults(true);
      }
    }, 15000);
    
    // If all evaluations arrived, show results immediately
    if (queuedEvaluations.length >= answeredQuestions.length) {
      clearTimeout(timer);
      setShowFinalResults(true);
    }

    return () => clearTimeout(timer);
  }, [
    interviewComplete,
    showFinalResults,
    answeredQuestions,
    queuedEvaluations,
  ]);

  useEffect(() => {
    if (!showFinalResults || finalResultsPosted) return;
    if (queuedEvaluations.length === 0) return;

    let addedAny = false;
    setMessages((prev) => {
      const existingIds = new Set(
        prev
          .filter((item) => item.type === 'evaluation')
          .map((item) => item.questionId)
      );

      const additions = queuedEvaluations.filter(
        (item) => !existingIds.has(item.questionId)
      );

      if (additions.length === 0) {
        return prev;
      }

      addedAny = true;
      return [
        ...prev,
        {
          type: 'status',
          text: '✅ Evaluations ready! Revealing your final feedback.',
        },
        ...additions,
      ];
    });

    if (addedAny) {
      setFinalResultsPosted(true);
    }
  }, [showFinalResults, finalResultsPosted, queuedEvaluations]);

  // Voice control functions with enhanced quality
  const toggleListening = useCallback(() => {
    if (!recognitionRef.current) {
      setError(
        'Speech recognition not supported in this browser. Please use Chrome, Edge, or Safari.'
      );
      return;
    }

    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
      setInterimTranscript('');
    } else {
      try {
        recognitionRef.current.start();
        setIsListening(true);
        setError(null);
      } catch (err) {
        console.error('Failed to start recognition:', err);
        setError(
          'Failed to start microphone. Please check browser permissions.'
        );
      }
    }
  }, [isListening]);

  const speakText = useCallback(
    (text) => {
      if (!('speechSynthesis' in window)) {
        setError('Text-to-speech not supported in this browser');
        return;
      }

      // Cancel any ongoing speech
      window.speechSynthesis.cancel();

      // For better quality, prefer Google/Microsoft female voices only
      const utterance = new SpeechSynthesisUtterance(text);

      // Try to use the best available voice (female voices only)
      if (voiceSettings.voice) {
        utterance.voice = voiceSettings.voice;
      } else if (availableVoices.length > 0) {
        // Prefer female voices only (Google UK English Female or Microsoft Zira)
        // Explicitly exclude male voices like Microsoft David
        const preferredVoice =
          availableVoices.find(
            (v) =>
              (v.name.includes('Google UK English Female') ||
               v.name.includes('Google US English') ||
               v.name.includes('Microsoft Zira')) &&
              !v.name.includes('David') &&
              !v.name.includes('Male')
          ) ||
          availableVoices.find((v) => 
            (v.lang === 'en-US' || v.lang === 'en-GB') &&
            !v.name.includes('David') &&
            !v.name.includes('Male')
          );

        if (preferredVoice) {
          utterance.voice = preferredVoice;
        }
      }

      // Optimized settings for clarity and natural sound
      utterance.rate = 0.9; // Slightly slower for better comprehension
      utterance.pitch = 1.0; // Natural pitch
      utterance.volume = 1.0; // Full volume
      utterance.lang = 'en-US'; // Explicit language

      utterance.onstart = () => setIsSpeaking(true);
      utterance.onend = () => setIsSpeaking(false);
      utterance.onerror = (event) => {
        console.error('Speech synthesis error:', event);
        setIsSpeaking(false);
      };

      // Use resume to ensure speech starts (workaround for some browsers)
      window.speechSynthesis.speak(utterance);

      // Chrome workaround for long pauses
      const resumeInterval = setInterval(() => {
        if (!window.speechSynthesis.speaking) {
          clearInterval(resumeInterval);
        } else {
          window.speechSynthesis.resume();
        }
      }, 7000);

      utterance.onend = () => {
        clearInterval(resumeInterval);
        setIsSpeaking(false);
      };
    },
    [voiceSettings, availableVoices]
  );

  const stopSpeaking = useCallback(() => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
    }
  }, []);

  const submitVoiceAnswer = useCallback(async () => {
    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    }

    // Wait a bit for final transcript
    await new Promise((resolve) => setTimeout(resolve, 500));

    if (answer.trim()) {
      const form = document.querySelector('form');
      if (form) {
        form.dispatchEvent(
          new Event('submit', { cancelable: true, bubbles: true })
        );
      }
    } else {
      setError('No answer recorded. Please speak into the microphone.');
    }
  }, [isListening, answer]);

  const startInterview = async () => {
    setLoading(true);
    setError(null);
    setMessages([]);
    setInterviewComplete(false);
    setQuestionSequence([]);
    setQueuedEvaluations([]);
    setAnsweredQuestions([]);
    setShowFinalResults(false);
    setFinalResultsPosted(false);
    setQuestionDetails({});
    setUserAnswers({});
    sessionStorage.removeItem('interviewSession');

    // Add timeout protection
    const timeoutId = setTimeout(() => {
      setLoading(false);
      setError(
        'Request timed out. Please check your connection and try again.'
      );
    }, 15000); // 15 second timeout

    try {
      const response = await apiClient.post('/interview/start', {
        role: 'Software Engineer',
        region: 'Africa',
      });

      clearTimeout(timeoutId);

      const { session_id, questions } = response.data;
      if (!Array.isArray(questions) || questions.length === 0) {
        throw new Error('No interview questions returned.');
      }
      setSessionId(session_id);
      setCurrentQuestion(questions[0]);
      setQuestionSequence(questions.map((q) => q.id));
      setQuestionDetails(
        questions.reduce((acc, q) => {
          acc[q.id] = {
            text: q.question,
            topic: q.topic,
          };
          return acc;
        }, {})
      );
      setTimeRemaining(questions[0].suggested_time_seconds || 90);
      setIsTimeUp(false);
      setAnswer('');

      // Add first question to messages
      const firstQuestionMsg = {
        type: 'question',
        id: questions[0].id,
        text: questions[0].question,
        topic: questions[0].topic,
      };
      setMessages([firstQuestionMsg]);

      // Speak the first question
      setTimeout(() => speakText(questions[0].question), 500);
    } catch (err) {
      clearTimeout(timeoutId);
      setError(
        err.response?.data?.detail ||
          err.message ||
          'Unable to start interview.'
      );
    } finally {
      setLoading(false);
    }
  };

  const submitAnswer = async (event) => {
    event.preventDefault();
    if (!sessionId || !currentQuestion) return;

    setSubmitting(true);
    setError(null);
    
    // Stop the timer immediately when user submits
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
    setTimerPaused(true); // Prevent timer from restarting

    try {
      // Add user's answer to messages immediately (optimistic)
      const userAnswerMsg = {
        type: 'answer',
        questionId: currentQuestion.id,
        text: answer || '(No response provided)',
      };
      setMessages((prev) => [...prev, userAnswerMsg]);
      
      // Store the answer for this question
      setUserAnswers((prev) => ({
        ...prev,
        [currentQuestion.id]: answer || '(No response provided)',
      }));

      // Submit answer (async - don't wait for evaluation)
      const response = await apiClient.post('/interview/answer/async', {
        session_id: sessionId,
        question_id: currentQuestion.id,
        answer: answer,
      });

      const { next_question, is_last_question, message } = response.data;

      // Add status and next question together to keep ordering ahead of evaluations
      setMessages((prev) => {
        const updated = [
          ...prev,
          {
            type: 'status',
            text: message,
          },
        ];

        if (!is_last_question && next_question) {
          updated.push({
            type: 'question',
            id: next_question.id,
            text: next_question.question,
            topic: next_question.topic,
          });
        }

        return updated;
      });

      if (!is_last_question && next_question) {
        setQuestionDetails((prev) => ({
          ...prev,
          [next_question.id]: {
            text: next_question.question,
            topic: next_question.topic,
          },
        }));
      }

      setQuestionSequence((prev) => {
        const updated = [...prev];
        let changed = false;

        if (!updated.includes(currentQuestion.id)) {
          updated.push(currentQuestion.id);
          changed = true;
        }

        if (
          !is_last_question &&
          next_question &&
          !updated.includes(next_question.id)
        ) {
          updated.push(next_question.id);
          changed = true;
        }

        return changed ? updated : prev;
      });

      setAnsweredQuestions((prev) =>
        prev.includes(currentQuestion.id) ? prev : [...prev, currentQuestion.id]
      );

      // Reset for next question
      setAnswer('');
      setTimeRemaining(90);
      setIsTimeUp(false);
      setTimerPaused(false); // Re-enable timer for next question

      if (!is_last_question && next_question) {
        setCurrentQuestion(next_question);
        // Speak the next question
        setTimeout(() => speakText(next_question.question), 500);
      } else {
        // Interview complete - save to database
        setCurrentQuestion(null);
        setMessages((prev) => [
          ...prev,
          {
            type: 'status',
            text: 'All questions completed! Crunching final feedback...',
          },
        ]);
        setInterviewComplete(true);

        // Save interview session to database for results page
        try {
          await apiClient.post('/interview/complete', {
            session_id: sessionId,
          });
        } catch (err) {
          console.error('Failed to save interview completion:', err);
        }
      }
    } catch (err) {
      setError(
        err.response?.data?.detail || err.message || 'Unable to submit answer.'
      );
    } finally {
      setSubmitting(false);
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const showTimer = Boolean(currentQuestion) && !interviewComplete;
  const expectedEvaluationCount =
    answeredQuestions.length > 0
      ? answeredQuestions.length
      : questionSequence.length;

  const normalizeScore = (value) => {
    if (value === null || value === undefined) {
      return null;
    }

    const numeric = Number(value);
    if (Number.isNaN(numeric)) {
      return null;
    }

    let score = numeric;
    if (score <= 1) {
      score *= 100;
    } else if (score > 100) {
      score /= 100;
    }

    score = Math.round(score);
    if (score < 0) score = 0;
    if (score > 100) score = 100;
    return score;
  };

  const truncateText = (text, limit = 140) => {
    if (!text) return '';
    if (text.length <= limit) return text;
    return `${text.slice(0, limit - 3)}...`;
  };

  const deriveEvaluationContent = (critique = {}) => {
    const lines = [];
    const strengths = Array.isArray(critique.strengths)
      ? critique.strengths
      : [];
    const weaknesses = Array.isArray(critique.weaknesses)
      ? critique.weaknesses
      : [];
    const actionable = Array.isArray(critique.actionable_tips)
      ? critique.actionable_tips
      : [];
    const feedback = Array.isArray(critique.feedback)
      ? critique.feedback
      : critique.feedback
        ? [critique.feedback]
        : [];

    const summaryText =
      typeof critique.summary === 'string' && critique.summary.trim()
        ? critique.summary.trim()
        : '';
    if (summaryText) {
      lines.push(summaryText);
    }

    const strengthCandidate = strengths
      .map((item) => (typeof item === 'string' ? item.trim() : ''))
      .find((item) => item && !GENERIC_STRENGTHS.has(item.toLowerCase()));
    if (strengthCandidate && lines.length < 2) {
      lines.push(strengthCandidate);
    }

    const weaknessCandidate = weaknesses
      .map((item) => (typeof item === 'string' ? item.trim() : ''))
      .find((item) => item && !GENERIC_WEAKNESSES.has(item.toLowerCase()));
    if (weaknessCandidate && lines.length < 2) {
      lines.push(weaknessCandidate);
    }

    const fallbackPool = [
      ...strengths,
      ...weaknesses,
      ...feedback,
      ...actionable,
    ]
      .map((item) => (typeof item === 'string' ? item.trim() : ''))
      .filter((item) => item && !lines.includes(item));

    for (const item of fallbackPool) {
      if (lines.length >= 2) break;
      lines.push(item);
    }

    const dedupedLines = [];
    for (const entry of lines) {
      if (entry && !dedupedLines.includes(entry)) {
        dedupedLines.push(entry);
      }
      if (dedupedLines.length >= 2) {
        break;
      }
    }

    while (dedupedLines.length < 2) {
      dedupedLines.push(
        'Continue refining this story with specifics and impact.'
      );
    }

    const suggestionCandidate = actionable
      .map((tip) => (typeof tip === 'string' ? tip.trim() : ''))
      .find((tip) => tip && !GENERIC_TIPS.has(tip.toLowerCase()));

    let suggestion =
      suggestionCandidate ||
      (critique.suggested_answer
        ? 'Review the suggested answer outline and tailor it to your experience.'
        : null);

    if (suggestion && dedupedLines.includes(suggestion)) {
      suggestion = null;
    }

    return {
      evaluationLines: dedupedLines.slice(0, 2),
      suggestion: suggestion || null,
    };
  };

  const getQuestionMeta = (questionId) => {
    const index = questionSequence.indexOf(questionId);
    const detail = questionDetails[questionId] || {};
    return {
      label: index >= 0 ? `Question ${index + 1}` : 'Question',
      topic: detail.topic,
      text: detail.text,
    };
  };

  const answeredCount = answeredQuestions.length;
  const totalQuestions =
    questionSequence.length ||
    (answeredCount > 0 ? answeredCount : currentQuestion ? 1 : 0);
  const pendingEvaluations = Math.max(
    (expectedEvaluationCount || 0) - queuedEvaluations.length,
    0
  );

  // Count only actual Q&A exchanges (not status messages)
  const actualExchangeCount = messages.filter(
    (m) => m.type === 'question' || m.type === 'answer'
  ).length;

  const timerBadgeClasses = (() => {
    if (isTimeUp) {
      return 'bg-gradient-to-r from-rose-500 to-red-500 shadow-lg';
    }
    if (timeRemaining <= 15) {
      return 'bg-gradient-to-r from-amber-500 to-orange-500 shadow-lg';
    }
    return 'bg-gradient-to-r from-emerald-500 to-sky-500 shadow-lg';
  })();

  return (
    <div className="bg-slate-950 text-slate-100">
      <div className="flex flex-col max-w-[1400px] mx-auto px-4">
        {/* Status / Timer Bar */}
        <div className="flex-shrink-0 flex items-center justify-between px-4 py-2 border-b border-slate-800/70 bg-slate-900/80 backdrop-blur-sm">
          <div className="flex items-center gap-3">
            <span className="text-[11px] font-semibold uppercase tracking-wider text-slate-300">
              {interviewComplete ? 'Interview Complete' : 'Live Interview'}
            </span>
            {currentQuestion && !interviewComplete && (
              <span className="text-[11px] text-slate-400">
                Question {questionSequence.indexOf(currentQuestion.id) + 1 || 1}
              </span>
            )}
          </div>
          {showTimer && (
            <div
              className={`flex items-center gap-2 rounded-full px-3 py-1 text-[11px] font-semibold text-white ${timerPaused ? 'bg-slate-600' : timerBadgeClasses}`}
            >
              <span>{timerPaused ? '⏸' : '⏱'}</span>
              <span className="font-mono">{formatTime(timeRemaining)}</span>
              {!isTimeUp && currentQuestion && (
                <button
                  onClick={toggleTimerPause}
                  className="rounded-full bg-white/10 px-2 py-0.5 text-[10px] font-semibold hover:bg-white/20"
                >
                  {timerPaused ? 'Resume' : 'Pause'}
                </button>
              )}
            </div>
          )}
        </div>

        <div className="flex flex-col pb-4">
          {error && (
            <div className="absolute top-2 left-2 right-2 z-20">
              <Notification
                type="error"
                message={error}
                onDismiss={() => setError(null)}
              />
            </div>
          )}

          {loading ? (
            <div className="flex flex-1 items-center justify-center">
              <LoadingSpinner message="Starting interview session..." />
            </div>
          ) : (
            <>
              <div className="pt-4 pb-2 space-y-6">
                {messages.length === 0 ? (
                  <div className="flex h-full flex-col items-center justify-center text-center">
                    <div className="rounded-3xl bg-white/80 px-6 py-4 text-sm font-semibold text-slate-500 shadow-inner dark:bg-slate-800/80 dark:text-slate-300">
                      Your conversation will bloom here after the first
                      exchange.
                    </div>
                  </div>
                ) : (
                  messages.map((msg, idx) => (
                    <div key={idx}>
                      {msg.type === 'question' && (
                        <div className="mb-6 flex justify-start">
                          <div className="w-full max-w-xl rounded-3xl bg-gradient-to-br from-sky-500 via-indigo-500 to-purple-600 p-[1px] shadow-xl">
                            <div className="rounded-[calc(1.5rem-2px)] bg-white/95 px-6 py-5 text-slate-800 backdrop-blur dark:bg-slate-900/90 dark:text-slate-100">
                              <p className="text-xs font-semibold uppercase tracking-wide text-sky-600 dark:text-sky-300">
                                Interviewer
                              </p>
                              <p className="mt-2 text-base font-semibold leading-relaxed">
                                {msg.text}
                              </p>
                              {msg.topic && (
                                <p className="mt-3 text-xs font-medium text-sky-700 dark:text-sky-300">
                                  Topic:{' '}
                                  <span className="font-semibold text-slate-900 dark:text-white">
                                    {msg.topic}
                                  </span>
                                </p>
                              )}
                            </div>
                          </div>
                        </div>
                      )}
                      {msg.type === 'answer' && (
                        <div className="mb-6 flex justify-end">
                          <div className="w-full max-w-xl rounded-3xl bg-gradient-to-br from-emerald-400 via-emerald-500 to-teal-500 p-[1px] shadow-xl">
                            <div className="rounded-[calc(1.5rem-2px)] bg-white/95 px-6 py-5 text-slate-800 backdrop-blur dark:bg-slate-900/90 dark:text-emerald-50">
                              <p className="text-xs font-semibold uppercase tracking-wide text-emerald-600 dark:text-emerald-200">
                                Your Response
                              </p>
                              <p className="mt-2 text-sm leading-relaxed">
                                {msg.text}
                              </p>
                            </div>
                          </div>
                        </div>
                      )}
                      {msg.type === 'evaluation' &&
                        msg.critique &&
                        (() => {
                          const { evaluationLines, suggestion } =
                            deriveEvaluationContent(msg.critique);
                          const { label, topic, text } = getQuestionMeta(
                            msg.questionId
                          );
                          const userAnswer = userAnswers[msg.questionId] || '(No answer recorded)';
                          const overallScore = normalizeScore(
                            msg.critique.overall_score ?? msg.critique.score
                          );
                          const criteriaEntries = Object.entries(
                            msg.critique.criteria_scores || {}
                          );
                          return (
                            <div className="mb-6 rounded-3xl bg-gradient-to-br from-purple-600 via-indigo-600 to-sky-600 p-[1px] shadow-2xl">
                              <div className="rounded-[calc(1.75rem-2px)] bg-white/95 px-6 py-6 backdrop-blur dark:bg-slate-900/90">
                                <div className="flex flex-col gap-6 border-b border-slate-200/60 pb-6 dark:border-slate-700/60 lg:flex-row lg:items-center lg:justify-between">
                                  <div className="flex-1">
                                    <p className="text-xs font-semibold uppercase tracking-wide text-purple-500 dark:text-purple-200">
                                      {label}
                                      {topic ? ` · ${topic}` : ''}
                                    </p>
                                    {text && (
                                      <p className="mt-2 text-sm font-medium text-slate-700 dark:text-slate-300">
                                        Q: "{text}"
                                      </p>
                                    )}
                                    {userAnswer && (
                                      <div className="mt-3 rounded-lg bg-emerald-50 dark:bg-emerald-900/20 px-3 py-2 border border-emerald-200 dark:border-emerald-800">
                                        <p className="text-xs font-semibold uppercase tracking-wide text-emerald-700 dark:text-emerald-300 mb-1">
                                          Your Answer:
                                        </p>
                                        <p className="text-sm text-slate-700 dark:text-slate-300 italic">
                                          "{userAnswer}"
                                        </p>
                                      </div>
                                    )}
                                  </div>
                                  <div className="text-right">
                                    <p className="text-xs font-semibold uppercase tracking-wide text-purple-400 dark:text-purple-200">
                                      Score
                                    </p>
                                    <div className="text-4xl font-black text-purple-700 dark:text-purple-200">
                                      {overallScore !== null
                                        ? overallScore
                                        : '—'}
                                    </div>
                                    <p className="text-xs font-medium uppercase text-purple-300 dark:text-purple-300/80">
                                      out of 100
                                    </p>
                                  </div>
                                </div>
                                <div
                                  className={`mt-6 grid gap-4 ${suggestion ? 'lg:grid-cols-2' : 'lg:grid-cols-1'}`}
                                >
                                  <div className="rounded-2xl bg-slate-900/5 p-5 shadow-inner dark:bg-slate-800/60">
                                    <p className="text-xs font-semibold uppercase tracking-wide text-purple-600 dark:text-purple-200">
                                      Evaluation Highlights
                                    </p>
                                    <ul className="mt-3 space-y-2 text-sm text-slate-700 dark:text-purple-100">
                                      {evaluationLines.map((line, i) => (
                                        <li
                                          key={i}
                                          className="flex items-start gap-2"
                                        >
                                          <span className="mt-1 inline-block h-2 w-2 rounded-full bg-purple-500"></span>
                                          <span>{line}</span>
                                        </li>
                                      ))}
                                    </ul>
                                  </div>
                                  {suggestion && (
                                    <div className="rounded-2xl bg-white/70 p-5 shadow-inner dark:bg-slate-800/70">
                                      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-200">
                                        Single Suggestion
                                      </p>
                                      <p className="mt-3 text-sm text-slate-700 dark:text-slate-100">
                                        {suggestion}
                                      </p>
                                    </div>
                                  )}
                                </div>
                                {criteriaEntries.length > 0 && (
                                  <div className="mt-6 rounded-2xl bg-white/70 p-5 shadow-inner dark:bg-slate-800/70">
                                    <p className="text-xs font-semibold uppercase tracking-wide text-purple-500 dark:text-purple-200">
                                      Category Scores
                                    </p>
                                    <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-3">
                                      {criteriaEntries.map(([key, value]) => {
                                        const normalizedValue =
                                          normalizeScore(value);
                                        return (
                                          <div
                                            key={key}
                                            className="rounded-xl bg-gradient-to-r from-purple-500/10 to-sky-500/10 px-3 py-2 text-xs font-semibold text-purple-700 shadow-sm dark:from-purple-500/20 dark:to-sky-500/20 dark:text-purple-100"
                                          >
                                            <span className="block uppercase tracking-wide">
                                              {key}
                                            </span>
                                            <span className="text-sm font-bold">
                                              {normalizedValue !== null
                                                ? `${normalizedValue}/100`
                                                : '—'}
                                            </span>
                                          </div>
                                        );
                                      })}
                                    </div>
                                  </div>
                                )}
                              </div>
                            </div>
                          );
                        })()}
                      {msg.type === 'status' && (
                        <div className="mb-6 flex justify-center">
                          <div className="rounded-full bg-gradient-to-r from-amber-400 via-orange-500 to-rose-500 px-5 py-2 text-sm font-semibold text-white shadow-lg">
                            {msg.text}
                          </div>
                        </div>
                      )}
                    </div>
                  ))
                )}
                <div ref={messagesEndRef} />
              </div>
              <div className="border-t border-slate-800/70 pt-4">
                {interviewComplete ? (
                  <div className="flex flex-col items-center gap-4 text-center">
                    <div className="rounded-full bg-gradient-to-r from-emerald-500 to-teal-500 px-4 py-1 text-xs font-semibold uppercase tracking-wide text-white shadow-lg">
                      Session wrapped
                    </div>
                    <h2 className="text-2xl font-bold text-slate-900 dark:text-white">
                      ✨ Interview Complete
                    </h2>
                    <p className="max-w-md text-sm text-slate-600 dark:text-slate-300">
                      Scroll up to review every question, response, and the
                      freshly revealed feedback. Ready for another round?
                    </p>
                    <button
                      onClick={startInterview}
                      className="inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-emerald-500 to-teal-500 px-6 py-3 text-sm font-semibold text-white shadow-lg transition hover:opacity-90"
                    >
                      Start New Interview
                    </button>
                  </div>
                ) : currentQuestion ? (
                  <form onSubmit={submitAnswer} className="space-y-4">
                    {(isListening || interimTranscript) && (
                      <div className="flex items-center gap-2 rounded-lg bg-red-50 border border-red-200 px-4 py-2 dark:bg-red-900/20 dark:border-red-700">
                        <span className="relative flex h-3 w-3">
                          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                          <span className="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
                        </span>
                        <span className="text-sm font-semibold text-red-700 dark:text-red-300">
                          {interimTranscript || 'Listening...'}
                        </span>
                      </div>
                    )}
                    
                    {/* Timer display next to input area for better visibility */}
                    {showTimer && (
                      <div className="flex items-center justify-between px-2 py-2 bg-slate-900/40 rounded-xl border border-slate-800">
                        <span className="text-xs font-medium text-slate-400">
                          Time for this question:
                        </span>
                        <div
                          className={`flex items-center gap-2 rounded-full px-4 py-1.5 text-sm font-semibold text-white ${timerPaused ? 'bg-slate-600' : timerBadgeClasses}`}
                        >
                          <span>{timerPaused ? '⏸' : '⏱'}</span>
                          <span className="font-mono text-base">{formatTime(timeRemaining)}</span>
                          {!isTimeUp && !submitting && (
                            <button
                              type="button"
                              onClick={toggleTimerPause}
                              className="rounded-full bg-white/10 px-2 py-0.5 text-xs font-semibold hover:bg-white/20 transition"
                            >
                              {timerPaused ? 'Resume' : 'Pause'}
                            </button>
                          )}
                        </div>
                      </div>
                    )}
                    
                    <div className="flex flex-col gap-4 md:flex-row md:items-start">
                      <textarea
                        value={answer}
                        onChange={(e) => setAnswer(e.target.value)}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
                            e.preventDefault();
                            if (!isTimeUp && !submitting) submitAnswer(e);
                          }
                        }}
                        disabled={isTimeUp || submitting}
                        placeholder="Type your answer or use 🎤 to speak..."
                        rows="4"
                        className="min-h-[7rem] flex-1 resize-none rounded-2xl border border-transparent bg-white/90 px-6 py-4 text-base text-slate-900 shadow-lg transition focus:border-sky-400 focus:outline-none focus:ring-4 focus:ring-sky-400/30 disabled:cursor-not-allowed disabled:opacity-70 dark:bg-slate-800/80 dark:text-white"
                        title="Tip: Press Ctrl+Enter to submit, Esc to clear"
                      />
                      <div className="flex flex-col gap-2">
                        <div className="flex gap-2">
                          <button
                            type="button"
                            onClick={toggleListening}
                            disabled={submitting}
                            className={`rounded-full p-3 text-2xl shadow-lg transition ${isListening ? 'bg-gradient-to-r from-red-500 to-rose-500 text-white animate-pulse' : 'border border-slate-200 bg-white/80 text-slate-600 hover:border-slate-300 hover:shadow-xl dark:border-slate-700 dark:bg-slate-800/70 dark:text-slate-200'}`}
                            title={
                              isListening
                                ? 'Stop recording'
                                : 'Record with microphone'
                            }
                          >
                            {isListening ? '⏸' : '🎤'}
                          </button>
                          <button
                            type="button"
                            onClick={() =>
                              currentQuestion &&
                              speakText(currentQuestion.question)
                            }
                            disabled={
                              submitting || isSpeaking || !currentQuestion
                            }
                            className="rounded-full border border-slate-200 bg-white/80 p-3 text-2xl text-slate-600 shadow-inner transition hover:border-slate-300 hover:bg-slate-50 disabled:opacity-50 dark:border-slate-700 dark:bg-slate-800/70 dark:text-slate-200"
                            title="Listen to question"
                          >
                            {isSpeaking ? '🔊' : '🔉'}
                          </button>
                          {isSpeaking && (
                            <button
                              type="button"
                              onClick={stopSpeaking}
                              className="rounded-full border border-red-200 bg-red-50 p-3 text-2xl text-red-600 shadow-inner transition hover:border-red-300 hover:bg-red-100 dark:border-red-700 dark:bg-red-900/30 dark:text-red-400"
                              title="Stop audio"
                            >
                              ⏹
                            </button>
                          )}
                        </div>
                        <button
                          type="submit"
                          disabled={submitting || isTimeUp}
                          className="rounded-full bg-gradient-to-r from-emerald-500 to-teal-500 px-6 py-3 text-base font-semibold text-white shadow-lg transition hover:from-emerald-600 hover:to-teal-600 disabled:from-slate-400 disabled:to-slate-500 disabled:opacity-70"
                        >
                          {submitting ? (
                            <span className="inline-flex items-center gap-2">
                              <span className="animate-spin">⏳</span>Sending
                            </span>
                          ) : isTimeUp ? (
                            "Time's Up"
                          ) : (
                            'Send Answer'
                          )}
                        </button>
                        <button
                          type="button"
                          onClick={startInterview}
                          className="rounded-full border border-slate-200 bg-white/80 px-4 py-2 text-sm font-semibold text-slate-600 shadow-inner transition hover:border-slate-300 hover:text-slate-800 dark:border-slate-700 dark:bg-slate-800/70 dark:text-slate-200 dark:hover:border-slate-600"
                        >
                          Restart
                        </button>
                      </div>
                    </div>
                    <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400 px-2">
                      <span>{answer.length} characters</span>
                      <span>Ctrl+Enter to submit quickly</span>
                    </div>
                  </form>
                ) : (
                  <div className="text-center space-y-3">
                    {interviewComplete && !showFinalResults ? (
                      <div className="flex flex-col items-center justify-center gap-4 py-8">
                        <div className="animate-spin text-4xl">⏳</div>
                        <p className="text-sm font-medium text-slate-400 dark:text-slate-300">
                          Processing your interview results...
                        </p>
                        <p className="text-xs text-slate-500 dark:text-slate-400">
                          {queuedEvaluations.length} of {answeredQuestions.length} evaluations complete
                        </p>
                      </div>
                    ) : (
                      <p className="text-sm font-medium text-slate-500 dark:text-slate-300">
                        Preparing next question...
                      </p>
                    )}
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default InterviewChatPage;
