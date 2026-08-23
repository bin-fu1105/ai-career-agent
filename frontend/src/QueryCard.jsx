import ExamplePrompts from "./ExamplePrompts";

function QueryCard({
  question,
  onQuestionChange,
  onSubmit,
  onKeyDown,
  loading,
  examples,
}) {
  const canSubmit = Boolean(question.trim()) && !loading;

  return (
    <section id="ask" className="query-card" aria-labelledby="ask-title">
      <div className="query-card-header">
        <h2 id="ask-title">Ask the agent</h2>
        <p>Jobs, skill gaps, or interview prep — one question is enough.</p>
      </div>

      <ExamplePrompts
        examples={examples}
        onSelect={onQuestionChange}
        disabled={loading}
      />

      <textarea
        className="query-input"
        placeholder="What kind of job are you looking for?"
        value={question}
        onChange={(event) => onQuestionChange(event.target.value)}
        onKeyDown={onKeyDown}
        rows={6}
        disabled={loading}
      />

      <div className="query-card-footer">
        <button
          type="button"
          className="btn btn-primary"
          onClick={onSubmit}
          disabled={!canSubmit}
        >
          {loading ? "Agent is working…" : "Search / Ask AI"}
        </button>
        {loading && (
          <p className="query-loading" aria-live="polite">
            The agent is deciding whether to search jobs, analyze skills, or
            answer directly…
          </p>
        )}
        <p className="query-hint">Ctrl or Cmd + Enter to send</p>
      </div>
    </section>
  );
}

export default QueryCard;
