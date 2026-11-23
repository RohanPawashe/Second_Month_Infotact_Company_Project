import { useState } from 'react'

function ControlPanel() {
  const [view, setView] = useState('Overview')
  const [sortBy, setSortBy] = useState('Price')
  const [display, setDisplay] = useState('Grid')

  return (
    <div className="bg-white p-6 rounded-lg shadow mt-6">
      <h2 className="text-xl font-bold text-gray-800 mb-4">
        Dashboard Control Panel
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">

        <div>
          <label className="block mb-2 font-medium">View</label>
          <select
            className="w-full p-2 border rounded text-gray-800"
            value={view}
            onChange={(e) => setView(e.target.value)}
          >
            <option>Overview</option>
            <option>Properties</option>
            <option>Analytics</option>
          </select>
        </div>

        <div>
          <label className="block mb-2 font-medium">Sort By</label>
          <select
            className="w-full p-2 border rounded text-gray-800"
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
          >
            <option>Price</option>
            <option>Location</option>
            <option>Property Type</option>
          </select>
        </div>

        <div>
          <label className="block mb-2 font-medium">Display</label>
          <select
            className="w-full p-2 border rounded text-gray-800"
            value={display}
            onChange={(e) => setDisplay(e.target.value)}
          >
            <option>Grid</option>
            <option>List</option>
          </select>
        </div>

      </div>

      <p className="mt-4 text-gray-600">
        Selected: {view} | Sort: {sortBy} | Display: {display}
      </p>
    </div>
  )
}

export default ControlPanel