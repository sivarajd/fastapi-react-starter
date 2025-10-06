function App() {
  return (
    <div style={{ padding: '20px', fontFamily: 'Arial, sans-serif' }}>
      <h1>FastAPI + React Starter</h1>
      <p>A minimal starter app showing a FastAPI backend and React frontend.</p>
      <div style={{ marginTop: '20px' }}>
        <h2>Example:</h2>
        <ul>
          <li>GET / - API root</li>
          <li>GET /health - health check</li>
        </ul>
      </div>
    </div>
  )
}

export default App