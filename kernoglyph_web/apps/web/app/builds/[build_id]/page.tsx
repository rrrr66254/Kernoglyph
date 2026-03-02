'use client'
import { useEffect, useState } from 'react'

export default function BuildPage({ params }: { params: { build_id: string } }) {
  const [events, setEvents] = useState<any[]>([])
  useEffect(() => {
    const es = new EventSource(`http://localhost:8001/api/builds/${params.build_id}/events`)
    const names = ['agent_snapshot','agent_status_update','message','fix_request','meeting_update','artifact_created','build_log','build_status']
    names.forEach(n => es.addEventListener(n, (e:any)=>setEvents(v=>[...v, {type:n, data: JSON.parse(e.data)}])))
    return () => es.close()
  }, [params.build_id])
  return <main><h1>Build Dashboard {params.build_id}</h1><h2>Meeting Room</h2><pre>{JSON.stringify(events.filter(e=>e.type==='meeting_update').map(e=>e.data), null, 2)}</pre><h2>Live Event Log</h2><pre>{JSON.stringify(events, null, 2)}</pre></main>
}
