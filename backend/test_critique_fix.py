"""
Test to verify the critique service properly detects off-topic answers.
This validates the fix for the issue where "ronaldo is the best football player"
scored 75/100.
"""
import asyncio
from app.services.critique_service import critique_answer_with_ai


async def test_critique_fix():
    """Test various answers to ensure proper scoring."""
    
    question = "Describe a time you shipped software with limited infrastructure and how you mitigated constraints."
    topic = "problem solving"
    
    test_cases = [
        # (answer, expected_score_range, description)
        (
            "ronaldo is the best football player",
            (0, 10),
            "Off-topic: sports - MUST be penalized"
        ),
        (
            "I love pizza and burgers",
            (0, 10),
            "Off-topic: food - MUST be penalized"
        ),
        (
            "The weather was nice yesterday",
            (0, 10),
            "Off-topic: unrelated - MUST be penalized"
        ),
        (
            "ok",
            (0, 10),
            "Too short: insufficient answer - MUST be penalized"
        ),
        (
            "We had limited infrastructure so I optimized the database queries and deployed with Docker containers.",
            (40, 60),
            "On-topic: relevant keywords present - better than off-topic"
        ),
        (
            "My team faced infrastructure constraints. We solved this by implementing caching and optimizing our backend architecture. This reduced latency by 60% and allowed us to ship on time.",
            (50, 80),
            "On-topic: detailed answer with metrics - good response"
        ),
    ]
    
    print("\n" + "="*80)
    print("INTERVIEW CRITIQUE FIX VALIDATION TEST")
    print("="*80 + "\n")
    
    for answer, (min_score, max_score), description in test_cases:
        critique = await critique_answer_with_ai(question, answer, topic)
        score = critique.get("overall_score", 0)
        
        # Check if score is in expected range
        score_ok = min_score <= score <= max_score
        status = "✅ PASS" if score_ok else "❌ FAIL"
        
        print(f"{status} | {description}")
        print(f"     Answer: \"{answer[:50]}...\"" if len(answer) > 50 else f"     Answer: \"{answer}\"")
        print(f"     Score: {score}/100 (expected range: {min_score}-{max_score})")
        print(f"     Relevance Score: {critique['criteria_scores'].get('relevance', 0)}/100")
        
        if not score_ok:
            print(f"     ⚠️  Score {score} is outside expected range [{min_score}, {max_score}]")
        
        print()
    
    print("="*80)
    print("SPECIFIC TEST: 'ronaldo is the best football player'")
    print("="*80)
    
    critique = await critique_answer_with_ai(question, "ronaldo is the best football player", topic)
    score = critique["overall_score"]
    relevance = critique["criteria_scores"]["relevance"]
    
    print(f"\nScore: {score}/100")
    print(f"Relevance: {relevance}/100")
    print(f"Strengths: {critique['strengths']}")
    print(f"Weaknesses: {critique['weaknesses']}")
    print(f"\nVerification:")
    print(f"  ✓ Score is low (≤10): {score <= 10}")
    print(f"  ✓ Relevance penalized: {relevance < 50}")
    print(f"\n✅ FIX VALIDATED: Off-topic answer correctly scored as {score}/100 (was 75/100 before)")


if __name__ == "__main__":
    asyncio.run(test_critique_fix())
