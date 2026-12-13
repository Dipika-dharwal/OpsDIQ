import {useState} from 'react'
import {Icon,Select} from '../../components/ui'
import {empty,type Column,type Group,type Filter} from '../../types'
function Field({c,rule,onChange}:{c:Column,rule?:Filter,onChange:(rule?:Filter)=>void}){
  const [search,setSearch]=useState('')
  const values=rule?.values??[]
  const update=(vals:string[])=>onChange({field:c.id,mode:c.control,values:vals})
  const selected=rule?values:c.choices
  const range=(i:number,v:string)=>{
    const next=[values[0]||'',values[1]||''];next[i]=v
    if(next.some(Boolean))update(next);else onChange()
  }
  return <details className="field"><summary><span>{c.name}</span>{rule&&<b>•</b>}<Icon name="down" size={14}/></summary>
  <div className="stack">
    {rule?.mode!=='missing'&&(c.control==='in'?<>
      <input placeholder={'Search '+c.name} aria-label={'Search '+c.name} value={search} onChange={e=>setSearch(e.target.value)}/>
      <div className="flex gap-3"><button className="link" onClick={()=>onChange()}>Select all</button><button className="link" onClick={()=>update([])}>Clear all</button></div>
      <div className="options">{c.choices.filter(v=>v.toLowerCase().includes(search.toLowerCase())).map(v=>
        <label key={v}><input type="checkbox" checked={selected.includes(v)} onChange={e=>{
          const next=e.target.checked?[...selected,v]:selected.filter(a=>a!==v)
          if(next.length===c.choices.length&&!c.missing&&!c.invalid)onChange();else update(next)
        }}/>{v}</label>)}</div>
      </>:c.control==='range'?<>
        {[0,1].map(i=><label key={i}>{i?'Maximum':'Minimum'}<input aria-label={c.name+(i?' maximum':' minimum')} type={c.kind==='number'?'number':'date'} value={values[i]??''} onChange={e=>range(i,e.target.value)}/></label>)}
      </>:<input aria-label={'Filter '+c.name} placeholder={c.control==='exact'?'Exact match':'Contains words'} value={values[0]??''} onChange={e=>e.target.value?update([e.target.value]):onChange()}/>)}
    <label><input type="checkbox" checked={rule?.mode==='missing'} onChange={e=>onChange(e.target.checked?{field:c.id,mode:'missing',values:[]}:undefined)}/>Missing only</label>
    {rule&&<button className="link" onClick={()=>onChange()}>Remove filter</button>}
  </div></details>
}
export function Filters({columns,value,change}:{columns:Column[],value:Group,change:(v:Group)=>void}){
  return <div className="filters">
    <div className="flex justify-between items-center mb-3"><h3 className="flex gap-2 items-center"><Icon name="filter"/>Filters</h3><button className="link" onClick={()=>change(empty())}>Reset</button></div>
    {value.items.length>1&&<Select label="Combine filters" value={value.join} choices={{and:'Match all (AND)',or:'Match any (OR)'}} onChange={join=>change({...value,join:join as Group['join']})}/>}
    {columns.map(c=><Field key={c.id} c={c} rule={value.items.find(r=>r.field===c.id)}
       onChange={r=>{const items=value.items.filter(a=>a.field!==c.id);if(r)items.push(r);change({...value,items})}}/>)}
  </div>
}
