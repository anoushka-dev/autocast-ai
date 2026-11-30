import { useState } from 'react'
import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer,
  CartesianGrid, ReferenceLine, Legend,
} from 'recharts'
import { api } from '../api'
import { useFetch } from '../hooks/useFetch'
import Select from '../components/Select'
import ErrorBox from '../components/ErrorBox'
import KpiCard from '../components/KpiCard'

const HORIZON_OPTIONS = [
  { value: '4', label: '1, 3, 6, 12 months' },
  { value: '12', label: 'All 12 months' },
]

const HORIZON_SETS = {
  4: [1, 3, 6, 12],
  12: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
}

export default function DemandForecasting() {
  const { data: countries } = useFetch(() => api.countries(), [])
  const { data: drivetrains } = useFetch(() => api.drivetrains(), [])
  const { data: metrics } = useFetch(() => api.forecastMetrics(), [])

    const [selectedIso3, setSelectedIso3] = useState('')
    const [selectedDrivetrain, setSelectedDrivetrain] = useState('')
    const [horizonSet, setHorizonSet] = useState('4')

    const iso3 = selectedIso3 || countries?.[0]?.iso3 || ''
    const drivetrain = selectedDrivetrain || drivetrains?.[0] || ''

  const ready = iso3 && drivetrain

  const { data: history } = useFetch(
    () => api.forecastHistory(iso3, drivetrain),
    [iso3, drivetrain],
    { skip: !ready }
  )
  const { data: forecast, error: fErr } = useFetch(
    () =>
      api.forecastGenerate({
        iso3,
        drivetrain,
        horizons: HORIZON_SETS[horizonSet],
      }),
    [iso3, drivetrain, horizonSet],
    { skip: !ready }
  )


    const merged = []

    if (history) {
    history.slice(-48).forEach((h) => {
        merged.push({
        date: h.date.slice(0, 7),
        actual: h.registrations,
        predicted: null,
        })
    })
    }

    if (forecast && merged.length > 0) {
    // Connect forecast line to the last actual observation.
    const lastActual = merged[merged.length - 1]

    lastActual.predicted = lastActual.actual

    forecast.horizons.forEach((h) => {
        merged.push({
        date: h.target_month,
        actual: null,
        predicted: h.prediction,
        })
    })
    }

    const origin = forecast?.origin_date?.slice(0, 7)


  return (
    <div className="page">
      <h1>Demand Forecasting</h1>
      <p className="subtle">
        Country × drivetrain registrations forecast, using {metrics?.model_version ?? '…'} ({metrics?.algorithm ?? '…'}).
      </p>

      <section className="filters">
        <Select
          label="Country"
          value={iso3}
          onChange={setSelectedIso3}
          options={(countries || []).map((c) => ({ value: c.iso3, label: `${c.area} (${c.iso3})` }))}
        />
        <Select
          label="Drivetrain"
          value={drivetrain}
          onChange={setSelectedDrivetrain}
          options={drivetrains || []}
        />
        <Select
          label="Horizons"
          value={horizonSet}
          onChange={setHorizonSet}
          options={HORIZON_OPTIONS}
        />
      </section>

      <ErrorBox error={fErr} />

      <section className="kpi-grid">
        <KpiCard
          label="Origin date"
          value={forecast?.origin_date ?? '—'}
          hint="Last actual observation"
        />
        <KpiCard
          label="Validation WAPE"
          value={metrics ? `${(metrics.validation.WAPE * 100).toFixed(2)}%` : '—'}
        />
        <KpiCard
          label="Test WAPE"
          value={metrics ? `${(metrics.test.WAPE * 100).toFixed(2)}%` : '—'}
          hint="Held-out origin"
        />
      </section>

      <section className="card">
        <h2>Actual vs Predicted</h2>
        {merged.length > 0 ? (
          <ResponsiveContainer width="100%" height={360}>
            <LineChart data={merged}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
              <XAxis dataKey="date" tick={{ fontSize: 10 }} interval="preserveStartEnd" />
              <YAxis
                tickFormatter={(v) =>
                  v >= 1e6 ? `${(v / 1e6).toFixed(1)}M` : `${(v / 1e3).toFixed(0)}K`
                }
                tick={{ fontSize: 11 }}
              />
              <Tooltip formatter={(v) => (v != null ? v.toLocaleString() : '—')} />
              <Legend />
              <Line
                type="monotone"
                dataKey="actual"
                stroke="#6366f1"
                strokeWidth={2}
                dot={false}
                name="Actual"
                connectNulls
              />
              <Line
                type="monotone"
                dataKey="predicted"
                stroke="#ef4444"
                strokeWidth={2}
                strokeDasharray="5 5"
                dot={{ r: 3 }}
                name="Predicted"
                connectNulls
              />
              {origin && (
                <ReferenceLine x={origin} stroke="#999" strokeDasharray="3 3" label="Origin" />
              )}
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <div className="loading">Select a country and drivetrain…</div>
        )}
      </section>

      {forecast && (
        <section className="card">
          <h2>Forecast Values</h2>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Horizon (months)</th>
                  <th>Target month</th>
                  <th>Predicted registrations</th>
                </tr>
              </thead>
              <tbody>
                {forecast.horizons.map((h) => (
                  <tr key={h.horizon}>
                    <td>+{h.horizon}</td>
                    <td>{h.target_month}</td>
                    <td>{h.prediction.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="disclaimer">
            Predictions are model outputs, not guaranteed demand. Model version: {forecast.model_version}.
          </p>
        </section>
      )}
    </div>
  )
}