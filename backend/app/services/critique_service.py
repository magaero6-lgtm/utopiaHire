"""AI-powered critique service for interview answers."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from ..core.config import get_settings


async def critique_answer_with_ai(
    question: str, answer: str, topic: str
) -> Dict[str, Any]:
    """
    Generate detailed critique for an interview answer using local AI model.
    
    Returns a dict with:
    - overall_score (0-100)
    - criteria_scores (clarity, correctness, relevance, structure, examples)
    - strengths, weaknesses, actionable_tips
    - suggested_answer outline
    """
    settings = get_settings()
    
    # Ensure AI is available
    try:
        from pathlib import Path
        import sys
        
        root_candidates = [Path.cwd(), Path(__file__).resolve().parents[3]]
        for cand in root_candidates:
            if (cand / "ai").exists():
                if str(cand) not in sys.path:
                    sys.path.insert(0, str(cand))
                break
        
        from ai.clients import OllamaClient
        from ai.settings import AISettings
    except ImportError:
        # Fallback: return default critique if AI not available
        return _default_critique(answer, question)
    
    try:
        ai_settings = AISettings.load("ai/.env.ai")
        client = OllamaClient(ai_settings)
    except Exception:
        return _default_critique(answer, question)
    
    # RAG: Retrieve relevant evaluation context
    context = _retrieve_evaluation_context(question, topic)
    context_section = ""
    if context:
        context_section = f"""\n\nRELEVANT EVALUATION GUIDELINES:\n{context}\n
Use these guidelines to inform your evaluation."""
    
    # Create a structured prompt for AI critique with RAG context
    critique_prompt = f"""You are an expert interviewer evaluating technical/career interview answers.

Question: {question}
Topic: {topic}
Candidate Answer: {answer}{context_section}

Provide ONLY valid JSON (no markdown, no extra text) in this exact format:
{{
  "overall_score": <0-100>,
  "criteria_scores": {{
    "clarity": <0-100>,
    "correctness": <0-100>,
    "relevance": <0-100>,
    "structure": <0-100>,
    "examples": <0-100>
  }},
  "strengths": ["strength1", "strength2"],
  "weaknesses": ["weakness1", "weakness2"],
  "actionable_tips": ["tip1", "tip2"],
  "suggested_answer": "Outline of an ideal answer..."
}}

