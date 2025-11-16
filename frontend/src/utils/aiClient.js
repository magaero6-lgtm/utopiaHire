/**
 * AI client utilities for calling backend AI endpoints.
 * Handles index building, querying, and result formatting.
 */
import apiClient from './apiClient';

const AI_INDEX_STATE_KEY = 'ai_index_built';

/**
 * Lazy-build the AI index (called once per session).
 * Caches state in sessionStorage to avoid rebuilding.
 */
export async function ensureAIIndexBuilt() {
  // Check if already built in this session
  if (sessionStorage.getItem(AI_INDEX_STATE_KEY) === 'true') {
    return true;
  }

  try {
    const response = await apiClient.post('/ai/index');
    const data = response.data;
    if (data && data.count >= 0) {
      sessionStorage.setItem(AI_INDEX_STATE_KEY, 'true');
      return true;
    }
  } catch (err) {
    console.error('Failed to build AI index:', err);
    return false;
  }

  return false;
}

/**
 * Query the AI with a question and get citations.
 */
export async function askAI(query) {
  if (!query || !query.trim()) {
    throw new Error('Query cannot be empty');
  }

  // Ensure index is built first
  const indexReady = await ensureAIIndexBuilt();
  if (!indexReady) {
    console.warn('AI index not ready; proceeding with query anyway.');
  }

  const response = await apiClient.post('/ai/answer', { query: query.trim() });
  return response.data;  // { answer, citations, used_model }
}

/**
 * Format AI response for display.
 */
export function formatAIResponse(response) {
  return {
    answer: response.answer || '(No answer)',
    citations: response.citations || [],
    model: response.used_model || 'unknown',
  };
}

/**
 * Extract and highlight citations in answer text.
 */
export function parseCitations(text) {
  // Match patterns like [job:1] or [resume:1]
  const citationRegex = /\[([\w:]+)\]/g;
  const citations = [];
  let match;

  while ((match = citationRegex.exec(text)) !== null) {
    if (!citations.find((c) => c.id === match[1])) {
      citations.push({ id: match[1] });
    }
  }

  return citations;
}
