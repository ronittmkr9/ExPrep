import { useState } from "react";

function MCQ({ mcq }) {
  const [selected, setSelected] = useState(null);
  const [showAnswer, setShowAnswer] = useState(false);

  return (
    <div style={{ marginBottom: "20px" }}>
      <p><strong>{mcq.question}</strong></p>

      {mcq.options.map((option, index) => (
        <div key={index}>
          <label>
            <input
              type="radio"
              name={mcq.question}
              value={option}
              onChange={() => setSelected(option)}
            />
            {option}
          </label>
        </div>
      ))}

      <button onClick={() => setShowAnswer(true)}>Check Answer</button>

      {showAnswer && (
        <p>
          Correct Answer: <strong>{mcq.answer}</strong>
        </p>
      )}
    </div>
  );
}

export default MCQ;
