import './assistant.css'
import {useState} from 'react'
import {Icon,Modal,Select,Table} from '../../components/ui'
import {Assistant,type ApplyCalculation} from './Assistant'
import {useQuery} from '../../services/api'
import {empty,type Analysis,type Formula} from '../../types'
export function Calculation({ctx,apply,close}:{ctx:Analysis,apply:ApplyCalculation,close:()=>void}){
  const [ai,setAI]=useState(false)
  const [busy,setBusy]=useState(false)
  return <Modal title="New calculation" close={()=>{if(!busy)close()}} wide={ai}>
    <div className="calc-modes">
      <button aria-pressed={!ai} disabled={busy} onClick={()=>setAI(false)}><Icon name="calc"/>Standard Calculation</button>
      <button aria-pressed={ai} disabled={busy} onClick={()=>setAI(true)}><Icon name="sample"/>AI Calculation Assistant</button>
    </div>
    {ai?<Assistant ctx={ctx} apply={apply} busy={busy} setBusy={setBusy}/>:
      <Standard ctx={ctx} save={f=>apply([...ctx.formulas,f])}/>}
  </Modal>
}

function Standard({ctx,save}:{ctx:Analysis,save:(f:Formula)=>void}){
  const nums=ctx.columns.filter(c=>c.kind==='number')
  const choices=Object.fromEntries(nums.map(c=>[c.id,c.name]))
  const [f,set]=useState<Formula>({id:'f'+ctx.formulas.length,name:'',left:nums[0]?.id||'',right:(nums[1]||nums[0])?.id||'',op:'*',precision:2})
  const {result,error}=useQuery({...ctx,filters:empty(),formulas:[...ctx.formulas,{...f,name:f.name||'Untitled result'}]})
  return <>
    {!nums.length?<p role="alert">This dataset needs at least one numeric field.</p>:<div className="stack">
      <label>Calculation name<input value={f.name} placeholder="e.g. Gross value" maxLength={100} onChange={e=>set({...f,name:e.target.value})}/></label>
      <Select label="First field" value={f.left} choices={choices} onChange={left=>set({...f,left})}/>
      <Select label="Operator" value={f.op} choices={{'+':'＋ Add','-':'− Subtract','*':'× Multiply','/':'÷ Divide'}} onChange={op=>set({...f,op:op as Formula['op']})}/>
      <Select label="Second field" value={f.right} choices={choices} onChange={right=>set({...f,right})}/>
      <Select label="Decimal places" value={String(f.precision)} choices={Object.fromEntries(Array.from({length:7},(_,i)=>[i,String(i)]))} onChange={n=>set({...f,precision:+n})}/>
      <p>Row preview · first five source records before filters</p>
      {error?<p role="alert">{error}</p>:result?<><Table headers={result.labels} rows={result.rows}/>{result.warnings.map(w=><small key={w}>{w}</small>)}</>:<small>Calculating…</small>}
      <button className="primary" disabled={!result||!f.name.trim()} onClick={()=>save({...f,name:f.name.trim()})}>Add calculated field</button>
    </div>}
  </>
}
