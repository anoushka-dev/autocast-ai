import axios from 'axios'

const client = axios.create({
  baseURL: '/api',
  timeout: 20000,
})

// Normalize errors into a predictable shape for UI consumption
client.interceptors.response.use(
  (res) => res,
  (err) => {
    const msg =
      err.response?.data?.error ||
      err.message ||
      'Unknown API error'
    return Promise.reject(new Error(msg))
  }
)

export const api = {
  // --- core ---
  health: () => client.get('/health').then((r) => r.data),
  dashboardSummary: () =>
    client.get('/dashboard/summary').then((r) => r.data),
  dataQuality: () => client.get('/data/quality').then((r) => r.data),

  // --- markets ---
  countries: () => client.get('/markets/countries').then((r) => r.data),
  drivetrains: () => client.get('/markets/drivetrains').then((r) => r.data),
  trends: (iso3, drivetrain) => {
    const params = {}
    if (iso3) params.iso3 = iso3
    if (drivetrain) params.drivetrain = drivetrain
    return client.get('/markets/trends', { params }).then((r) => r.data)
  },
  comparison: (iso3List) => {
    const params = new URLSearchParams()
    iso3List.forEach((c) => params.append('iso3', c))
    return client.get('/markets/comparison', { params }).then((r) => r.data)
  },

  // --- forecast ---
  forecastModels: () =>
    client.get('/forecast/models').then((r) => r.data),
  forecastMetrics: () =>
    client.get('/forecast/metrics').then((r) => r.data),
  forecastGenerate: (payload) =>
    client.post('/forecast/generate', payload).then((r) => r.data),
  forecastHistory: (iso3, drivetrain) =>
    client
      .get('/forecast/history', { params: { iso3, drivetrain } })
      .then((r) => r.data),

  // --- insights ---
  insights: (iso3, drivetrain) =>
    client.get('/insights', { params: { iso3, drivetrain } }).then((r) => r.data),

  // --- inventory ---
  inventoryList: () => client.get('/inventory').then((r) => r.data),
  inventoryRecommend: (payload) =>
    client.post('/inventory/recommend', payload).then((r) => r.data),
}