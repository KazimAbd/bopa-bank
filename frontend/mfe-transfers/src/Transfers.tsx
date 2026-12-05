import { FormEvent, useEffect, useState } from 'react'

type Transfer = { id: string; fromIban: string; toIban: string; amount: number; status: string; reason?: string }

export default function Transfers() {
  const [from, setFrom] = useState('AZ01BANK0000000000000001')
  const [to, setTo] = useState('AZ01BANK0000000000000002')
  const [amount, setAmount] = useState('50')
  const [list, setList] = useState<Transfer[]>([])
  const load = () => fetch('/api/transfers').then((r) => r.json()).then(setList).catch(() => {})
  useEffect(() => {
    load()
    const id = setInterval(load, 2000)
    return () => clearInterval(id)
  }, [])
  const send = async (e: FormEvent) => {
    e.preventDefault()
    await fetch('/api/transfers', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ fromIban: from, toIban: to, amount: Number(amount) }),
    })
    load()
  }
  const color: Record<string, string> = { COMPLETED: '#1a8f4a', FAILED: '#c33', PENDING: '#c80' }
  return (
    <section style={card}>
      <h2>💸 Köçürmə</h2>
      <form onSubmit={send} style={{ display: 'grid', gap: 8 }}>
        <input value={from} onChange={(e) => setFrom(e.target.value)} placeholder="Haradan (IBAN)" />
        <input value={to} onChange={(e) => setTo(e.target.value)} placeholder="Haraya (IBAN)" />
        <input value={amount} onChange={(e) => setAmount(e.target.value)} type="number" min="0.01" step="0.01" />
        <button style={btn}>Göndər</button>
      </form>
      <h3>Son köçürmələr</h3>
      {list.map((t) => (
        <div key={t.id} style={{ fontSize: 13, padding: '6px 0', borderBottom: '1px solid #eee' }}>
          {t.fromIban.slice(-4)} → {t.toIban.slice(-4)} · {Number(t.amount).toFixed(2)} ·{' '}
          <b style={{ color: color[t.status] }}>{t.status}</b> {t.reason ?? ''}
        </div>
      ))}
    </section>
  )
}

const card = { background: '#fff', borderRadius: 16, padding: 20, boxShadow: '0 4px 20px #0001' }
const btn = { background: '#1b4dff', color: '#fff', border: 0, borderRadius: 10, padding: 10, fontWeight: 700 }
