import {useMemo,useRef,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {Icon} from './components/ui'
import {ThemeProvider,ThemeToggle} from './components/Theme'
import {Import,ProfileView} from './features/upload/Import'
import {Filters} from './features/filters/Filters'
import {Applied} from './features/calculations/Applied'
import {Calculation} from './features/calculations/Calculation'
import {Builder,Editor} from './features/dashboard/Editor'
import {Export} from './features/dashboard/Export'
import {Tile} from './features/dashboard/Tile'
import {defaults} from './features/dashboard/config'
import {downloadOriginal,renameColumns,upload,reopen,useQuery} from './services/api'
import {empty,type Profile,type Formula,type Group,type Column,type Chart,type Analysis} from './types'
import {Brand,Welcome} from './features/upload/Welcome'
import '@fontsource-variable/inter/index.css'
import './style.css'
import './workspace.css'
import './theme.css'

type WorkspaceProps={
  p:Profile,preview:boolean,sample:boolean,saving:boolean,
  setSaving:(busy:boolean)=>void,showDashboard:(profile:Profile)=>void
}
function Workspace({p,preview,sample,saving,setSaving,showDashboard}:WorkspaceProps){
  const [labels,setLabels]=useState<Record<string,string>>({})
  const [renameError,setRenameError]=useState('')
  const [filters,setFilters]=useState<Group>(empty),[formulas,setFormulas]=useState<Formula[]>([])
  const [metrics,setMetrics]=useState<Chart[]>([])
  const original=useMemo(()=>[...defaults(p.columns),...metrics],[p.columns,metrics])
  const [views,setViews]=useState(()=>original.map(chart=>({chart,visible:chart.kind!=='scatter'||p.columns.some(c=>c.id===chart.x&&c.unique<=500)})))
  const tiles=useRef<HTMLElement>(null)
  const visibleCount=views.filter(v=>v.visible).length
  const [edit,setEdit]=useState(-1),[add,setAdd]=useState(false),[calc,setCalc]=useState(false)
  const [show,setShow]=useState(false)
  const derived:Column[]=formulas.map(f=>({id:f.id,name:f.name,kind:'number',inferred:'number',control:'range',choices:[],missing:0,invalid:0,unique:0,stats:''}))
  const columns=[...p.columns,...derived]
  const ctx:Analysis={id:p.id,columns,filters,formulas,metrics}
  const {result,error}=useQuery(ctx)
  const current=views[edit]?.chart
  function openViews(){setAdd(true)}
  const dirty=p.columns.some(c=>labels[c.id]!==undefined&&labels[c.id]!==c.name)
  function discardChanges(){
    setLabels({})
    setRenameError('')
  }
  async function saveNames(){
    if(saving||sample||!dirty)return
    const changes=Object.fromEntries(Object.entries(labels).filter(([id,name])=>
      name.trim()!==p.columns.find(c=>c.id===id)?.name))
    if(Object.values(changes).some(name=>!name.trim())){
      setRenameError('Enter a name for every column.')
      return
    }
    setSaving(true)
    try{
      let updated=p
      if(Object.keys(changes).length){
        updated=await renameColumns(p.id,changes,[...formulas.map(f=>f.name),...metrics.map(m=>m.title)])
        const next=defaults(updated.columns)
        setViews(previous=>previous.map((view,i)=>view.chart.title===original[i]!.title
          ? {...view,chart:{...view.chart,title:next[i]!.title}} : view))
      }
      discardChanges()
      showDashboard(updated)
    }catch(e){
      setRenameError((e as Error).message)
    }finally{setSaving(false)}
  }
  if(preview)return <main className="preview"><h1>Dataset</h1>
    <p>{p.name}{p.sheet&&' · '+p.sheet}</p>
    <form className="card stack" onSubmit={e=>{e.preventDefault();void saveNames()}}>
      <div className="actions justify-end">
        <button type="button" disabled={!dirty||saving} onClick={discardChanges}>Discard changes</button>
        <button type="submit" className="primary" disabled={!dirty||saving}>{saving?'Saving…':'Save'}</button>
      </div>
      <label>Header Row<input type="number" disabled value={p.header}/></label>
      {!sample&&<small>Save to update the dashboard. The original file stays unchanged.</small>}
      {renameError&&<p role="alert">{renameError}</p>}
      <fieldset disabled={saving}>
        <ProfileView p={p} options={{labels}} edit={sample?undefined:o=>{setLabels(o.labels??{});setRenameError('')}}/>
      </fieldset>
    </form>
    {(formulas.length>0||metrics.length>0)&&<Applied ctx={ctx}/>}
  </main>
  return <div className="workspace">
    <button className="mobile" onClick={()=>setShow(!show)}><Icon name="filter"/>Filters ({filters.items.length})</button>
    <aside className={show?'open':''}>
      <h4>Dataset</h4>
      <div className="source"><span className="symbol"><Icon name="db"/></span><div><strong>{p.name}</strong><small>{p.sheet&&p.sheet+' · '}{p.rows.toLocaleString()} rows · {p.columns.length} fields</small></div></div>
      <Filters columns={columns} value={filters} change={setFilters}/>
      {!!formulas.length&&<div className="mt-6"><h4>Calculated fields</h4>{formulas.map(f=><p key={f.id} className="formula">{f.name}<small>{columns.find(k=>k.id===f.left)?.name} {f.op==='percent'?'/':f.op} {columns.find(k=>k.id===f.right)?.name}{f.op==='percent'?' × 100':''}</small></p>)}</div>}
    </aside>
    <main>
      <div className="toolbar"><div><h1>Dashboard</h1><p aria-live="polite">{result?.count.toLocaleString()??'…'} of {p.rows.toLocaleString()} rows · {visibleCount} {visibleCount===1?'view':'views'}</p></div>
        <div className="actions">
          <button onClick={()=>setCalc(true)}><Icon name="calc"/>Calculation</button>
          <button id="add-view" className="primary" onClick={openViews}><Icon name="plus"/>Add view</button>
        </div>
        <Export tiles={tiles} enabled={views.some(v=>v.visible&&v.chart.kind!=='table')}/>
      </div>
      {error&&<p role="alert">{error}</p>}
      {!!filters.items.length&&<div className="actions mb-4">{filters.items.map(r=><button key={r.field} className="chip" onClick={()=>setFilters({...filters,items:filters.items.filter(f=>f!==r)})}>
        {columns.find(c=>c.id===r.field)?.name} · {r.mode==='missing'?'Missing':r.values.length>3?r.values.length+' selected':r.values.join(r.mode==='range'?' – ':', ')||'None'}<Icon name="close" size={14}/></button>)}</div>}
      <section ref={tiles} className="tiles">{views.map(({chart:c,visible},i)=>visible&&<Tile key={p.id+'-'+i} c={c} ctx={ctx} index={i} edit={()=>setEdit(i)}
        filter={rule=>setFilters({...filters,items:[...filters.items.filter(f=>f.field!==rule.field),rule]})}/>)}</section>
      {!visibleCount&&<div className="card">Choose <a href="#add-view" className="text-[var(--accent)] underline underline-offset-2" aria-haspopup="dialog" onClick={e=>{e.preventDefault();openViews()}}>Add view</a> to show charts.</div>}
      {calc&&<Calculation ctx={ctx} close={()=>setCalc(false)} apply={(fields,metric)=>{
        setFormulas(fields)
        if(metric){
          setMetrics([...metrics,metric])
          setViews([...views,{chart:metric,visible:true}])
        }
        setCalc(false)
      }}/>}
      {current&&<Editor ctx={ctx} value={current} close={()=>setEdit(-1)} save={v=>{setViews(views.map((a,i)=>i===edit?{...a,chart:v}:a));setEdit(-1)}} remove={()=>{setViews(views.map((a,i)=>i===edit?{chart:original[i]!,visible:false}:a));setEdit(-1)}}/>}
      {add&&<Builder ctx={ctx} views={views} close={()=>setAdd(false)}
        apply={next=>{setViews(next);setAdd(false)}}/>}
    </main>
  </div>
}
function OriginalFile({profile}:{profile:Profile}){
  const [busy,setBusy]=useState(false)
  async function download(){
    setBusy(true)
    try{await downloadOriginal(profile)}
    catch{window.alert('Could not download the original file. Please try again.')}
    finally{setBusy(false)}
  }
  return <button className="filename link" title={'Download original file · '+profile.name}
    disabled={busy} onClick={download}>{profile.name}</button>
}
function App(){
  const [home,setHome]=useState(true)
  // Older versions also saved the sample as the recent dataset.
  const recent=localStorage.getItem('ops-demo')==='true'?null:localStorage.getItem('ops-current')
  const [initialFile,setInitialFile]=useState<File>()
  const [loading,setLoading]=useState(false)
  const [saving,setSaving]=useState(false)
  const [p,setP]=useState<Profile>(),[importing,setImporting]=useState(false),[preview,setPreview]=useState(false)
  const [error,setError]=useState(''),[sample,setSample]=useState(false)
  function useDataset(data:Profile,demo=false){
    if(!demo){
      localStorage.setItem('ops-current',data.id)
      localStorage.removeItem('ops-demo')
    }
    setHome(false);setInitialFile(undefined);setSample(demo);setP(data);setError('');setPreview(false);setImporting(false)
  }
  async function start(demo=false){
    setLoading(true);setError('')
    try{
      if(!demo){
        if(recent)useDataset(await reopen(recent))
        return
      }
      const raw=await fetch('/retail.csv')
      if(!raw.ok)throw Error('Sample file unavailable.')
      const data=await upload(new File([await raw.blob()],'Retail orders.csv'),{publish:true})
      if('id' in data)useDataset(data,true)
    }catch(e){setError((e as Error).message);setHome(true)}
    finally{setLoading(false)}
  }
  const importer=importing&&<Import initialFile={initialFile} close={()=>{setImporting(false);setInitialFile(undefined)}} done={useDataset}/>
  return <>
    {home&&<Welcome recent={!!recent} busy={loading} error={error}
      upload={file=>{setInitialFile(file);setImporting(true)}} reopen={()=>{
        if(p&&p.id===recent)setHome(false)
        else void start()
      }} sample={()=>sample?setHome(false):void start(true)}/>}
    <div hidden={home}>
    <header><div className="navigation">
      <button className="home" aria-label="OpsDIQ home" disabled={saving} onClick={()=>setHome(true)}><Brand/></button>
      <nav aria-label="Main navigation">
        <button disabled={saving} onClick={()=>setHome(true)}><Icon name="home"/>Home</button>
        <button type="button" onClick={()=>setPreview(false)} disabled={saving} aria-pressed={!preview}><Icon name="grid"/>Dashboard</button>
        <button disabled={saving} aria-pressed={preview} onClick={()=>setPreview(true)}><Icon name="table"/>Dataset</button>
      </nav></div>
      <div className="actions ml-auto"><ThemeToggle/><span className="status">Local</span>{sample?<span className="sample">Sample data</span>:p&&<button disabled={saving} className="link" onClick={()=>{if(confirm('Are you sure you want to reset the dashboard to the default sample data?'))void start(true)}}>Load sample</button>}
      {!sample&&p&&<OriginalFile key={p.id} profile={p}/>}
      <button disabled={saving} onClick={()=>setImporting(true)}><Icon name="upload"/>Import data</button></div>
    </header>
    {p?<Workspace key={p.id} p={p} preview={preview} sample={sample}
      saving={saving} setSaving={setSaving} showDashboard={data=>{setP(data);setPreview(false)}}/>:<p className="splash" role="status">Preparing workspace…</p>}
    </div>
    {importer}
  </>
}
createRoot(document.getElementById('root')!).render(<ThemeProvider><App/></ThemeProvider>)
