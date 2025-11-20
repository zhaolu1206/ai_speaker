import React,{useState,useEffect} from 'react'
import axios from 'axios'
export default function App(){
  const [cfg,setCfg] = useState(null)
  useEffect(()=>{ axios.get((import.meta.env.VITE_API_BASE||'http://localhost:8000') + '/config').then(r=>setCfg(r.data)) },[])
  async function save(){ const token=prompt('admin token'); if(!token) return; await axios.post((import.meta.env.VITE_API_BASE||'http://localhost:8000') + '/config', cfg, {headers:{'x-admin-token':token}}); alert('saved') }
  if(!cfg) return <div className='container'>Loading...</div>
  return <div className='container'><h1 style={{fontSize:24}}>OpenSmartSpeaker 管理面板</h1>
    <div style={{marginTop:12}}>
      <label>Default backend</label>
      <select value={cfg.default_backend} onChange={e=>{cfg.default_backend=e.target.value; setCfg({...cfg})}}>
        <option value='azure_openai'>Azure</option><option value='grok'>Grok</option><option value='gemini'>Gemini</option>
      </select>
    </div>
    <div style={{marginTop:12}}>
      <label>Default TTS</label>
      <select value={cfg.default_tts} onChange={e=>{cfg.default_tts=e.target.value; setCfg({...cfg})}}>
        <option value='azure'>Azure</option><option value='google'>Google</option><option value='fish'>Fish</option>
      </select>
    </div>
    <div style={{marginTop:12}}><button onClick={save}>Save (admin token)</button></div>
  </div>
}
