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
  { value: 'all', label: 'All 12 Months (Full Trend)' },
  { value: '1', label: '1 Month Ahead' },
  { value: '2', label: '2 Months Ahead' },
  { value: '3', label: '3 Months Ahead' },
  { value: '4', label: '4 Months Ahead' },
  { value: '5', label: '5 Months Ahead' },
  { value: '6', label: '6 Months Ahead' },
  { value: '7', label: '7 Months Ahead' },
  { value: '8', label: '8 Months Ahead' },
  { value: '9', label: '9 Months Ahead' },
  { value: '10', label: '10 Months Ahead' },
  { value: '11', label: '11 Months Ahead' },
  { value: '12', label: '12 Months Ahead' },
]


export default function DemandForecasting() {
  const { data: countries } = useFetch(() => api.countries(), [])
  const { data: drivetrains } = useFetch(() => api.drivetrains(), [])
  const { data: metrics } = useFetch(() => api.forecastMetrics(), [])

    const [selectedIso3, setSelectedIso3] = useState('')
    const [selectedDrivetrain, setSelectedDrivetrain] = useState('')
    const [horizonSelection, setHorizonSelection] = useState('4')
      const [shock, setShock] = useState(0) // 0 means no shock

    const iso3 = selectedIso3 || countries?.[0]?.iso3 || ''
    const drivetrain = selectedDrivetrain || drivetrains?.[0] || ''

  const ready = iso3 && drivetrain
  const apiHorizons = horizonSelection === 'all' 
    ? [1,2,3,4,5,6,7,8,9,10,11,12] 
    : [Number(horizonSelection)]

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
        horizons: apiHorizons,
        shock_pct: shock,
      }),
    [iso3, drivetrain, horizonSelection, shock],
    { skip: !ready }
  )


const merged = []
  if (history) {
    history.slice(-48).forEach((h) =>
      merged.push({ date: h.date.slice(0, 7), actual: h.registrations })
    )
  }
  if (forecast) {
    forecast.horizons.forEach((h) =>
      merged.push({ date: h.target_month, predicted: h.prediction })
    )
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
          label="Forecast Target"
          value={horizonSelection}
          onChange={setHorizonSelection}
          options={HORIZON_OPTIONS}
        />
                {/* NEW: What-If Slider */}
        <div className="field">
          <label>What-If Scenario (Next Month Shock)</label>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <input 
              type="range" 
              min="-50" 
              max="50" 
              step="5" 
              value={shock} 
              onChange={(e) => setShock(Number(e.target.value))}
              style={{ flex: 1 }}
            />
            <span style={{ fontWeight: 'bold', minWidth: '40px' }}>
              {shock > 0 ? `+${shock}%` : `${shock}%`}
            </span>
          </div>
        </div>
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

      {shock !== 0 && (
        <div style={{ padding: '10px', background: '#fffbeb', border: '1px solid #fde68a', borderRadius: '6px', marginBottom: '16px', fontSize: '13px' }}>
          <strong>⚠️ Scenario Active:</strong> Assuming the latest actual data was <strong>{shock > 0 ? 'higher' : 'lower'} by {Math.abs(shock)}%</strong> to simulate a market shock.
        </div>
      )}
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
          <h2>{horizonSelection === 'all' 
              ? "12-Month Forecast Breakdown" 
              : `Forecast for ${horizonSelection} Month(s) Ahead`}</h2>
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