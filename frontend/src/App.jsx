import { useState } from "react";
import axios from "axios";
import AgentTrace from "./AgentTrace";
import AgentWorkflow from "./AgentWorkflow";
import AnswerCard from "./AnswerCard";
import Hero from "./Hero";
import JobCard from "./JobCard";
import Navbar from "./Navbar";
import QueryCard from "./QueryCard";
import "./App.css";

const EXAMPLES = [
  {
    label: "Find jobs",
    text: "I want to find an AI Engineer job in London",
  },
  {
    label: "Skill gap",
    text: "I know Python, PyTorch and FastAPI. What skills am I missing for an AI Engineer role?",
  },
  {
    label: "Interview advice",
    text: "How should I prepare for an AI Engineer interview?",
  },
];

const API_BASE = (import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000").replace(
  /\/$/,
  ""
);

function scrollToId(id) {
  const node = document.getElementById(id);
  if (node) {
    node.scrollIntoView({ behavior: "smooth", block: "start" });
  }
}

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

  function handleDemo() {
    setQuestion(EXAMPLES[0].text);
    scrollToId("ask");
  }

  const searchedJobs = toolCalls.some((call) => call.name === "search_jobs");

  return (
    <div className="app-shell" id="top">
      <Navbar />

      <main className="app">
        <Hero onAsk={() => scrollToId("ask")} onDemo={handleDemo} />

        <AgentWorkflow
          loading={loading}
          toolCalls={toolCalls}
          hasResult={hasResult}
        />

        <QueryCard
          question={question}
          onQuestionChange={setQuestion}
          onSubmit={handleSearch}
          onKeyDown={handleKeyDown}
          loading={loading}
          examples={EXAMPLES}
        />

        {error && (
          <div className="error" role="alert">
            <p>{error}</p>
            {errorRequestId && (
              <p className="error-request-id">request_id: {errorRequestId}</p>
            )}
          </div>
        )}

        <div id="results" className="results">
          {hasResult && <AgentTrace toolCalls={toolCalls} />}

          <AnswerCard answer={answer} toolCalls={toolCalls} />

          {hasResult && searchedJobs && jobs.length === 0 && (
            <div className="jobs-empty">
              <h2>Jobs</h2>
              <p>No live listings for this query.</p>
            </div>
          )}

          {jobs.length > 0 && (
            <div className="jobs">
              <h2>Live roles</h2>
              <div className="job-list">
                {jobs.map((job, index) => (
                  <JobCard key={job.url || `${job.job}-${index}`} job={job} />
                ))}
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
