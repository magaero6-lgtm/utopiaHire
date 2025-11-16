import { useEffect } from 'react';

function normalizeMessage(message) {
  if (message == null) return '';
  if (typeof message === 'string') return message;
  if (Array.isArray(message)) {
    return message
      .map((m) => normalizeMessage(m))
      .filter(Boolean)
      .join('\n');
  }
  if (typeof message === 'object') {
    // FastAPI/Pydantic v2 often returns list of errors under 'detail' or a validation error format
    if (message.detail) {
      return normalizeMessage(message.detail);
    }
    const keys = ['msg', 'message', 'error'];
    for (const k of keys) {
      if (message[k]) return String(message[k]);
    }
    try {
      return JSON.stringify(message);
    } catch (_) {
      return 'An error occurred';
    }
  }
  return String(message);
}

function Notification({ type = 'info', message, onDismiss, duration = 4000 }) {
  useEffect(() => {
    if (!message) return undefined;
    const timer = setTimeout(() => {
      onDismiss?.();
    }, duration);
    return () => clearTimeout(timer);
  }, [message, duration, onDismiss]);

  const text = normalizeMessage(message);
  if (!text) return null;

  const styles = {
    info: 'bg-blue-50 text-blue-700 border-blue-200',
    success: 'bg-green-50 text-green-700 border-green-200',
    warning: 'bg-yellow-50 text-yellow-700 border-yellow-200',
    error: 'bg-red-50 text-red-700 border-red-200',
  };

  return (
    <div
      className={`flex items-center justify-between rounded-lg border px-6 py-3 text-sm shadow-md ${styles[type]}`}
    >
      <span className="whitespace-pre-line">{text}</span>
      <button
        type="button"
        onClick={onDismiss}
        className="font-medium hover:opacity-75 transition-opacity duration-300"
      >
        ×
      </button>
    </div>
  );
}

export default Notification;
