function Sidebar() {
  return (
    <aside className="w-64 min-h-screen bg-gray-800 text-white p-5">
      <h2 className="text-2xl font-bold mb-8">
        Real Estate
      </h2>

      <nav>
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
    </aside>
  )
}

export default Sidebar