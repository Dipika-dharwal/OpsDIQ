import {useState,type RefObject} from 'react'
import {Icon,Modal} from '../../components/ui'
import {exportGraphs,GraphUnavailable,type GraphFormat} from './graphFiles'

export function Export({tiles,enabled}:{tiles:RefObject<HTMLElement|null>,enabled:boolean}){
  const [open,setOpen]=useState(false)
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  async function download(format:GraphFormat){
    if(!tiles.current||busy)return
    setBusy(true)
    setError('')
    try{
      await exportGraphs(tiles.current,format)
      setOpen(false)
    }catch(e){
      setError(e instanceof GraphUnavailable?e.message:'Could not export the dashboard. Please try again.')
    }finally{setBusy(false)}
  }
  return <>
    <button className="export" disabled={!enabled} title={enabled?'Download visible KPI cards and graphs':'Show a KPI card or graph to export'}
      onClick={()=>{setError('');setOpen(true)}}><Icon name="download"/>Export</button>
    {open&&<Modal title="Export dashboard" close={()=>{if(!busy)setOpen(false)}}>
      <div className="stack">
        <p>Includes visible KPI cards and charts with your current filters applied.</p>
        <button disabled={busy} onClick={()=>void download('png')}>Image (.png)</button>
        <button disabled={busy} onClick={()=>void download('docx')}>Word (.docx)</button>
        <button disabled={busy} onClick={()=>void download('xlsx')}>Excel (.xlsx)</button>
        {busy&&<p role="status">Preparing dashboard…</p>}
        {error&&<p role="alert">{error}</p>}
      </div>
    </Modal>}
  </>
}
