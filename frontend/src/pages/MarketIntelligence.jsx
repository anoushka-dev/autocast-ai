import { useState } from 'react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid,
  LineChart, Line
} from 'recharts'
import { api } from '../api'
import { useFetch } from '../hooks/useFetch'
import Select from '../components/Select'
import ErrorBox from '../components/ErrorBox'

export default function MarketIntelligence() {
  const { data: countries } = useFetch(() => api.countries(), [])
  const { data: drivetrains } = useFetch(() => api.drivetrains(), [])
    const [selectedDrivetrain, setSelectedDrivetrain] = useState('')

    const drivetrain = selectedDrivetrain || drivetrains?.[0] || ''

    const [selectedCountries, setSelectedCountries] = useState(null)

    const selected =
    selectedCountries ??
    (countries?.length ? countries.slice(0, 5).map((c) => c.iso3) : [])

  const { data: comparison, loading: comparisonLoading, error: cErr } = useFetch(
    () => api.comparison(selected),
    [selected.join(',')],
    { skip: selected.length === 0 }
  )

  const { data: trendDE, error: tErr } = useFetch(
    () => api.trends(null, drivetrain),
    [drivetrain],
    { skip: !drivetrain }
  )

 const MAX_COUNTRIES = 8

const toggleCountry = (iso3) => {
  setSelectedCountries((prev) => {
    const current =
      prev ??
      (countries || []).slice(0, 5).map((c) => c.iso3)

    if (current.includes(iso3)) {
      return current.filter((c) => c !== iso3)
    }

    if (current.length >= 8) {
      return current
    }

    return [...current, iso3]
  })
}

  const topCountries = (countries || [])
    .slice()
    .sort((a, b) => a.area.localeCompare(b.area))

  return (
    <div className="page">
      <h1>Global Market Intelligence</h1>
      <p className="subtle">
        Compare countries, drivetrain trends, and market ranking.
      </p>

      <ErrorBox error={cErr || tErr} />

      <section className="card">
        <h2>Country Comparison</h2>
        <p className="subtle">Select one or more countries to compare total registrations.</p>
        <p className="subtle">Selected: {selected.length}/{MAX_COUNTRIES} countries</p>
        {comparisonLoading && (
        <div className="loading">Updating country comparison...</div>
        )}
        <div className="chip-grid">
          {topCountries.map((c) => (
            <button
              key={c.iso3}
              className={'chip' + (selected.includes(c.iso3) ? ' chip-active' : '')}
              onClick={() => toggleCountry(c.iso3)}
            >
              {c.area}
            </button>
          ))}
        </div>

        {comparison && comparison.length > 0 && (
          <ResponsiveContainer width="100%" height={320}>
            <BarChart data={comparison}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
              <XAxis dataKey="iso3" tick={{ fontSize: 11 }} />
              <YAxis
                tickFormatter={(v) =>
                  v >= 1e6 ? `${(v / 1e6).toFixed(1)}M` : `${(v / 1e3).toFixed(0)}K`
                }
                tick={{ fontSize: 11 }}
              />
              <Tooltip formatter={(v) => v.toLocaleString()} />
              <Bar dataKey="total_registrations" fill="#6366f1" />
            </BarChart>
          </ResponsiveContainer>
        )}
      </section>

      <section className="card">
        <h2>Drivetrain Trend</h2>
        <div className="filters">
          <Select
            label="Drivetrain"
            value={drivetrain}
            onChange={setSelectedDrivetrain}
            options={drivetrains || []}
          />
        </div>

        {trendDE && trendDE.length > 0 && (
          <ResponsiveContainer width="100%" height={320}>
            <LineChart data={trendDE}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
              <XAxis
                dataKey="date"
                tickFormatter={(d) => d.slice(0, 7)}
                tick={{ fontSize: 10 }}
              />
              <YAxis
                tickFormatter={(v) =>
                  v >= 1e6 ? `${(v / 1e6).toFixed(1)}M` : `${(v / 1e3).toFixed(0)}K`
                }
                tick={{ fontSize: 11 }}
              />
              <Tooltip formatter={(v) => v.toLocaleString()} />
              <Line
                type="monotone"
                dataKey="registrations"
                stroke="#10b981"
                strokeWidth={2}
                dot={false}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </section>
    </div>
  )
}