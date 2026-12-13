import {empty,charts,type Chart,type Column} from '../../types'
function initial(columns:Column[],kind:Chart['kind'],index=0):Chart{
  const date=columns.find(c=>['date','datetime'].includes(c.kind))
  const groups=columns.filter(c=>['category','boolean'].includes(c.kind))
  const n=columns.filter(c=>c.kind==='number')[index]
  const g=(kind==='line'?date:kind==='bar'?groups[1]:undefined)??groups[0]??date??columns[0]!
  const label=n?.name??'Records'
  const title=kind==='table'?'Data table':kind==='kpi'?(n?'Total '+label.toLowerCase():'Total records'):label+' by '+g.name.toLowerCase()
  return {kind,agg:n?'sum':'count',x:g.id,y:n?.id,local:empty(),title:title.slice(0,100)}
}
export function defaults(cols:Column[]){
  const nums=cols.filter(c=>c.kind==='number')
  const x=nums.find((n,i)=>i>0&&n.unique<=500)??nums.find(n=>n.unique<=500)??nums[0]
  const y=nums.find(n=>n!==x)
  const scatter:Chart={kind:'scatter',x:x?.id,y:y?.id,agg:y?'sum':'count',local:empty(),
    title:((y?.name??'Records')+' by '+(x?.name??'value').toLowerCase()).slice(0,100)}
  const views=[initial(cols,'kpi',nums.length),...nums.slice(0,2).map((_,i)=>initial(cols,'kpi',i)),
    ...(['line','pie','bar','table'] as const).map(k=>initial(cols,k)),scatter]
  return views.map(view=>{
    if(!views.some(other=>other!==view&&other.title===view.title))return view
    return {...view,title:(charts[view.kind]+' · '+view.title).slice(0,100)}
  })
}
export {charts}
