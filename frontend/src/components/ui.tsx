import {useEffect,useRef,type ReactNode} from 'react'
const icons={
  home:'M3 10 12 3l9 7v11h-6v-7H9v7H3z',
  moon:'M21 13a9 9 0 0 1-10-10 9 9 0 1 0 10 10Z',
  sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5',
  recent:'M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v5l3 2',
  arrow:'M5 12h14m-6-6 6 6-6 6',
  sample:'M12 5l2.5 7L21 14l-6.5 2L12 23l-2.5-7L3 14l6.5-2zM5 2v6M2 5h6M19 2v5M16.5 4.5h5',
  scatter:'M3 3v18h18M7 15h.1M10 10h.1M15 13h.1M19 5h.1M16 8h.1M8 17h.1',

  download:'M12 3v12m-5-5 5 5 5-5M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3',
  upload:'M12 16V3m-5 5 5-5 5 5M4 14v5a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5',
  grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  table:'M3 4h18v16H3zM3 10h18M3 15h18M10 4v16',
  filter:'M3 6h5m4 0h9M3 12h11m4 0h3M3 18h3m4 0h11M8 4v4h4V4zM14 10v4h4v-4zM6 16v4h4v-4z',
  plus:'M5 12h14M12 5v14',close:'M6 6l12 12M18 6 6 18',down:'m6 9 6 6 6-6',
  calc:'M5 3h14v18H5zM8 7h8M9 11h.1M12 11h.1M15 11h.1M9 15h.1M12 15h.1M15 15h.1M9 18h.1M12 18h.1M15 18h.1',
  db:'M3 6a9 3 0 1 0 18 0 9 3 0 1 0-18 0v12a9 3 0 0 0 18 0V6M3 12a9 3 0 0 0 18 0',
  edit:'M4 16 16 4q2-2 4 0t0 4L8 20l-5 1zM14 6l4 4',
  line:'M3 3v18h18M7 15l4-5 4 3 6-8',bar:'M5 20v-7M12 20V4M19 20V9',
  pie:'M10 3a9 9 0 1 0 11 11H10zM14 2v8h8a9 9 0 0 0-8-8',
  kpi:'M3 5h18v14H3zM7 12h10',box:'m12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5M12 12v10',
  rows:'M4 5h16v5H4zM4 14h16v5H4z',reset:'M4 10a8 8 0 1 1 1 7M4 4v6h6',
}
export function Icon({name,size=17}:{name:keyof typeof icons,size?:number}){
  return <svg aria-hidden width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={name==='scatter'?2.5:1.8} strokeLinecap="round" strokeLinejoin="round"><path d={icons[name]}/></svg>
}
export function Modal({title,close,children,wide=false}:{title:string,close:()=>void,children:ReactNode,wide?:boolean}){
  const ref=useRef<HTMLDialogElement>(null)
  useEffect(()=>{const d=ref.current!;d.showModal();return ()=>d.close()},[])
  return <dialog ref={ref} onCancel={event=>{event.preventDefault();close()}} aria-label={title} className={wide?'wide':''}>
    <div className="flex items-center justify-between mb-5"><h2>{title}</h2><button className="quiet" onClick={close} aria-label="Close"><Icon name="close"/></button></div>
    {children}</dialog>
}
export function Select({label,value,choices,onChange}:{label:string,value:string,choices:Record<string,string>,onChange:(v:string)=>void}){
  return <label>{label}<select value={value} onChange={e=>onChange(e.target.value)}>{Object.entries(choices).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
}
export function Table({headers,rows}:{headers:string[],rows:(string|number|null)[][]}){
  return <div className="scroll"><table><thead><tr>{headers.map((v,i)=><th key={i}>{v}</th>)}</tr></thead><tbody>{rows.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j} title={String(v??'Missing')}>{v??'—'}</td>)}</tr>)}</tbody></table></div>
}
