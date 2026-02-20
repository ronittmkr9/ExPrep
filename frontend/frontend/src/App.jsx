import { useState } from "react";
import UploadForm from "./components/UploadForm";
import QuestionList from "./components/QuestionList";

function App() {
  const [questions, setQuestions] = useState(null);

  return (
    <div className="App">
      <h1>ExPrep Question Generator</h1>
      <UploadForm setQuestions={setQuestions} />
      <QuestionList questions={questions} />
    </div>
  );
}

export default App;
