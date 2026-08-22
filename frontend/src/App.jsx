import { useState } from "react";
import axios from "axios";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import AgentTrace from "./AgentTrace";
import ExamplePrompts from "./ExamplePrompts";
import JobCard from "./JobCard";
import "./App.css";

const API_BASE = (import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000").replace(
  /\/$/,
  ""
);

function App() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [jobs, setJobs] = useState([]);
  const [toolCalls, setToolCalls] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [errorRequestId, setErrorRequestId] = useState("");
  const [hasResult, setHasResult] = useState(false);

  async function handleSearch() {
    if (!question.trim() || loading) {
      return;
    }

    setLoading(true);
    setError("");
    setErrorRequestId("");
    setAnswer("");
    setJobs([]);
    setToolCalls([]);
    setHasResult(false);

    try {
      const response = await axios.post(`${API_BASE}/career/search`, {
        question: question,
      });

      setAnswer(response.data.answer);
      setJobs(response.data.jobs || []);
      setToolCalls(response.data.tool_calls || []);
      setHasResult(true);
    } catch (err) {
      const detail = err.response?.data?.detail;
      const requestId =
        err.response?.data?.request_id ||
        err.response?.headers?.["x-request-id"] ||
        "";

      setError(
        typeof detail === "string"
          ? detail
          : err.message || "Failed to get a response from the Career Agent."
      );
      setErrorRequestId(requestId);
    } finally {
      setLoading(false);
    }
  }

  function handleKeyDown(event) {
    if ((event.metaKey || event.ctrlKey) && event.key === "Enter") {
      event.preventDefault();
      handleSearch();
    }
  }

  const searchedJobs = toolCalls.some((call) => call.name === "search_jobs");
  const canSubmit = Boolean(question.trim()) && !loading;

  return (
    <div className="app">
      <header className="app-header">
        <h1>AI Career Agent</h1>
        <p className="app-subtitle">
          Ask for jobs, skill gaps, or interview advice. The agent chooses
          tools and does not invent listings.
        </p>
      </header>

      <ExamplePrompts onSelect={setQuestion} disabled={loading} />

      <textarea
        placeholder="What kind of job are you looking for?"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        onKeyDown={handleKeyDown}
        rows={6}
        disabled={loading}
      />

      <button onClick={handleSearch} disabled={!canSubmit}>
        {loading ? "Agent is working…" : "Search / Ask AI"}
      </button>

      {loading && (
        <p className="loading" aria-live="polite">
          The agent is deciding whether to search jobs, analyze skills, or
          answer directly…
        </p>
      )}

      {error && (
        <div className="error" role="alert">
          <p>{error}</p>
          {errorRequestId && (
            <p className="error-request-id">request_id: {errorRequestId}</p>
          )}
        </div>
      )}

      {hasResult && <AgentTrace toolCalls={toolCalls} />}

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

      {hasResult && searchedJobs && jobs.length === 0 && (
        <div className="jobs-empty">
          <h2>Jobs</h2>
          <p>No live listings for this query.</p>
        </div>
      )}

      {jobs.length > 0 && (
        <div className="jobs">
          <h2>Jobs</h2>
          <div className="job-list">
            {jobs.map((job, index) => (
              <JobCard key={job.url || `${job.job}-${index}`} job={job} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
