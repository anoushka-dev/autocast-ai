import { api } from '../api'
import { useFetch } from '../hooks/useFetch'
import ErrorBox from '../components/ErrorBox'

export default function DataExplorer() {
  const { data, error } = useFetch(() => api.dataQuality(), [])

  return (
    <div className="page">
      <h1>Data Explorer</h1>
      <p className="subtle">
        Dataset provenance, coverage, and model metadata. Every number here is generated from the backend — nothing is hard-coded.
      </p>

      <ErrorBox error={error} />

      {data && (
        <>
          <section className="card">
            <h2>Source</h2>
            <p>{data.source}</p>
          </section>

          <section className="kpi-grid">
            <div className="kpi-card">
              <div className="kpi-label">Countries</div>
              <div className="kpi-value">{data.country_count}</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Drivetrains</div>
              <div className="kpi-value">{data.drivetrains.length}</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Model</div>
              <div className="kpi-value">{data.model_metadata.model_version}</div>
              <div className="kpi-hint">{data.model_metadata.algorithm}</div>
            </div>
          </section>

          <section className="card">
            <h2>Drivetrains</h2>
            <div className="chip-grid">
              {data.drivetrains.map((d) => (
                <span key={d} className="chip">
                  {d}
                </span>
              ))}
            </div>
          </section>

          <section className="card">
            <h2>Countries and Coverage</h2>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>ISO3</th>
                    <th>Country</th>
                    <th>First observation</th>
                    <th>Latest observation</th>
                  </tr>
                </thead>
                <tbody>
                  {data.countries.map((c) => (
                    <tr key={c.iso3}>
                      <td>{c.iso3}</td>
                      <td>{c.area}</td>
                      <td>{c.first_date}</td>
                      <td>{c.last_date}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <section className="card">
            <h2>Model Card</h2>
            <table>
              <tbody>
                <tr>
                  <th>Version</th>
                  <td>{data.model_metadata.model_version}</td>
                </tr>
                <tr>
                  <th>Algorithm</th>
                  <td>{data.model_metadata.algorithm}</td>
                </tr>
                <tr>
                  <th>Training cutoff</th>
                  <td>{data.model_metadata.training_cutoff}</td>
                </tr>
                <tr>
                  <th>Validation WAPE</th>
                  <td>{(data.model_metadata.validation_metrics.WAPE * 100).toFixed(2)}%</td>
                </tr>
                <tr>
                  <th>Test WAPE</th>
                  <td>{(data.model_metadata.test_metrics.WAPE * 100).toFixed(2)}%</td>
                </tr>
                <tr>
                  <th>Supported horizons</th>
                  <td>{data.model_metadata.supported_horizons.join(', ')}</td>
                </tr>
              </tbody>
            </table>
            <h3>Limitations</h3>
            <ul>
              {data.model_metadata.known_limitations.map((l, i) => (
                <li key={i}>{l}</li>
              ))}
            </ul>
          </section>
        </>
      )}
    </div>
  )
}