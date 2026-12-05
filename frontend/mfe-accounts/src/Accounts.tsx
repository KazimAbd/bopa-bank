import { useEffect, useState } from 'react'

type Account = { iban: string; owner: string; currency: string; balance: number }

export default function Accounts() {
  const [items, setItems] = useState<Account[]>([])
  const [err, setErr] = useState('')
  const load = () =>
    fetch('/api/accounts')
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then(setItems)
      .catch((e) => setErr('Hesablar yüklənmədi: ' + e))
  useEffect(() => {
    load()
    const id = setInterval(load, 3000)
    return () => clearInterval(id)
  }, [])
  return (
    <section style={card}>
      <h2>💳 Hesablarım</h2>
      {err && <p style={{ color: '#c33' }}>{err}</p>}
      {items.map((a) => (
        <div key={a.iban} style={row}>
          <div>
            <b>{a.owner}</b>
            <div style={{ fontSize: 12, color: '#667' }}>{a.iban}</div>
          </div>
          <div style={{ fontSize: 20, fontWeight: 700 }}>
            {Number(a.balance).toFixed(2)} {a.currency}
          </div>
        </div>
      ))}
    </section>
  )
}

const card = { background: '#fff', borderRadius: 16, padding: 20, boxShadow: '0 4px 20px #0001' }
const row = { display: 'flex', justifyContent: 'space-between', padding: '12px 0', borderBottom: '1px solid #eee' }
