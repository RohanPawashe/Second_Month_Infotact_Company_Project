import Controlpanel from './Controlpanel'
import GeopulseCards from './GeopulseCards'
function Dashboard() {
  return (
    <main className="flex-1 bg-gray-100 p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">
        Geopulse Dashboard Overview
      </h2>

      <GeopulseCards />
      
      <Controlpanel/>

    </main>
  )
}

export default Dashboard