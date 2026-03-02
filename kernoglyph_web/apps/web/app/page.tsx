'use client'
import { useState } from 'react'

export default function Home() {
  const [req, setReq] = useState('Build a Next.js dashboard with auth')
  const [id, setId] = useState('')
  const submit = async () => {
    const res = await fetch('http://localhost:8001/api/builds', {method:'POST', headers:{'content-type':'application/json'}, body: JSON.stringify({user_request:req, mode:'auto', deploy:'none'})})
    const data = await res.json(); setId(data.build_id)
    if (data.build_id) window.location.href = `/builds/${data.build_id}`
  }
  return <main><h1>Kernoglyph Build Request</h1><textarea value={req} onChange={e=>setReq(e.target.value)} /><button onClick={submit}>Submit</button><div>{id}</div></main>
}
