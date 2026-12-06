import { Component, lazy, ReactNode, Suspense } from 'react'

const Accounts = lazy(() => import('accounts/Accounts'))
const Transfers = lazy(() => import('transfers/Transfers'))

/** Bir MFE düşsə, digərləri işləməyə davam edir. */
class Guard extends Component<{ name: string; children: ReactNode }, { failed: boolean }> {
  state = { failed: false }
  static getDerivedStateFromError() {
    return { failed: true }
  }
  render() {
    return this.state.failed ? <div style={{ padding: 20 }}>⚠️ {this.props.name} hazırda əlçatan deyil</div> : this.props.children
  }
}

export default function App() {
  return (
    <div>
      <header style={{ background: '#1b4dff', color: '#fff', padding: '16px 24px', fontSize: 22, fontWeight: 800 }}>
        🏦 Bopa Bank v2
      </header>
      <main style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit,minmax(320px,1fr))', gap: 20, padding: 24 }}>
        <Guard name="Hesablar">
          <Suspense fallback={<p>Yüklənir...</p>}>
            <Accounts />
          </Suspense>
        </Guard>
        <Guard name="Köçürmələr">
          <Suspense fallback={<p>Yüklənir...</p>}>
            <Transfers />
          </Suspense>
        </Guard>
      </main>
    </div>
  )
}
