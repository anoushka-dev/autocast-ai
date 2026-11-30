export default function InsightCard({ insight }) {
  const sevClass =
    insight.severity === 'critical'
      ? 'severity-critical'
      : insight.severity === 'warning'
      ? 'severity-warning'
      : 'severity-info'
  return (
    <div className={`insight-card ${sevClass}`}>
      <div className="insight-type">{insight.type}</div>
      <div className="insight-title">{insight.title}</div>
      <div className="insight-body">{insight.body}</div>
    </div>
  )
}