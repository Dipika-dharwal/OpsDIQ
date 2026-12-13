export const kinds=['number','category','date','datetime','boolean','identifier','text'] as const
export type Kind=typeof kinds[number]
export type Mode='in'|'range'|'exact'|'contains'|'missing'
export type Column={original_name?:string|null,id:string,name:string,kind:Kind,inferred:Kind,unique:number,missing:number,invalid:number,stats:string,control:Mode,choices:string[]}
export type Profile={name:string,id:string,sheet:string|null,sheets:string[],header:number,rows:number,duplicates:number,columns:Column[],warnings:string[],preview:string[][]}
export type Options={sheet?:string,header?:number,types?:Record<string,Kind>,labels?:Record<string,string>,publish?:boolean}
export type Filter={field:string,mode:Mode,values:string[]}
export type Group={join:'and'|'or',items:Filter[]}
export const empty=():Group=>({join:'and',items:[]})
export type Formula={id:string,name:string,left:string,right:string,op:'+'|'-'|'*'|'/'|'percent',precision:number}
export const charts={bar:'Bar Chart',line:'Line Chart',pie:'Donut Chart',scatter:'Scatter Plot',table:'Data Table',kpi:'KPI Card'}
export const aggs={count:'Count rows',distinct:'Distinct count',sum:'Sum',average:'Average',min:'Minimum',max:'Maximum',median:'Median'}
export type Chart={kind:keyof typeof charts,title:string,x?:string,y?:string,agg:keyof typeof aggs,local:Group}
export type Result={rows:(number|string|null)[][],count:number,labels:string[],total:number,warnings:string[],precision:number,keys:string[]}
export type Analysis={metrics?:Chart[],id:string,filters:Group,formulas:Formula[],columns:Column[]}
