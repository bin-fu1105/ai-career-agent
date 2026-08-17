import { useState } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSearch() {
    setLoading(true);
    setError("");
    setAnswer("");

    try {
      const response = await axios.post(
        "http://127.0.0.1:8000/career/search",
        {
          question: question,
        }
      );

      setAnswer(response.data.answer);
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(
        typeof detail === "string"
          ? detail
          : err.message || "Failed to get a response from the Career Agent."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <h1>AI Career Agent</h1>

      <textarea
        placeholder="What kind of job are you looking for?"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        rows={6}
        disabled={loading}
      />

      <button onClick={handleSearch} disabled={loading}>
        {loading ? "Thinking..." : "Search / Ask AI"}
      </button>

      {error && <p className="error">{error}</p>}

           {answer && (
        <div className="result">
          <h2>Answer</h2>

          <div className="answer">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {answer}
            </ReactMarkdown>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
