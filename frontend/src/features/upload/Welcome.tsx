import {ThemeToggle} from '../../components/Theme'
import {useRef,useState} from 'react'
import {Icon} from '../../components/ui'

export function Brand(){
  return <span className="brand">
    <img src="/mark.svg" width={40} alt=""/>
    <span>OpsDIQ<small>Operational Intelligence</small></span>
  </span>
}

type Props={
  recent:boolean
  upload:(file:File)=>void
  reopen:()=>void
  sample:()=>void
  error:string
  busy:boolean
}

export function Welcome({recent,upload,reopen,sample,error,busy}:Props){
  const input=useRef<HTMLInputElement>(null)
  const [over,setOver]=useState(false)
  const browse=()=>input.current?.click()
  const options=[
    {icon:'upload',label:'Upload Dataset',detail:'Upload a new Excel or CSV file.',action:browse},
    {icon:'recent',label:'Recent Workspace',detail:recent?'Reopen your latest workspace.':'No recent workspace yet.',action:reopen},
    {icon:'sample',label:'Explore Sample',detail:'Try OpsDIQ with sample data.',action:sample}
  ] as const
  return <div className="welcome">
    <div className="welcome-top"><Brand/><div className="actions"><span className="status">Local workspace</span><ThemeToggle/></div></div>
    <main>
      <h1>What would you like to explore today?</h1>
      <p>Turn your spreadsheets into interactive intelligence.</p>
      <input hidden ref={input} type="file" accept=".csv,.xlsx" onChange={e=>{
        const file=e.target.files?.[0]
        if(file)upload(file)
        e.target.value=''
      }}/>
      <section className={'landing-drop'+(over?' over':'')}
        onDragOver={e=>{e.preventDefault();setOver(true)}}
        onDragLeave={e=>{if(!e.currentTarget.contains(e.relatedTarget as Node|null))setOver(false)}}
        onDrop={e=>{
          e.preventDefault()
          setOver(false)
          const file=e.dataTransfer.files[0]
          if(file&&!busy)upload(file)
        }}>
        <span className="landing-icon"><Icon name="upload" size={29}/></span>
        <h2>{over?'Release to upload':'Drag and drop your file here'}</h2>
        <small>Excel (.xlsx) or CSV · Up to 5 MB</small>
        <button className="primary" disabled={busy} onClick={browse}>Browse Files</button>
      </section>
      {error&&<p role="alert">{error}</p>}
      {busy&&<p role="status">Opening workspace…</p>}
      <section className="welcome-options" aria-label="Workspace options">
        {options.map(o=><button key={o.icon} disabled={busy||(o.icon==='recent'&&!recent)} onClick={o.action}>
          <span className="symbol"><Icon name={o.icon} size={21}/></span>
          <Icon name="arrow"/>
          <strong>{o.label}</strong><small>{o.detail}</small>
        </button>)}
      </section>
    </main>
    <footer>From raw data to meaningful decisions.</footer>
  </div>
}
