import {
  LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid
} from 'recharts'
import { api } from '../api'
import { useFetch } from '../hooks/useFetch'
import KpiCard from '../components/KpiCard'
import ErrorBox from '../components/ErrorBox'

// const COLORS = ['#6366f1', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#06b6d4', '#ec4899', '#84cc16']

export default function GlobalOverview() {
  const { data: summary, error: e1 } = useFetch(
    () => api.dashboardSummary()
  )
  const { data: trend, loading: trendLoading, error: e2 } = useFetch(() => api.trends(), [])
  const { data: countries } = useFetch(() => api.countries(), [])


  return (
    <div className="page">
      <h1>Global Overview</h1>
      <p className="subtle">
        Global car registration market at a glance, based on the Ember Monthly EV Sales dataset.
      </p>

      <ErrorBox error={e1 || e2} />

      <section className="kpi-grid">
        <KpiCard
          label="Total registrations"
          value={summary ? summary.total_registrations.toLocaleString() : '—'}
        />
        <KpiCard label="Countries" value={summary?.country_count ?? '—'} />
        <KpiCard label="Drivetrains" value={summary?.drivetrain_count ?? '—'} />
        <KpiCard
          label="Latest observation"
          value={summary?.latest_observation ?? '—'}
          hint={`Since ${summary?.earliest_observation ?? '—'}`}
        />
        <KpiCard
          label="Model"
          value={summary?.model_version ?? '—'}
          hint={`Test WAPE ${summary ? (summary.test_WAPE * 100).toFixed(2) + '%' : '—'}`}
        />
      </section>

      <section className="card">
        <h2>Global Monthly Registrations</h2>
        {/* {l1 && <div className="loading">Loading dashboard summary...</div>} */}
        {trendLoading && (
          <div className="loading">Loading monthly registrations...</div>
        )}
        {trend && trend.length > 0 && (
          <ResponsiveContainer width="100%" height={320}>
            <LineChart data={trend}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
              <XAxis
                dataKey="date"
                tickFormatter={(d) => d.slice(0, 7)}
                tick={{ fontSize: 11 }}
              />
              <YAxis
                tickFormatter={(v) =>
                  v >= 1e6 ? `${(v / 1e6).toFixed(1)}M` : `${(v / 1e3).toFixed(0)}K`
                }
                tick={{ fontSize: 11 }}
              />
              <Tooltip
                formatter={(v) => v.toLocaleString()}
                labelFormatter={(d) => d}
              />
              <Line
                type="monotone"
                dataKey="registrations"
                stroke="#6366f1"
                strokeWidth={2}
                dot={false}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </section>

      <section className="card">
        <h2>Country Coverage</h2>
        {countries && (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ISO3</th>
                  <th>Country</th>
                  <th>Continent</th>
                  <th>First observation</th>
                  <th>Latest observation</th>
                </tr>
              </thead>
              <tbody>
                {countries.map((c) => (
                  <tr key={c.iso3}>
                    <td>{c.iso3}</td>
                    <td>{c.area}</td>
                    <td>{c.continent ?? '—'}</td>
                    <td>{c.first_date}</td>
                    <td>{c.last_date}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}