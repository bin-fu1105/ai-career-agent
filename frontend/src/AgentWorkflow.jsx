import { useEffect, useState } from "react";

const STEPS = [
  {
    id: "understand",
    label: "Understanding request",
    detail: "Reading the question and intent",
  },
  {
    id: "select",
    label: "Selecting tools",
    detail: "Choosing search, skill gap, or a direct answer",
  },
  {
    id: "search",
    label: "Searching information",
    detail: "Calling live tools when needed",
  },
  {
    id: "generate",
    label: "Generating response",
    detail: "Writing the grounded answer",
  },
];

function stepStatus(index, { loading, activeIndex, usedTools, hasResult }) {
  if (loading) {
    if (index < activeIndex) {
      return "done";
    }
    if (index === activeIndex) {
      return "active";
    }
    return "pending";
  }

  if (!hasResult) {
    return "pending";
  }

  if (index === 2 && !usedTools) {
    return "skipped";
  }

  return "done";
}

function AgentWorkflow({ loading, toolCalls, hasResult }) {
  const [activeIndex, setActiveIndex] = useState(0);
  const usedTools = Array.isArray(toolCalls) && toolCalls.length > 0;

  useEffect(() => {
    if (!loading) {
      setActiveIndex(0);
      return undefined;
    }

    setActiveIndex(0);
    const timer = window.setInterval(() => {
      setActiveIndex((current) => Math.min(current + 1, STEPS.length - 1));
    }, 700);

    return () => window.clearInterval(timer);
  }, [loading]);

  if (!loading && !hasResult) {
    return (
      <section id="how" className="workflow" aria-labelledby="how-title">
        <h2 id="how-title">How the agent works</h2>
        <ol className="workflow-list">
          {STEPS.map((step) => (
            <li key={step.id} className="workflow-step is-pending">
              <span className="workflow-index" />
              <div>
                <p className="workflow-label">{step.label}</p>
                <p className="workflow-detail">{step.detail}</p>
              </div>
            </li>
          ))}
        </ol>
      </section>
    );
  }

  return (
    <section id="how" className="workflow" aria-labelledby="how-title">
      <h2 id="how-title">Agent workflow</h2>
      <ol className="workflow-list">
        {STEPS.map((step, index) => {
          const status = stepStatus(index, {
            loading,
            activeIndex,
            usedTools,
            hasResult,
          });

          return (
            <li
              key={step.id}
              className={`workflow-step is-${status}`}
            >
              <span className="workflow-index" />
              <div>
                <p className="workflow-label">{step.label}</p>
                <p className="workflow-detail">
                  {status === "skipped"
                    ? "Skipped — no tool was needed"
                    : step.detail}
                </p>
              </div>
            </li>
          );
        })}
      </ol>
    </section>
  );
}

export default AgentWorkflow;
