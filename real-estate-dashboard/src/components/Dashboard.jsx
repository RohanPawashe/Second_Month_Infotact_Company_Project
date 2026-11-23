import Controlpanel from './Controlpanel'
function Dashboard() {
  return (
    <main className="flex-1 bg-gray-100 p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">
        Dashboard Overview
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm">
            Total Properties
          </h3>
          <p className="text-3xl font-bold text-blue-600 mt-2">
            1,250
          </p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm">
            Average Property Price
          </h3>
          <p className="text-3xl font-bold text-green-600 mt-2">
            ₹75 Lakhs
          </p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-gray-500 text-sm">
            Available Properties
          </h3>
          <p className="text-3xl font-bold text-purple-600 mt-2">
            850
          </p>
        </div>

      </div>

      <Controlpanel/>
      
    </main>
  )
}

export default Dashboard