import {Icon,Table} from '../../components/ui'
import {useQuery} from '../../services/api'
import {aggs,type Analysis,type Chart,type Filter} from '../../types'
import {Plot} from './Plot'
export function Tile({ctx,c,edit,filter,index}:{ctx:Analysis,c:Chart,edit:()=>void,filter:(f:Filter)=>void,index:number}){
  const {result:r,error,retry}=useQuery(ctx,c)
  const metric=c.kind==='kpi'
  const x=ctx.columns.find(f=>f.id===c.x)
  function select(v:string|null){
    if(!x)return
    const range=x.control==='range'
    const value=x.kind==='datetime'?v?.slice(0,10):v
    filter({field:x.id,mode:value==null?'missing':x.control,values:value==null?[]:range?[value,value]:[value]})
  }
  const subtitle=c.kind==='table'?'Source rows':aggs[c.agg]+(c.agg!=='count'?' · '+ctx.columns.find(f=>f.id===c.y)?.name:'')
  return <article className={'card '+c.kind+(ctx.metrics?.includes(c)?' approved-metric':'')}>
    <div className="tile-head">
      {metric&&<span className={'symbol color'+index%3}><Icon name={index===0?'rows':index===1?'line':'box'} size={19}/></span>}
      <h3>{c.title}</h3>
      {!ctx.metrics?.includes(c)&&<button className="quiet" title="Edit view" aria-label={'Edit '+c.title} onClick={edit}><Icon name="edit" size={15}/></button>}
    </div>
    {!metric&&<small>{subtitle} · {r?.count.toLocaleString()??'…'} rows {c.local.items.length?'· filtered':''}</small>}
    {error?<div role="alert">{error} <button className="link" onClick={retry}>Retry</button></div>:!r?<p className="loading" role="status">Calculating…</p>:<>
      {metric?<><strong className="value">{r.rows[0]?.[0]?.toLocaleString('en-US',{maximumFractionDigits:r.precision})??'—'}</strong><small>{subtitle} · {r.count.toLocaleString()} rows</small></>:
      !r.count?<p className="loading">No matching rows. Adjust filters.</p>:
      c.kind==='table'?<><Table headers={r.labels} rows={r.rows}/>{r.total>r.rows.length&&<small>Showing the first {r.rows.length} records</small>}</>:
      <><Plot r={r} c={c} select={select}/><details className="values"><summary>View values</summary><Table headers={r.labels} rows={r.rows}/></details></>}
      {r.warnings.map(w=><small className="warning" key={w}>{w}</small>)}
    </>}
  </article>
}
