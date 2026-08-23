function ExamplePrompts({ examples, onSelect, disabled }) {
  return (
    <div className="example-prompts">
      <p className="example-prompts-label">Try an example</p>
      <div className="example-prompt-list">
        {examples.map((example) => (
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
