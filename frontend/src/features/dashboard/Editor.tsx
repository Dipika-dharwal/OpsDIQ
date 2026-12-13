import {useState} from 'react'
import {Icon,Modal,Select,Table} from '../../components/ui'
import {Filters} from '../filters/Filters'
import {aggs,charts,type Analysis,type Chart} from '../../types'
import {queryChart,useQuery} from '../../services/api'
import {Plot} from './Plot'

type ConfigProps={ctx:Analysis,value:Chart,save:(v:Chart)=>void,remove?:()=>void}
type View={chart:Chart,visible:boolean}

function Configuration({ctx,value:c,save,remove,set,validate=true}:ConfigProps&{
  set:(chart:Chart)=>void,validate?:boolean
}){
  const [custom,setCustom]=useState(false)
  const {error,result}=useQuery(ctx,c)
  const opts=(numeric=false)=>Object.fromEntries(ctx.columns.filter(f=>!numeric||f.kind==='number').map(f=>[f.id,f.name]))
  const aggregations=ctx.columns.some(c=>c.kind==='number')?aggs:{count:aggs.count,distinct:aggs.distinct}
  const scatter=c.kind==='scatter'
  function configure(change:Partial<Chart>){
    const next={...c,...change}
    if(!custom&&!remove){
      const names=opts()
      const metric=next.agg==='count'?'Records':aggs[next.agg]+(next.y?' · '+names[next.y]:'')
      next.title=(metric+(next.kind==='kpi'?'':' by '+names[next.x!])).slice(0,100)
    }
    set(next)
  }
  return <>
    <div className="config">
      <div className="stack">
        <h3>Configuration</h3>
        <label>Chart title<input value={c.title} maxLength={100} onChange={e=>{setCustom(true);set({...c,title:e.target.value})}}/></label>
        {c.kind!=='table'&&<>
          {!!ctx.metrics?.length&&<Select label="Use approved metric" value="" choices={{'':'Choose a metric',...Object.fromEntries(ctx.metrics.map((m,i)=>[String(i),m.title]))}}
            onChange={key=>{
              if(!key)return
              const metric=ctx.metrics![Number(key)]!
              set({...c,y:metric.y,agg:metric.agg,title:metric.title})
              setCustom(true)
            }}/>}
          {c.kind!=='kpi'&&<Select label="Dimension / X-axis" value={c.x||''} choices={opts(scatter)} onChange={x=>configure({x})}/>}
          {c.agg!=='count'&&<Select label="Measure / Y-axis" value={c.y||''} choices={opts(c.agg!=='distinct')} onChange={y=>configure({y})}/>}
          <Select label="Aggregation" value={c.agg} choices={aggregations} onChange={agg=>{
            const choices=opts(agg!=='distinct')
            configure({agg:agg as Chart['agg'],y:c.y&&choices[c.y]?c.y:Object.keys(choices)[0]})
          }}/>
          {scatter&&<small>One point per distinct numeric X value, grouped by the selected aggregation.</small>}
        </>}
        <details><summary>Chart filters ({c.local.items.length})</summary><Filters columns={ctx.columns} value={c.local} change={local=>set({...c,local})}/></details>
      </div>
      <section className="live">
        <h4>Live preview</h4><h3>{c.title}</h3>
        {error?<p role="alert">{error}</p>:!result?<p role="status">Updating preview…</p>:<>
          <small>{result.count.toLocaleString()} records after filters</small>
          {c.kind==='kpi'?<strong className="value">{result.rows[0]?.[0]?.toLocaleString('en-US',{maximumFractionDigits:result.precision})??'—'}</strong>:
            !result.count?<p>No matching rows. Adjust filters.</p>:
            c.kind==='table'?<Table headers={result.labels} rows={result.rows}/>:
            <Plot r={result} c={c} select={()=>{}}/>}
          {result.warnings.map(w=><small className="warning" key={w}>{w}</small>)}
        </>}
      </section>
    </div>
    <div className="config-actions">
      {remove&&<button className="danger" onClick={remove}>Remove view</button>}
      <button className="primary" disabled={validate&&(!result||!c.title.trim())} onClick={()=>save(c)}>{remove?'Apply changes':'Apply to dashboard'}</button>
    </div>
  </>
}

export function Editor(props:ConfigProps&{close:()=>void}){
  const [chart,setChart]=useState(props.value)
  return <Modal wide title={'Edit '+charts[props.value.kind].toLowerCase()} close={props.close}><Configuration {...props} value={chart} set={setChart}/></Modal>
}

type BuilderProps={ctx:Analysis,views:View[],close:()=>void,apply:(views:View[])=>void}
export function Builder({ctx,views,close,apply}:BuilderProps){
  const [draft,setDraft]=useState(views)
  const [index,select]=useState(()=>views.findIndex(v=>v.chart.kind==='bar'))
  const [checking,setChecking]=useState(false)
  const active=draft[index]!.chart
  function toggle(kind:Chart['kind'],visible:boolean){
    setDraft(previous=>previous.map(v=>v.chart.kind===kind?{...v,visible}:v))
  }
  function edit(chart:Chart){
    setDraft(previous=>previous.map((v,i)=>i===index?{chart,visible:true}:v))
  }
  async function commit(){
    // Only the active card has a live preview. Check other edits before committing the batch.
    setChecking(true)
    try{
      for(const [i,v] of draft.entries()){
        if(i===index||!v.visible||v.chart===views[i]!.chart)continue
        try{await queryChart(ctx,v.chart)}
        catch{select(i);return}
      }
      apply(draft.map((v,i)=>v.visible?v:{...views[i]!,visible:false}))
    }finally{setChecking(false)}
  }
  const kpis=Object.fromEntries(draft.flatMap((v,i)=>v.chart.kind==='kpi'&&!ctx.metrics?.includes(v.chart)?[[i,v.chart.title]]:[]))
  return <Modal title="Add views" wide close={()=>{if(!checking)close()}}>
    <fieldset disabled={checking}>
    <p>Select a card to configure it. Check the views you want to show, then apply your changes.</p>
    <div className="chart-options">
      {(Object.keys(charts) as Chart['kind'][]).map(kind=>{
        const checked=draft.some(v=>v.chart.kind===kind&&v.visible)
        const unavailable=kind==='scatter'&&!ctx.columns.some(c=>c.kind==='number')
        const focus=()=>select(views.findIndex(v=>v.chart.kind===kind))
        return <div key={kind} className={'chart-option'+(active.kind===kind?' focused':'')}>
          <button disabled={unavailable} aria-pressed={active.kind===kind} onClick={focus}>
            <Icon name={kind} size={27}/>{charts[kind]}
          </button>
          <input type="checkbox" aria-label={charts[kind]} disabled={unavailable} checked={checked}
            onChange={e=>{toggle(kind,e.target.checked);if(e.target.checked)focus()}}/>
        </div>
      })}
    </div>
    {!ctx.columns.some(c=>c.kind==='number')&&<small>Scatter plots require a numeric column.</small>}
    {active.kind==='kpi'&&<Select label="KPI to configure" choices={kpis} value={String(index)} onChange={v=>select(Number(v))}/>}
    <Configuration key={index} ctx={ctx} value={active} set={edit} save={commit}
      validate={draft[index]!.visible&&active!==views[index]!.chart}/>
    </fieldset>
  </Modal>
}
