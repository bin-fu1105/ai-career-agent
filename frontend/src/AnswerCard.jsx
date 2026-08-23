import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

function answerKind(toolCalls) {
  const names = (toolCalls || []).map((call) => call.name);

  if (names.includes("analyze_skill_gap")) {
    return {
      eyebrow: "Skill gap",
      title: "What to learn next",
      className: "answer-card is-skill",
    };
  }

  if (names.length === 0) {
    return {
      eyebrow: "Interview advice",
      title: "How to prepare",
      className: "answer-card is-advice",
    };
  }

  return {
    eyebrow: "Career answer",
    title: "What the agent found",
    className: "answer-card is-jobs",
  };
}

function AnswerCard({ answer, toolCalls }) {
  if (!answer) {
    return null;
  }

  const kind = answerKind(toolCalls);

  return (
    <article className={kind.className}>
      <p className="answer-card-eyebrow">{kind.eyebrow}</p>
      <h2>{kind.title}</h2>
      <div className="answer">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{answer}</ReactMarkdown>
      </div>
    </article>
  );
}

export default AnswerCard;
