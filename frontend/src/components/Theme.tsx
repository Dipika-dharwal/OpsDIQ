import {createContext,useContext,useLayoutEffect,useState,type ReactNode} from 'react'
import {Icon} from './ui'

type Mode='light'|'dark'
const preference='ops-theme'
const Theme=createContext<{mode:Mode,change:(mode:Mode)=>void}|null>(null)

export function ThemeProvider({children}:{children:ReactNode}){
  const [mode,setMode]=useState<Mode>(()=>{
    const saved=localStorage.getItem(preference)
    if(saved==='dark'||saved==='light')return saved
    return window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'
  })
  useLayoutEffect(()=>{document.documentElement.dataset.theme=mode},[mode])
  function change(next:Mode){
    setMode(next)
    localStorage.setItem(preference,next)
  }
  return <Theme.Provider value={{mode,change}}>{children}</Theme.Provider>
}

export function ThemeToggle(){
  const {mode,change}=useContext(Theme)!
  const next=mode==='light'?'dark':'light'
  const label='Switch to '+next+' mode'
  return <button type="button" className="theme-toggle" title={label} aria-label={label} onClick={()=>change(next)}>
    <Icon name={next==='dark'?'moon':'sun'} size={18}/>
  </button>
}
