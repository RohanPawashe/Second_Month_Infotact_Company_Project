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

  const selectStyle =
    'w-full p-3 border border-gray-300 rounded-lg bg-gray-50 text-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-500'

  return (
    <div className="bg-white p-5 md:p-6 rounded-xl shadow-md mt-6 border border-gray-100">
      <div className="mb-6">
        <h2 className="text-xl font-bold text-gray-800">
          Dashboard Control Panel
        </h2>
        <p className="text-sm text-gray-500 mt-1">
          Customize your dashboard view and display preferences.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div>
          <label className="block mb-2 text-sm font-semibold text-gray-700">
            Select View
          </label>
          <select
            className={selectStyle}
            value={view}
            onChange={(e) => setView(e.target.value)}
          >
            <option>Overview</option>
            <option>Properties</option>
            <option>Analytics</option>
          </select>
        </div>

        <div>
          <label className="block mb-2 text-sm font-semibold text-gray-700">
            Sort Data By
          </label>
          <select
            className={selectStyle}
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
          >
            <option>Price</option>
            <option>Location</option>
            <option>Property Type</option>
          </select>
        </div>

        <div>
          <label className="block mb-2 text-sm font-semibold text-gray-700">
            Display Style
          </label>
          <select
            className={selectStyle}
            value={display}
            onChange={(e) => setDisplay(e.target.value)}
          >
            <option>Grid</option>
            <option>List</option>
          </select>
        </div>
      </div>

      <div className="flex flex-wrap gap-3 mt-6">
        <button
          onClick={handleApply}
          className="bg-blue-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-blue-700 transition-colors"
        >
          Apply Settings
        </button>

        <button
          onClick={handleReset}
          className="bg-gray-100 text-gray-700 px-6 py-3 rounded-lg font-medium hover:bg-gray-200 transition-colors"
        >
          Reset Settings
        </button>
      </div>

      <div className="mt-6 p-4 rounded-lg bg-blue-50 border border-blue-100">
        <h3 className="font-semibold text-gray-800 mb-2">
          Current Dashboard Settings
        </h3>

        <p className="text-sm text-gray-600">
          View: {view} | Sort By: {sortBy} | Display: {display}
        </p>

        {appliedFilters && (
          <p className="text-sm text-green-700 font-medium mt-2">
            Settings applied successfully!
          </p>
        )}
      </div>
    </div>
  )
}

export default ControlPanel