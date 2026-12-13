import type {Options,Profile,Analysis,Chart,Result} from '../types'
import {useEffect,useState} from 'react'

const token=localStorage.getItem('ops-session')||Array.from(crypto.getRandomValues(new Uint8Array(32)),v=>v.toString(16).padStart(2,'0')).join('')
localStorage.setItem('ops-session',token)
async function send(path:string,body?:FormData|string,signal?:AbortSignal){
  const response=await fetch('/api/v1/'+path,{method:body?'POST':'GET',body,signal,
    headers:{'X-Ops-Session':token,...(typeof body==='string'?{'Content-Type':'application/json'}:{})}})
  if(!response.ok)throw new Error((await response.json()).error||'Request failed. Please retry.')
  return response
}
async function request<T>(path:string,body?:FormData|string,signal?:AbortSignal):Promise<T>{
  return (await send(path,body,signal)).json()
}
export async function downloadOriginal({id,name}:Profile){
  const response=await send('datasets/'+id+'/original')
  const url=URL.createObjectURL(await response.blob())
  const link=document.createElement('a')
  link.href=url
  link.download=name
  link.click()
  setTimeout(()=>URL.revokeObjectURL(url),30000)
}
export function assistantRequest<T>(id:string,thread?:string,body?:object){
  return request<T>('datasets/'+id+'/assistant'+(thread?'/'+encodeURIComponent(thread):''),body?JSON.stringify(body):undefined)
}
export function upload(file:File,options:Options){
  const body=new FormData()
  body.append('file',file);body.append('options',JSON.stringify(options))
  return request<Profile|{sheets:string[]}>('import',body)
}
export function renameColumns(id:string,labels:Record<string,string>,calculationNames:string[]){
  return request<Profile>('datasets/'+id+'/labels',JSON.stringify({labels,calculation_names:calculationNames}))
}
export const reopen=(id:string)=>request<Profile>('datasets/'+id)
export function queryChart({id,filters,formulas}:Analysis,chart:Chart){
  return request<Result>('datasets/'+id+'/query',JSON.stringify({filters,formulas,chart}))
}
export function useQuery({id,filters,formulas}:Analysis,chart?:Chart){
  const [result,setResult]=useState<Result>()
  const [error,setError]=useState('')
  const [attempt,setAttempt]=useState(0)
  const body=JSON.stringify({filters,formulas,chart})
  useEffect(()=>{
    const controller=new AbortController()
    setError('');setResult(undefined)
    const timer=setTimeout(()=>request<Result>('datasets/'+id+'/query',body,controller.signal)
      .then(data=>{if(!controller.signal.aborted)setResult(data)})
      .catch(e=>{if(!controller.signal.aborted)setError(e.message)}),160)
    return ()=>{controller.abort();clearTimeout(timer)}
  },[id,body,attempt])
  return {result,error,retry:()=>setAttempt(n=>n+1)}
}
