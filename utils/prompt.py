def generate_prompt(context):
    return f"""
You are an expert University professor and technical interviewer. 
Generate high quality exam questions and interview questions based strictly on the content below.

CONTENT:
{context}
Return ONLY valid JSON with this structure:
INSTRUCTION:
1. GENERATE:
   - 5 Short Questions
   - 5 Long Questions
   - 5 Viva Questions
   - 5 MCQs

2. Avoid copying sentence directly.
3. Cover different aspects of the content.
4. Return only valid questions.
5. Also cover most important parts.


JSON FORMAT:
{{
  "short_questions": [{{"question": "...", "answer": "...", "difficulty": "Easy", "topic": "..."}}],
  "long_questions": [{{"question": "...", "answer": "...", "difficulty": "Medium", "topic": "..."}}],
  "viva_questions": [{{"question": "...", "answer": "...", "difficulty": "Easy", "topic": "..."}}],
  "mcqs": [{{"question": "...", "options": ["A", "B", "C", "D"], "answer": "...", "difficulty": "Medium", "topic": "..."}}]
}}

Do not write anything else. Only return valid JSON.
"""







