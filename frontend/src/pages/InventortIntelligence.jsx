import {  useState } from 'react'
import { api } from '../api'
import { useFetch } from '../hooks/useFetch'
import Select from '../components/Select'
import ErrorBox from '../components/ErrorBox'
import KpiCard from '../components/KpiCard'

export default function InventoryIntelligence() {
  const { data: countries } = useFetch(() => api.countries(), [])
  const { data: drivetrains } = useFetch(() => api.drivetrains(), [])
  const {
    data: invList,
    loading: inventoryLoading,
    error: inventoryError,
    } = useFetch(() => api.inventoryList(), [])

    const [selectedIso3, setSelectedIso3] = useState('')
    const [selectedDrivetrain, setSelectedDrivetrain] = useState('')
    const [coverage, setCoverage] = useState(3)

    const iso3 = selectedIso3 || countries?.[0]?.iso3 || ''
    const drivetrain = selectedDrivetrain || drivetrains?.[0] || ''

  const ready = iso3 && drivetrain
const {
  data: rec,
  loading: recommendationLoading,
  error,
} = useFetch(
  () => api.inventoryRecommend({
    iso3,
    drivetrain,
    coverage_months: coverage,
  }),
  [iso3, drivetrain, coverage],
  { skip: !ready }
)

  return (
    <div className="page">
      <h1>Inventory Intelligence</h1>
      <p className="subtle">
        {invList?.disclaimer ||
          'Synthetic demo inventory — not real dealer stock. Demonstrates how forecasts can feed reorder logic.'}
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
          label="Coverage window"
          value={coverage}
          onChange={(v) => setCoverage(Number(v))}
          options={[
            { value: 3, label: '3 months' },
            { value: 6, label: '6 months' },
          ]}
        />
      </section>

      <ErrorBox error={error || inventoryError} />

        {recommendationLoading && (
        <div className="loading">
            Calculating inventory recommendations...
        </div>
        )}

        {inventoryLoading && (
        <div className="loading">
            Loading inventory records...
        </div>
        )}

      {rec && (
        <>
          <section className="kpi-grid">
            <KpiCard label="Current stock" value={rec.current_stock.toLocaleString()} />
            <KpiCard
              label="Avg monthly demand"
              value={rec.avg_monthly_demand.toLocaleString()}
            />
            <KpiCard
              label="Months of coverage"
              value={rec.months_of_coverage.toFixed(2)}
              hint={`Lead time ${rec.lead_time_days}d`}
            />
            <KpiCard
              label="Forecast demand"
              value={rec.forecast_demand_next_window.toLocaleString()}
              hint={`${coverage}-month window`}
            />
            <KpiCard
              label="Recommended reorder"
              value={rec.recommended_reorder_qty.toLocaleString()}
            />
          </section>

          {Array.isArray(rec.alerts) && rec.alerts.length > 0 && (
        <section className="card">
            <h2>Alerts</h2>
            <ul className="alerts">
            {rec.alerts.map((a, i) => (
                <li key={i} className={`alert-${a.severity}`}>
                <strong>{a.type}:</strong> {a.message}
                </li>
            ))}
            </ul>
        </section>
        )}

          <p className="disclaimer">{rec.disclaimer}</p>
        </>
      )}

      <section className="card">
        <h2>All Demo Inventory Records</h2>
        {invList?.items && (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ISO3</th>
                  <th>Drivetrain</th>
                  <th>Current stock</th>
                </tr>
              </thead>
              <tbody>
                {invList.items.map((r, i) => (
                  <tr key={i}>
                    <td>{r.iso3}</td>
                    <td>{r.drivetrain}</td>
                    <td>{r.current_stock.toLocaleString()}</td>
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