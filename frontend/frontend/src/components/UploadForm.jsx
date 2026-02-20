import axios from "axios";
import { useState } from "react";

function UploadForm({ setQuestions }) {
  const [file, setFile] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();

    const formData = new FormData();
    formData.append("file", file);

    const response = await axios.post(
      "http://localhost:8000/generate-questions/",
      formData,
      {
        headers: { "Content-Type": "multipart/form-data" },
      }
    );

    setQuestions(response.data);
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        type="file"
        accept=".txt,.pdf"
        onChange={(e) => setFile(e.target.files[0])}
        required
      />
      <button type="submit">Generate Questions</button>
    </form>
  );
}

export default UploadForm;
