import {useEffect,useState} from 'react'
import {Table} from '../../components/ui'
import {assistantRequest} from '../../services/api'
import type {Analysis,Chart,Formula,Result} from '../../types'

type Proposal={
  name:string,expression:string,explanation:string,inputs:string[],
  output:'number'|'percentage',conditions:string[]
}&({kind:'row',spec:Formula}|{kind:'metric',spec:Chart})
type Review={
  thread:string,revision:number,status:'clarify'|'unsupported'|'review'|'applied'|'cancelled',
  question:string,requirement:string,formulas:Formula[],proposal:Proposal,
  history:{feedback:string,question:string,proposal:Partial<Proposal>}[],
  preview:{rows:Result['rows'],count:number,metric:number|null,warnings:string[]}|null
}
export type ApplyCalculation=(formulas:Formula[],metric?:Chart)=>void

function sameFormulas(current:Formula[],saved:Formula[]){
  return !current.length||(current.length===saved.length&&current.every((f,i)=>
    (Object.keys(f) as (keyof Formula)[]).every(k=>f[k]===saved[i]?.[k])))
}

function ReviewPanel({review}:{review:Review}){
  const {proposal:p,preview}=review
  if(!preview)return null
  return <section className="ai-review stack">
    <div><h4>{p.kind==='row'?'Calculated field':'Dashboard metric'} · Revision {review.revision}</h4>
      <h3>{p.name}</h3><code>{p.expression}</code></div>
    <p>{p.explanation}</p>
    <div className="ai-info"><span>Columns</span><strong>{p.inputs.join(', ')||'All rows'}</strong>
      <span>Output</span><strong>{p.output==='percentage'?'Percentage (number)':'Number'}</strong></div>
    <div>{p.conditions.map(line=><small key={line}>{line}</small>)}
      {preview.warnings.map(line=><small className="warning" key={line}>{line}</small>)}</div>
    <div className={p.kind==='row'?'ai-results':''}>
      <h4>Preview · First {preview.count} source rows before filters</h4>
      {!!preview.rows.length&&<Table headers={p.kind==='row'?[...p.inputs,p.name]:p.inputs} rows={preview.rows}/>}
      {p.kind==='metric'&&<strong className="ai-result">{p.name} · {preview.metric?.toLocaleString('en-US',{maximumFractionDigits:6})??'—'}</strong>}
    </div>
  </section>
}

export function Assistant({ctx,apply,busy,setBusy}:{ctx:Analysis,apply:ApplyCalculation,busy:boolean,setBusy:(b:boolean)=>void}){
  const key='ops-assistant-'+ctx.id
  const [review,setReview]=useState<Review>()
  const [message,setMessage]=useState('')
  const [refining,setRefining]=useState(false)
  const [error,setError]=useState('')
  const [pending,setPending]=useState(()=>localStorage.getItem(key))
  useEffect(()=>{
    if(!pending)return
    let active=true
    setBusy(true)
    assistantRequest<Review>(ctx.id,pending).then(r=>{if(active)setReview(r)})
      .catch(e=>{if(active)setError(e.message)})
      .finally(()=>{if(active)setBusy(false)})
    return ()=>{active=false}
  },[ctx.id])
  const conflict=review&&!sameFormulas(ctx.formulas,review.formulas)
  const ready=review?.status==='review'
  function clear(){
    localStorage.removeItem(key)
    setPending(null);setReview(undefined);setRefining(false);setError('');setMessage('')
  }
  function accept(r:Review){
    const p=r.proposal
    clear()
    if(p.kind==='row')apply([...r.formulas,p.spec])
    else apply(r.formulas,p.spec)
  }
  async function send(action:'generate'|'refine'|'approve'|'cancel'){
    if(busy)return
    setBusy(true);setError('')
    try{
      const body=action==='generate'?{requirement:message,formulas:ctx.formulas,metric_names:ctx.metrics?.map(m=>m.title)??[]}:
        {action,revision:review!.revision,feedback:action==='refine'?message:undefined}
      const r=await assistantRequest<Review>(ctx.id,review?.thread,body)
      if(r.status==='cancelled'){clear();return}
      if(r.status==='applied'){accept(r);return}
      localStorage.setItem(key,r.thread)
      setPending(r.thread);setReview(r);setRefining(false);setMessage('')
    }catch(e){setError((e as Error).message)}
    finally{setBusy(false)}
  }
  return <div className="stack assistant">
    {review&&<div className="ai-history">
      <h4>Original request</h4><p>{review.requirement}</p>
      {!!review.history.length&&<details><summary>Previous feedback</summary>
        {review.history.map((h,i)=><div key={i}><small>{h.proposal.expression||h.question}</small><p>{h.feedback}</p></div>)}
      </details>}
    </div>}
    {review&&ready&&<ReviewPanel review={review}/>}
    {review?.question&&<p className="ai-note">{review.question}</p>}
    {conflict&&<p role="alert">Your calculated fields have changed. Cancel this draft and start again.</p>}
    {review?.status==='applied'?<button className="primary" disabled={!!conflict} onClick={()=>accept(review)}>Show approved calculation</button>:
      ready&&!refining?<div className="stack">
        <h3>Does this calculation match your intent?</h3>
        <div className="actions">
          <button className="primary" disabled={busy||!!conflict} onClick={()=>void send('approve')}>Approve &amp; Apply</button>
          <button disabled={busy||!!conflict} onClick={()=>{setRefining(true);setError('')}}>Refine Calculation</button>
        </div>
      </div>:(!pending||review)&&<div className="stack">
        <div><h3><label htmlFor="requirement">{!review?'What would you like to calculate?':refining?'What would you like to change?':'Tell me more'}</label></h3>
          {!review&&<p>Describe your calculation in your own words. OpsDIQ will help you translate your requirement into a formula.</p>}</div>
        <textarea id="requirement" rows={4} maxLength={1500} value={message} disabled={busy}
          placeholder="Include the column names and how to combine them." onChange={e=>setMessage(e.target.value)}/>
        <details><summary>Available columns ({ctx.columns.length})</summary>
          <div className="ai-columns">{ctx.columns.map(c=><span key={c.id}>{c.name} · {c.kind}</span>)}</div>
        </details>
        <small>Runs locally using your request, column names, types and calculation definitions. The model receives no data rows.</small>
        <button className="primary" disabled={busy||!!conflict||!message.trim()} onClick={()=>void send(review?'refine':'generate')}>Generate Formula</button>
      </div>}
    {busy&&<p role="status">Working locally…</p>}
    {error&&<p role="alert">{error}</p>}
    {pending&&!busy&&<button className="link" onClick={()=>review?void send('cancel'):clear()}>Cancel calculation</button>}
  </div>
}
