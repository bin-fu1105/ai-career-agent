function Hero({ onAsk, onDemo }) {
  return (
    <section className="hero" aria-labelledby="hero-title">
      <p className="hero-kicker">Career copilot for AI engineers</p>
      <h1 id="hero-title">Find roles. Close the gap. Walk into the interview ready.</h1>
      <p className="hero-lead">
        Ask in plain language. The agent chooses tools — live job search or a
        deterministic skill-gap check — and never invents listings.
      </p>
      <div className="hero-actions">
        <button type="button" className="btn btn-primary" onClick={onAsk}>
          Ask the agent
        </button>
        <button type="button" className="btn btn-ghost" onClick={onDemo}>
          Try an example
        </button>
      </div>
    </section>
  );
}

export default Hero;
