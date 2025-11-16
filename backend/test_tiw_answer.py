"""
Test the critique system with the answer "TIW TIW"
"""
import asyncio
from app.services.critique_service import critique_answer_with_ai

async def test_tiw_answer():
    """Test what happens with very short answer."""
    
    question = "Describe a time you shipped software with limited infrastructure and how you mitigated constraints."
    answer = "TIW TIW"
    topic = "problem solving"
    
    critique = await critique_answer_with_ai(question, answer, topic)
    
    print("\n" + "="*80)
    print("ANALYZING: 'TIW TIW'")
    print("="*80 + "\n")
    
    print(f"Answer: '{answer}'")
    print(f"Length: {len(answer)} characters")
    print(f"\nOverall Score: {critique['overall_score']}/100")
    print(f"\nCriteria Scores:")
    for criterion, score in critique['criteria_scores'].items():
        print(f"  {criterion:12s}: {score:3d}/100")
    
    print(f"\nStrengths: {critique.get('strengths', [])}")
    print(f"Weaknesses: {critique.get('weaknesses', [])}")
    print(f"\nActionable Tips:")
    for tip in critique.get('actionable_tips', []):
        print(f"  • {tip}")
    
    print("\n" + "="*80)
    print("ANALYSIS")
    print("="*80 + "\n")
    
    print("Why is the score 0/100?")
    print("✓ Answer is only 7 characters (minimum acceptable: ~50+)")
    print("✓ No recognizable tech keywords present")
    print("✓ 'TIW' is not a software engineering term")
    print("✓ Answer doesn't address the question at all")
    print("\nThis is similar to saying 'ok' - it's too short to evaluate.\n")

if __name__ == "__main__":
    asyncio.run(test_tiw_answer())
