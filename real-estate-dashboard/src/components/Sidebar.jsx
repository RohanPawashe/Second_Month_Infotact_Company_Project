import { useState } from 'react'

function Sidebar() {
  const [propertyType, setPropertyType] = useState('All')
  const [location, setLocation] = useState('All')
  const [priceRange, setPriceRange] = useState('All')

  const handleApplyFilters = () => {
    alert(
      `Filters Applied!\nProperty: ${propertyType}\nLocation: ${location}\nPrice: ${priceRange}`
    )
  }

  const selectStyle =
    "w-full p-2 mb-4 rounded bg-white text-black border border-gray-300 cursor-pointer"

  return (
    <aside className="w-64 min-h-screen bg-gray-800 text-white p-5">
      <h2 className="text-2xl font-bold mb-6">
        Real Estate
      </h2>

      <nav className="mb-8">
        <ul className="space-y-3">
          <li>
            <a href="#dashboard" className="block p-3 rounded-lg bg-blue-600">
              Dashboard
            </a>
          </li>
          <li>
            <a href="#properties" className="block p-3 rounded-lg hover:bg-gray-700">
              Properties
            </a>
          </li>
          <li>
            <a href="#analytics" className="block p-3 rounded-lg hover:bg-gray-700">
              Analytics
            </a>
          </li>
          <li>
            <a href="#reports" className="block p-3 rounded-lg hover:bg-gray-700">
              Reports
            </a>
          </li>
        </ul>
      </nav>

      <div className="border-t border-gray-600 pt-5">
        <h3 className="text-lg font-bold mb-4">
          Property Filters
        </h3>

        <label className="block mb-2">Property Type</label>
        <select
          className={selectStyle}
          value={propertyType}
          onChange={(e) => setPropertyType(e.target.value)}
        >
          <option value="All">All</option>
          <option value="Apartment">Apartment</option>
          <option value="House">House</option>
          <option value="Villa">Villa</option>
        </select>

        <label className="block mb-2">Location</label>
        <select
          className={selectStyle}
          value={location}
          onChange={(e) => setLocation(e.target.value)}
        >
          <option value="All">All</option>
          <option value="Hyderabad">Hyderabad</option>
          <option value="Bangalore">Bangalore</option>
          <option value="Chennai">Chennai</option>
        </select>

        <label className="block mb-2">Price Range</label>
        <select
          className={selectStyle}
          value={priceRange}
          onChange={(e) => setPriceRange(e.target.value)}
        >
          <option value="All">All</option>
          <option value="Below ₹50 Lakhs">Below ₹50 Lakhs</option>
          <option value="₹50–100 Lakhs">₹50–100 Lakhs</option>
          <option value="Above ₹100 Lakhs">Above ₹100 Lakhs</option>
        </select>

        <button
          onClick={handleApplyFilters}
          className="w-full bg-blue-600 hover:bg-blue-700 p-3 rounded-lg font-semibold"
        >
          Apply Filters
        </button>
      </div>
    </aside>
  )
}

export default Sidebar