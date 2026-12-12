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

      <VisitorBarChart/>

      <VisitorLineChart/>
      
      <Controlpanel/>

    </main>
  )
}

export default Dashboard