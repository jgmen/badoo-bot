import { useState } from 'react'
import DemoApp from './DemoApp'
import { ConnectedApp } from './connected/ConnectedApp'
import './connected/connected.css'

export default function App() {
  const [connected, setConnected] = useState(false)
  return connected
    ? <ConnectedApp onDisconnect={() => setConnected(false)} />
    : <DemoApp onConnect={() => setConnected(true)} />
}
