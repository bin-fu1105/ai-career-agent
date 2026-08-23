function formatInput(input) {
  if (!input || typeof input !== "object") {
    return "";
  }

  return Object.entries(input)
    .filter(([, value]) => value != null && String(value).trim() !== "")
    .map(([key, value]) => `${key}: ${value}`)
    .join(" · ");
}

function AgentTrace({ toolCalls }) {
  const calls = Array.isArray(toolCalls) ? toolCalls : [];

  return (
    <section className="agent-trace" aria-label="Agent tools">
      <h2>Tools used</h2>
      {calls.length === 0 ? (
        <p className="agent-trace-empty">
          No tools used — answered from the model only.
        </p>
      ) : (
        <ul className="agent-trace-list">
          {calls.map((call, index) => {
            const detail = formatInput(call.input);
            return (
              <li
                key={`${call.name}-${index}`}
                className="agent-trace-chip"
              >
                <span className="agent-trace-name">Used {call.name}</span>
                {detail && (
                  <span className="agent-trace-input">{detail}</span>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}

export default AgentTrace;
