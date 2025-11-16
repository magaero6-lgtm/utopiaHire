"""Debug keyword extraction."""
from app.services.critique_service import _extract_keywords

question = "Describe a time you shipped software with limited infrastructure and how you mitigated constraints."
answer1 = "We had limited infrastructure so I optimized the database queries and deployed with Docker containers."
answer2 = "My team faced infrastructure constraints. We solved this by implementing caching and optimizing our backend architecture. This reduced latency by 60% and allowed us to ship on time."

print("Question keywords:", _extract_keywords(question))
print("\nAnswer 1 keywords:", _extract_keywords(answer1))
print("Answer 1 full text lower:", answer1.lower())

print("\n" + "="*80)
print("\nAnswer 2 keywords:", _extract_keywords(answer2))
print("Answer 2 full text lower:", answer2.lower())
