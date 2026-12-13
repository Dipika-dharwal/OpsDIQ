import {useRef,useState,useEffect} from 'react'
import {Icon,Modal,Select} from '../../components/ui'
import {upload} from '../../services/api'
import type {Profile,Options} from '../../types'
export function ProfileView({p,options,edit}:{p:Profile,options?:Options,edit?:(o:Options)=>void}){
  return <div className="stack">
    <div className="summary">{p.rows.toLocaleString()} rows · {p.columns.length} columns · {p.duplicates} potential duplicate rows · {p.columns.reduce((n,c)=>n+c.missing,0)} blanks</div>
    {p.warnings.map(w=><small key={w}>{w}</small>)}
    <h3>Column profile</h3>
    <div className="scroll"><table className="column-edits">
      <thead><tr><th>Original Column Name</th><th>Rename Column</th></tr></thead>
      <tbody>{p.columns.map((c,i)=>{
        const original=c.original_name??c.name
        return <tr key={c.id}>
          <td><input disabled aria-label={'Original column '+(i+1)} value={original} title={original}/></td>
          <td>{edit?<input aria-label={'Rename column '+(i+1)} value={options?.labels?.[c.id]??c.name} maxLength={100}
            onChange={e=>edit({labels:{...options?.labels,[c.id]:e.target.value}})}/>:
            <input readOnly aria-label={'Rename column '+(i+1)} value={c.name} title={c.name}/>}</td>
        </tr>
      })}</tbody>
    </table></div>
  </div>
}
export function Import({close,done,initialFile}:{initialFile?:File,close:()=>void,done:(p:Profile)=>void}){
  const input=useRef<HTMLInputElement>(null)
  const [file,setFile]=useState<File>(),[sheets,setSheets]=useState<string[]>([]),[opts,setOpts]=useState<Options>({})
  const [p,setP]=useState<Profile>(),[error,setError]=useState(''),[busy,setBusy]=useState(false),[dirty,setDirty]=useState(false)
  async function read(f:File,o:Options){
    setError('');setBusy(true)
    try{
      if(!f.size||f.size>5000000||!/[.](csv|xlsx)$/i.test(f.name))throw Error('Choose a nonempty CSV or XLSX up to 5 MB.')
      const data=await upload(f,o)
      setSheets(data.sheets)
      if('columns' in data){
        if(o.publish){done(data);return}
        setP(data);setOpts({...o,sheet:data.sheet??undefined,header:data.header});setDirty(false)
      }
    }catch(e){setError((e as Error).message)}finally{setBusy(false)}
  }
  function start(f?:File){
    if(!f||busy)return
    setP(undefined);setFile(f);setSheets([]);setOpts({});void read(f,{})
  }
  useEffect(()=>{if(initialFile)start(initialFile)},[initialFile])
  return <Modal title="Import dataset" close={close} wide={!!p}>
    <input hidden ref={input} type="file" accept=".csv,.xlsx" onChange={e=>{start(e.target.files?.[0]);e.target.value=''}}/>
    <button className={'drop '+(file?'compact':'')} disabled={busy} onClick={()=>input.current?.click()} onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();start(e.dataTransfer.files[0])}}>
      <Icon name="upload" size={22}/>{file?.name||'Drop a file here or browse'} <small>CSV or XLSX · up to 5 MB</small></button>
    <fieldset disabled={busy} className="stack">
    {!!sheets.length&&<Select label="Worksheet" choices={Object.fromEntries(['',...sheets].map(s=>[s,s||'Select a worksheet']))} value={opts.sheet||''} onChange={v=>{if(v){setP(undefined);setOpts({sheet:v});void read(file!,{sheet:v})}}}/>}
    {p&&<>
      <label>Header Row<input type="number" disabled value={p.header}/></label>
      <ProfileView p={p} options={opts} edit={o=>{setDirty(true);setOpts({...opts,...o})}}/>
      {p.columns.filter(c=>c.invalid>0).map(c=><small className="warning" key={c.id}>{c.name} · {c.invalid} invalid values will be missing.</small>)}
      <small>Switching datasets resets the current charts and calculations.</small>
      <button className="primary" onClick={()=>read(file!,{...opts,publish:!dirty})}>{dirty?'Update profile':'Use dataset'}</button>
    </>}
    </fieldset>
    {busy&&<p role="status">Reading file…</p>}{error&&<p role="alert">{error}</p>}
  </Modal>
}
