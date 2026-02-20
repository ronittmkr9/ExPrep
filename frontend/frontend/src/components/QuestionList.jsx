import React from "react";

// QuestionList.jsx
function QuestionList({ questions }) {
  if (!questions) return null;

  return (
    <div>
      <h2>MCQs</h2>
      {questions.mcqs && questions.mcqs.length > 0 ? (
        questions.mcqs.map((q, idx) => (
          <div key={idx} style={{ marginBottom: "1rem" }}>
            <p><strong>Q:</strong> {q.question}</p>
            <ul>
              {q.options.map((opt, i) => (
                <li key={i}>{opt}</li>
              ))}
            </ul>
            <p><strong>Answer:</strong> {q.answer}</p>
          </div>
        ))
      ) : (
        <p>No MCQs generated.</p>
      )}

      <h2>Short Questions</h2>
      {questions.short_questions && questions.short_questions.length > 0 ? (
        questions.short_questions.map((q, idx) => (
          <div key={idx} style={{ marginBottom: "1rem" }}>
            <p><strong>Q:</strong> {q.question}</p>
            <p><strong>Answer:</strong> {q.answer}</p>
          </div>
        ))
      ) : (
        <p>No short questions generated.</p>
      )}

      <h2>Long Questions</h2>
      {questions.long_questions && questions.long_questions.length > 0 ? (
        questions.long_questions.map((q, idx) => (
          <div key={idx} style={{ marginBottom: "1rem" }}>
            <p><strong>Q:</strong> {q.question}</p>
            <p><strong>Answer:</strong> {q.answer}</p>
          </div>
        ))
      ) : (
        <p>No long questions generated.</p>
      )}

      <h2>Viva Questions</h2>
      {questions.viva_questions && questions.viva_questions.length > 0 ? (
        questions.viva_questions.map((q, idx) => (
          <div key={idx} style={{ marginBottom: "1rem" }}>
            <p><strong>Q:</strong> {q.question}</p>
            <p><strong>Answer:</strong> {q.answer}</p>
          </div>
        ))
      ) : (
        <p>No viva questions generated.</p>
      )}
    </div>
  );
}

export default QuestionList;



