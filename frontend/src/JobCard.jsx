function formatSalary(job) {
  if (job.salary_min == null && job.salary_max == null) {
    return null;
  }

  const format = (value) =>
    new Intl.NumberFormat("en-GB", {
      style: "currency",
      currency: "GBP",
      maximumFractionDigits: 0,
    }).format(value);

  if (job.salary_min != null && job.salary_max != null) {
    return `${format(job.salary_min)} – ${format(job.salary_max)}`;
  }

  if (job.salary_min != null) {
    return `From ${format(job.salary_min)}`;
  }

  return `Up to ${format(job.salary_max)}`;
}

function JobCard({ job }) {
  const salary = formatSalary(job);

  return (
    <article className="job-card">
      <p className="job-card-source">Live listing · Adzuna</p>
      <h3 className="job-card-title">{job.job || "Untitled role"}</h3>
      {job.company && <p className="job-card-company">{job.company}</p>}
      <div className="job-card-meta">
        {job.location && <p className="job-card-location">{job.location}</p>}
        {salary && <p className="job-card-salary">{salary}</p>}
      </div>
      {job.url && (
        <a
          className="job-card-link"
          href={job.url}
          target="_blank"
          rel="noopener noreferrer"
        >
          View listing
        </a>
      )}
    </article>
  );
}

export default JobCard;
