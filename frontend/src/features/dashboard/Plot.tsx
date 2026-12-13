import {useEffect,useRef,useState} from 'react'
import type {Data,Layout,PlotlyHTMLElement} from 'plotly.js'
import type {Chart,Result} from '../../types'

const colors=['#5755da','#18ad9a','#ffad55','#6aa9f8','#dc76a8','#a788ed']
const safe=(v:unknown)=>String(v??'(missing)').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
export function Plot({r,c,select}:{r:Result,c:Chart,select:(v:string|null)=>void}){
  const div=useRef<HTMLDivElement>(null)
  const [failed,setFailed]=useState(false)
  const click=useRef(select)
  click.current=select
  useEffect(()=>{
    const el=div.current!
    let stopped=false
    let cleanup=()=>{}
    void import('plotly.js-dist-min').then(async({default:P})=>{
      if(stopped)return
      const pie=c.kind==='pie'
      const labels=r.rows.map(row=>safe(row[0]))
      const short=labels.map(s=>s.match(/^\d{4}-\d\d-01$/)&&labels.every(v=>v.startsWith(s.slice(0,4))&&v.endsWith('-01'))?new Date(s+'T12:00:00').toLocaleString('en-US',{month:'short'}):s.length>18?s.slice(0,16)+'…':s)
      const x=labels.map((_,i)=>i)
      const y=r.rows.map(a=>a[1] as number)
      const trace:Data=pie?{
        type:'pie',labels,values:y,hole:.67,sort:false,direction:'clockwise',textinfo:'percent',textposition:'inside',
        marker:{colors,line:{color:'#fff',width:3}},hovertemplate:'%{label}<br>%{value:,}<extra></extra>',
      }:{
        x,y,type:c.kind==='bar'?'bar':'scatter',mode:'lines+markers',
        line:{color:colors[0],width:3},marker:c.kind==='bar'?{color:'#7774e9'}:{color:'white',line:{width:2,color:colors[0]},size:7},
        fill:c.kind==='line'?'tozeroy':'none',fillcolor:'rgba(88,84,215,.09)',
        text:labels,hovertemplate:'%{text}<br>%{y:,}<extra></extra>'
      }
      const stride=Math.ceil(labels.length/12)
      const layout:Partial<Layout>={
        autosize:true,showlegend:false,margin:pie?{l:3,r:3,t:3,b:3}:{l:44,r:14,t:12,b:42},
        font:{family:'system-ui',size:11,color:'#667189'},paper_bgcolor:'transparent',plot_bgcolor:'transparent',
        xaxis:{range:c.kind==='line'?[-.2,x.length-.8]:undefined,tickmode:'array',tickvals:x.filter(i=>i%stride===0),ticktext:short.filter((_,i)=>i%stride===0),showgrid:false,zeroline:false,automargin:true,fixedrange:true},
        yaxis:{rangemode:'tozero',gridcolor:'#ebedf5',zeroline:false,nticks:6,automargin:true,fixedrange:true},
        hoverlabel:{bgcolor:'#232742',font:{color:'#fff'}}
      }
      const g:PlotlyHTMLElement=await P.newPlot(el,[trace],layout,{displayModeBar:false,responsive:true,displaylogo:false})
      if(stopped){P.purge(el);return}
      g.on('plotly_click',ev=>{const point=ev.points[0];if(point){const v=r.rows[point.pointNumber]?.[0];click.current(v==null?null:String(v))}})
      const resize=new ResizeObserver(()=>{if(el.clientWidth)void P.Plots.resize(el)})
      resize.observe(el)
      cleanup=()=>{resize.disconnect();P.purge(el)}
    }).catch(()=>{if(!stopped)setFailed(true)})
    return ()=>{stopped=true;cleanup()}
  },[r,c.kind])
  return <div className={c.kind==='pie'?'donut-layout':''}>
    <div ref={div} className="plot" role="img" aria-label={c.title}/>
    {failed&&<p role="alert">Chart unavailable. Open values below.</p>}
    {c.kind==='pie'&&<div className="legend">{r.rows.map(([k,v],i)=><button key={i} onClick={()=>select(k==null?null:String(k))}><i style={{background:colors[i%colors.length]}}/><span>{String(k??'Missing')}</span><strong>{v?.toLocaleString('en-US',{maximumFractionDigits:r.precision})}</strong></button>)}</div>}
  </div>
}
