import {Table} from '../../components/ui'
import {useQuery} from '../../services/api'
import {empty,type Analysis,type Chart} from '../../types'

function Metric({ctx,chart}:{ctx:Analysis,chart:Chart}){
  const {result,error}=useQuery(ctx,chart)
  return <p>{chart.title} · <strong>{error||(!result?'…':result.rows[0]?.[0]?.toLocaleString('en-US',{maximumFractionDigits:result.precision})??'—')}</strong></p>
}

export function Applied({ctx}:{ctx:Analysis}){
  const {result,error}=useQuery(ctx,{kind:'table',agg:'count',title:'Calculated fields',local:empty()})
  return <section className="card stack">
    <h3>Calculation preview</h3><small>Current dashboard filters applied</small>
    {ctx.metrics?.map(chart=><Metric key={chart.title} ctx={ctx} chart={chart}/>)}
    {error&&<p role="alert">{error}</p>}
    {result&&!!ctx.formulas.length&&<Table headers={ctx.formulas.map(f=>f.name)}
      rows={result.rows.slice(0,5).map(row=>row.slice(-ctx.formulas.length))}/>}
  </section>
}
