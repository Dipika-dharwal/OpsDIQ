import {useState} from 'react'
import {Modal,Select} from '../../components/ui'
import {Filters} from '../filters/Filters'
import {aggs,charts,type Analysis,type Chart} from '../../types'
import {useQuery} from '../../services/api'
export function Editor({ctx,value,save,close,remove}:{ctx:Analysis,value:Chart,save:(v:Chart)=>void,close:()=>void,remove:()=>void}){
  const [c,set]=useState(value)
  const {error,result}=useQuery(ctx,c)
  const opts=(numeric=false)=>Object.fromEntries(ctx.columns.filter(f=>!numeric||f.kind==='number').map(f=>[f.id,f.name]))
  return <Modal title={'Edit '+charts[c.kind].toLowerCase()} close={close}>
    <div className="stack">
      <label>Chart title<input value={c.title} maxLength={100} onChange={e=>set({...c,title:e.target.value})}/></label>
      {c.kind!=='table'&&<>
        {c.kind!=='kpi'&&<Select label="Group by / X axis" value={c.x||''} choices={opts()} onChange={x=>set({...c,x})}/>}
        <Select label="Aggregation" value={c.agg} choices={aggs} onChange={agg=>{
          const choices=opts(agg!=='distinct')
          set({...c,agg:agg as Chart['agg'],y:c.y&&choices[c.y]?c.y:Object.keys(choices)[0]})
        }}/>
        {c.agg!=='count'&&<Select label="Measure / Y axis" value={c.y||''} choices={opts(c.agg!=='distinct')} onChange={y=>set({...c,y})}/>}
      </>}
      <details><summary>Chart filters ({c.local.items.length})</summary><Filters columns={ctx.columns} value={c.local} change={local=>set({...c,local})}/></details>
      {error?<p role="alert">{error}</p>:<small>{result?result.count+' records after filters':'Checking…'}</small>}
      <div className="flex justify-between"><button className="danger" onClick={remove}>Remove view</button><button className="primary" disabled={!result||!c.title.trim()} onClick={()=>save(c)}>Apply changes</button></div>
    </div>
  </Modal>
}
