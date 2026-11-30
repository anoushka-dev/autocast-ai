import { Routes, Route, Navigate } from 'react-router-dom'
import Layout from '../src/components/Layout'
import GlobalOverview from '../src/pages/GlobalOverview'
import DemandForecasting from '../src/pages/DemandForecasting'
import MarketIntelligence from '../src/pages/MarketIntelligence'
import AIInsights from '../src/pages/AIInsights'
import InventoryIntelligence from '../src/pages/InventortIntelligence'
import DataExplorer from '../src/pages/DataExplorer'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Navigate to="/overview" replace />} />
        <Route path="/overview" element={<GlobalOverview />} />
        <Route path="/forecast" element={<DemandForecasting />} />
        <Route path="/markets" element={<MarketIntelligence />} />
        <Route path="/insights" element={<AIInsights />} />
        <Route path="/inventory" element={<InventoryIntelligence />} />
        <Route path="/data" element={<DataExplorer />} />
      </Route>
    </Routes>
  )
}