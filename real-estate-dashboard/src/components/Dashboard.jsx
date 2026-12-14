import Controlpanel from './Controlpanel'
import GeopulseCards from './GeopulseCards'
import VisitorBarChart from './charts/VisitorBarChart'
import VisitorLineChart from './charts/VisitorLineChart'

function Dashboard() {
  return (
    <main className="flex-1 bg-gray-100 p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">
        Geopulse Dashboard Overview
      </h2>

      <GeopulseCards />

      <h2 className="text-xl font-bold text-gray-800 mt-8 mb-4">
        Visitor Analytics
      </h2>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <VisitorBarChart />
        <VisitorLineChart />
      </div>

      <Controlpanel />
    </main>
  )
}

export default Dashboard