Provide scores 0-100 reflecting the quality of the answer. Be fair but honest.
Consider the STAR method (Situation, Task, Action, Result) and look for specific examples and measurable impact.
"""
    
    try:
        res = client.chat(
            [{"role": "user", "content": critique_prompt}],
            model=ai_settings.model,
            temperature=0.3,  # Lower for consistent scoring
            max_tokens=1000,
        )
        
        # Extract JSON from response
        content = _extract_response_content(res)
        if content:
            # Try to parse as JSON
            try:
                critique = json.loads(content)
                # Validate structure
                if _validate_critique_structure(critique):
                    return critique
            except json.JSONDecodeError:
                pass
    except Exception:
        pass
    
    # If AI critique fails, return reasonable default with answer analysis
    return _default_critique(answer, question)


def _extract_response_content(res: Any) -> str:
    """Extract text content from Ollama response."""
    if not isinstance(res, dict):
        return ""
    
    if "message" in res and isinstance(res["message"], dict):
        return res["message"].get("content", "")
    
    if "response" in res and isinstance(res["response"], str):
        return res["response"]
    
    if "content" in res and isinstance(res["content"], str):
        return res["content"]
    
    if "text" in res and isinstance(res["text"], str):
        return res["text"]
    
    return ""


def _validate_critique_structure(critique: Any) -> bool:
    """Verify the critique has required fields."""
    if not isinstance(critique, dict):
        return False
    
    required = [
        "overall_score",
        "criteria_scores",
        "strengths",
        "weaknesses",
        "actionable_tips",
        "suggested_answer",
    ]
    
    for field in required:
        if field not in critique:
            return False
    
    # Ensure scores are 0-100
    if not (0 <= critique.get("overall_score", -1) <= 100):
        return False
    
    criteria = critique.get("criteria_scores", {})
    for criterion_score in criteria.values():
        if not (0 <= criterion_score <= 100):
            return False
    
    return True


def _retrieve_evaluation_context(question: str, topic: str) -> str:
    """
    RAG function to retrieve relevant evaluation guidelines and best practices.
    
    Args:
        question: The interview question being evaluated
        topic: The topic/category of the question
    
    Returns:
        Formatted context string with evaluation guidelines
    """
    try:
        from pathlib import Path
        import sys
        
        root_candidates = [Path.cwd(), Path(__file__).resolve().parents[3]]
        for cand in root_candidates:
            if (cand / "ai").exists():
                if str(cand) not in sys.path:
                    sys.path.insert(0, str(cand))
                break
        
        from ai.pipelines.retrieval import search_index
        from ai.settings import AISettings
        
        ai_settings = AISettings.load("ai/.env.ai")
        index_dir = Path("ai/index")
        
        # Search for relevant evaluation criteria
        query = f"interview evaluation criteria {topic} best practices STAR method"
        hits = search_index(index_dir, query, top_k=2, settings=ai_settings)
        
        if not hits:
            return ""
        
        context_parts = []
        for item, score in hits:
            if score > 0.5:  # Only include highly relevant results
                context_parts.append(f"- {item.text}")
        
        return "\n".join(context_parts) if context_parts else ""
    
    except Exception:
        # Silently fail if RAG is not available
        return ""


def _default_critique(answer: str, question: str) -> Dict[str, Any]:
    """
    Return a contextual critique when AI is unavailable.
    
    Performs heuristic checks to detect off-topic/irrelevant answers and score appropriately.
    """
    # Heuristic-based scoring
    answer_lower = answer.lower().strip()
    question_lower = question.lower().strip()
    
    # Check if answer is essentially empty
    if not answer_lower or len(answer_lower) < 10:
        return _score_answer(
            0,
            "Empty or insufficient answer",
            ["No substantive response provided"],
            ["Provide at least a few sentences with relevant details"],
        )

    # Detect clearly hostile, rude, or non-cooperative responses and score them at zero
    hostile_phrases = {
        "fuck", "shit", "ass", "damn", "hell", "bitch", "bastard",
        "i don't like you", "i dont like you", "i hate you", "hate this",
        "won't answer", "will not answer", "refuse to answer",
        "screw you", "go to hell", "piss off", "shut up",
    }
    
    # Check for curse words or hostile phrases
    answer_words = answer_lower.replace(",", " ").replace(".", " ").split()
    if any(phrase in answer_lower for phrase in hostile_phrases) or \
       any(word in hostile_phrases for word in answer_words):
        return _score_answer(
            0,
            "Response is inappropriate and unprofessional",
            [],
            [
                "Maintain professionalism in all responses",
                "Address the question constructively",
                "Use appropriate language in professional settings",
            ],
        )
    
    # Check for obvious off-topic answers (red flags)
    off_topic_indicators = [
        # Sports topics
        ("football", "soccer", "ronaldo", "messi", "lebron", "nba", "cricket", "tennis"),
        # Food topics
        ("pizza", "burger", "cake", "restaurant", "cooking"),
        # Entertainment topics
        ("movie", "netflix", "tv show", "music", "celebrity"),
        # Completely unrelated
        ("weather", "traffic", "shopping", "vacation", "weekend"),
    ]
    
    answer_tokens = set(answer_lower.split())
    for category in off_topic_indicators:
        if any(token in answer_tokens for token in category):
            return _score_answer(
                3,
                "Off-topic response",
                ["Attempted to respond"],
                [
                    "Your answer should address the question directly",
                    "Stay focused on the technical/professional topic",
                    "Avoid discussing unrelated subjects",
                ],
            )
    
    # Check for answer relevance to question keywords
    question_keywords = _extract_keywords(question_lower)
    answer_keywords = _extract_keywords(answer_lower)
    
    # Calculate relevance score
    if question_keywords:
        keyword_overlap = len(question_keywords & answer_keywords) / len(question_keywords)
    else:
        keyword_overlap = 0.0
    
    # Bonus for having many relevant keywords (depth)
    keyword_depth = min(len(answer_keywords) / 8, 1.0)  # More keywords = better
    
    # Scoring based on relevance and length
    length_score = min(len(answer_lower) / 250, 1.0) * 25  # Up to 25 points
    relevance_score = (keyword_overlap * 0.6 + keyword_depth * 0.4) * 50  # Up to 50 points
    
    # Bonus for specific metrics or numbers
    metrics_bonus = 10 if any(char.isdigit() for char in answer_lower) else 0
    
    # Structure/flow indicators
    structure_score = 15 if any(word in answer_lower for word in 
                               ["first", "second", "then", "finally", "therefore", "because"]) else 5
    
    overall_score = int(length_score + relevance_score + structure_score + metrics_bonus)

    # Heavily penalize answers that have no relevant keywords and minimal length
    if keyword_overlap == 0 and keyword_depth == 0 and len(answer_lower.split()) <= 6:
        overall_score = 0
    overall_score = max(0, min(100, overall_score))  # Clamp to 0-100
    
    # Generate contextual feedback
    if overall_score >= 70:
        return _score_answer(overall_score, "Good response with relevant details",
                           ["Clear structure", "Specific examples"],
                           ["Add more metrics or quantifiable results"])
    elif overall_score >= 50:
        return _score_answer(overall_score, "Adequate response but needs improvement",
                           ["Addresses the question", "Some relevant details"],
                           ["Include specific metrics", "Provide more examples", 
                            "Clarify the outcome and impact"])
    elif overall_score >= 30:
        return _score_answer(overall_score, "Partial response with limited relevance",
                           ["Attempts to answer"],
                           ["Directly address what was asked", "Include concrete examples",
                            "Explain the problem-solving approach", "Add measurable results"])
    else:
        return _score_answer(
            overall_score,
            "Response is not addressing the question",
            [],
            [
                "Carefully read and answer the question",
                "Provide specific examples from your experience",
                "Explain your actions and their outcomes",
            ],
        )


def _extract_keywords(text: str) -> set:
    """Extract meaningful keywords from text."""
    # Common software engineering keywords
    tech_keywords = {
        # Infrastructure & deployment
        "infrastructure", "shipped", "deployed", "deployment", "constraints", "limited", "resource",
        "mitigated", "mitigation", "scaling", "scalability", "optimization", "performance",
        "latency", "throughput", "availability", "reliability", "downtime",
        # Problem solving
        "problem", "solved", "solution", "issue", "bug", "fixed", "challenge", "overcame",
        "workaround", "implemented", "designed", "architected", "refactored",
        # Architecture
        "architecture", "system", "design", "built", "developed", "created", "engineered",
        "microservices", "monolith", "distributed", "serverless", "containers",
        # Technology
        "aws", "gcp", "azure", "docker", "kubernetes", "k8s", "database", "sql", "nosql",
        "api", "rest", "graphql", "backend", "frontend", "frontend", "react", "angular", "vue",
        "node", "python", "java", "go", "rust", "typescript", "javascript",
        # Development practices
        "testing", "ci", "cd", "devops", "monitoring", "observability", "logging", "metrics",
        "performance", "optimization", "caching", "cache", "indexing", "query", "load balancing",
        # Metrics & results
        "reduced", "improved", "decreased", "increased", "optimized", "percentage", "percent",
        "times", "faster", "slower", "throughput", "requests", "users", "concurrent",
        "impact", "result", "outcome", "achieved", "delivered", "shipped", "released",
        # Team & collaboration
        "team", "collaborated", "partner", "led", "managed", "coordinated", "communication",
        "stakeholder", "customer", "requirement", "deadline", "delivered", "shipped",
        # Learning & reflection
        "learned", "lesson", "experience", "takeaway", "discovered", "understood", "realized",
        "future", "next", "apply", "similar", "different", "approach", "strategy",
    }
    
    words = set(text.lower().split())
    return words & tech_keywords


def _score_answer(overall: int, summary: str, strengths: list, weaknesses: list) -> Dict[str, Any]:
    """Helper to create a structured critique response."""
    # Distribute scores based on overall score
    if overall >= 80:
        criteria_base = 85
    elif overall >= 60:
        criteria_base = 70
    elif overall >= 40:
        criteria_base = 55
    elif overall >= 20:
        criteria_base = 35
    else:
        criteria_base = 10
    
    # Vary criteria scores slightly
    criteria_scores = {
    "clarity": min(criteria_base + 5, 100),
    "correctness": min(criteria_base + 3, 100),
    "relevance": max(criteria_base - 15, 0) if overall < 30 else criteria_base,
    "structure": min(criteria_base, 100),
    "examples": max(criteria_base - 8, 0),
    }
    
    return {
        "overall_score": overall,
        "criteria_scores": criteria_scores,
        "strengths": strengths or [
            "Provided a response",
        ],
        "weaknesses": weaknesses or [
            "Consider more specific details",
        ],
        "actionable_tips": [
            "Use the STAR method: Situation, Task, Action, Result",
            "Include specific metrics and quantifiable outcomes",
            "Outline your answer before speaking",
        ],
        "suggested_answer": (
            "An ideal answer would include: (1) The specific infrastructure constraint you faced, "
            "(2) What actions you took to mitigate it, (3) The measurable impact/result, "
            "(4) What you learned for future similar situations."
        ),
    }
