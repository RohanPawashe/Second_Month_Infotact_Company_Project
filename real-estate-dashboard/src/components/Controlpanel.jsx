import { useState } from 'react'

function ControlPanel() {
  const [view, setView] = useState('Overview')
  const [sortBy, setSortBy] = useState('Price')
  const [display, setDisplay] = useState('Grid')
  const [appliedFilters, setAppliedFilters] = useState(null)

  const handleApply = () => {
    setAppliedFilters({ view, sortBy, display })
  }

  const handleReset = () => {
    setView('Overview')
    setSortBy('Price')
    setDisplay('Grid')
    setAppliedFilters(null)
  }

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

      <div className="flex flex-wrap gap-3 mt-5">
        <button
          onClick={handleApply}
          className="bg-blue-600 text-white px-5 py-2 rounded hover:bg-blue-700"
        >
          Apply Filters
        </button>

        <button
          onClick={handleReset}
          className="bg-gray-200 text-gray-800 px-5 py-2 rounded hover:bg-gray-300"
        >
          Reset Filters
        </button>
      </div>

      {appliedFilters && (
        <p className="mt-4 text-gray-600">
          Applied: {appliedFilters.view} | Sort: {appliedFilters.sortBy} |
          Display: {appliedFilters.display}
        </p>
      )}
    </div>
  )
}

export default ControlPanel