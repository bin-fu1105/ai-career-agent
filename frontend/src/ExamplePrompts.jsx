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

function ExamplePrompts({ onSelect, disabled }) {
  return (
    <div className="example-prompts">
      <p className="example-prompts-label">Try an example</p>
      <div className="example-prompt-list">
        {EXAMPLES.map((example) => (
          <button
            key={example.label}
            type="button"
            className="example-prompt"
            disabled={disabled}
            onClick={() => onSelect(example.text)}
          >
            {example.label}
          </button>
        ))}
      </div>
    </div>
  );
}

export default ExamplePrompts;
