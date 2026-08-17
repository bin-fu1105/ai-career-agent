import { useState } from "react";
import axios from "axios";

function App() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);

  async function handleSearch() {
    const response = await axios.post(
      "http://127.0.0.1:8000/career/search",
      {
        question: question,
      }
    );

    setResult(response.data);
  }

  return (
    <div>
      <h1>AI Career Agent</h1>

      <textarea
        placeholder="What kind of job are you looking for?"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
      />

      <br />

      <button onClick={handleSearch}>
        Search
      </button>

      {result && (
        <div>
          <h2>Result</h2>

          <p>
            <strong>Question:</strong> {result.question}
          </p>

          <p>
            <strong>Message:</strong> {result.message}
          </p>
        </div>
      )}
    </div>
  );
}

export default App;