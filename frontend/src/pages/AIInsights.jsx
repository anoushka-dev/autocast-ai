import { useState } from 'react'
import { api } from '../api'
import { useFetch } from '../hooks/useFetch'
import Select from '../components/Select'
import ErrorBox from '../components/ErrorBox'
import InsightCard from '../components/InsightCard'

export default function AIInsights() {
  const { data: countries } = useFetch(() => api.countries(), [])
  const { data: drivetrains } = useFetch(() => api.drivetrains(), [])

    const [selectedIso3, setSelectedIso3] = useState('')
    const [selectedDrivetrain, setSelectedDrivetrain] = useState('')

    const iso3 = selectedIso3 || countries?.[0]?.iso3 || ''
    const drivetrain = selectedDrivetrain || drivetrains?.[0] || ''

  const ready = iso3 && drivetrain
  const { data, loading, error } = useFetch(
    () => api.insights(iso3, drivetrain),
    [iso3, drivetrain],
    { skip: !ready }
  )

  return (
    <div className="page">
      <h1>AI Insights</h1>
      <p className="subtle">
        Deterministic, rule-based insights derived from the historical series and its forecast. No LLM.
      </p>

      <section className="filters">
        <Select
        label="Country"
        value={iso3}
        onChange={setSelectedIso3}
        options={(countries || []).map((c) => ({
            value: c.iso3,
            label: `${c.area} (${c.iso3})`,
        }))}
        />

        <Select
        label="Drivetrain"
        value={drivetrain}
        onChange={setSelectedDrivetrain}
        options={drivetrains || []}
        />
      </section>

      <ErrorBox error={error} />

      {loading && <div className="loading">Analyzing historical trends and generating insights...</div>}

      {data && (
        <div className="insights-grid">
          {data.insights.map((ins, i) => (
            <InsightCard key={i} insight={ins} />
          ))}
          {data.insights.length === 0 && (
            <div className="empty-state">
                No insights available for this series.
            </div>
            )}
        </div>
      )}
    </div>
  )
}