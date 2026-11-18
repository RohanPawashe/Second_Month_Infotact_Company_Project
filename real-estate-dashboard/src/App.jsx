import Header from './components/Header'
import Sidebar from './components/Sidebar'
import Dashboard from './components/Dashboard'

function App() {
  return (
    <div className="min-h-screen flex">
      <Sidebar />

      <div className="flex-1">
        <Header />
        <Dashboard />
      </div>
    </div>
  )
}

export default App