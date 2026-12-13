export class GraphUnavailable extends Error {}

const width=800
const scale=2

function canvas(height:number){
  const surface=document.createElement('canvas')
  surface.width=width*scale
  surface.height=height*scale
  const ctx=surface.getContext('2d')
  if(!ctx)throw Error('Canvas unavailable')
  ctx.scale(scale,scale)
  ctx.fillStyle='#fff'
  ctx.fillRect(0,0,width,height)
  return ctx
}

function png(surface:HTMLCanvasElement){
  return new Promise<Blob>((resolve,reject)=>surface.toBlob(
    blob=>blob?resolve(blob):reject(Error('Image unavailable')),'image/png'))
}

async function chartImage(card:HTMLElement){
  const plot=card.querySelector<HTMLElement>('.plot[data-ready]')
  if(!plot)throw Error('Chart unavailable')
  const title=card.querySelector('h3')!.textContent
  const subtitle=card.querySelector('small')!.textContent
  const legend=Array.from(card.querySelectorAll('.legend button'),entry=>({
    color:entry.querySelector('i')!.style.backgroundColor,
    label:entry.querySelector('span')!.textContent,
    value:entry.querySelector('strong')!.textContent
  }))
  const height=Math.max(300,legend.length*25)
  const ctx=canvas(height+100)
  ctx.fillStyle='#182235'
  ctx.font='bold 20px "Inter Variable", system-ui'
  ctx.fillText(title,24,33,width-48)
  ctx.fillStyle='#525c71'
  ctx.font='14px "Inter Variable", system-ui'
  ctx.fillText(subtitle,24,57,width-48)

  const {default:Plotly}=await import('plotly.js-dist-min')
  const image=new Image()
  const plotWidth=legend.length?360:width-48
  image.src=await Plotly.toImage(plot,{format:'png',width:plotWidth,height:300,scale})
  await image.decode()
  ctx.drawImage(image,24,76+(height-300)/2,plotWidth,300)
  legend.forEach(({color,label,value},i)=>{
    const y=76+(height-legend.length*25)/2+i*25
    ctx.fillStyle=color
    ctx.fillRect(410,y+7,10,10)
    ctx.fillStyle='#343a50'
    ctx.textAlign='left'
    ctx.fillText(label,430,y+17,220)
    ctx.textAlign='right'
    ctx.fillText(value,width-24,y+17,110)
  })
  return {title,surface:ctx.canvas}
}

type ChartImage=Awaited<ReturnType<typeof chartImage>>

function calculationRow(cards:HTMLElement[]):ChartImage{
  const ctx=canvas(160)
  const gap=12
  const cardWidth=(width-48-gap*(cards.length-1))/cards.length
  const labels=cards.map((card,index)=>{
    const title=card.querySelector('h3')!.textContent
    const value=card.querySelector('.value')!.textContent
    const subtitle=card.querySelector('small')!.textContent
    const x=24+index*(cardWidth+gap)
    const limit=cardWidth-32
    ctx.beginPath()
    ctx.roundRect(x,20,cardWidth,120,12)
    ctx.fillStyle='#F5F7FA'
    ctx.fill()
    ctx.fillStyle=['#6554D9','#18A999','#E6AC55'][index%3]!
    ctx.beginPath()
    ctx.arc(x+20,48,4,0,Math.PI*2)
    ctx.fill()
    ctx.fillStyle='#343a50'
    ctx.font='600 15px "Inter Variable", system-ui'
    ctx.fillText(title,x+32,53,limit-16)
    ctx.fillStyle='#182235'
    ctx.font='bold 29px "Inter Variable", system-ui'
    ctx.fillText(value,x+16,91,limit)
    ctx.fillStyle='#525c71'
    ctx.font='13px "Inter Variable", system-ui'
    ctx.fillText(subtitle,x+16,117,limit)
    return title+' '+value
  })
  return {title:labels.join(' · '),surface:ctx.canvas}
}

async function stackImages(images:ChartImage[]){
  const ctx=canvas(images.reduce((sum,item)=>sum+item.surface.height/scale,0))
  let top=0
  for(const {surface} of images){
    const height=surface.height/scale
    ctx.drawImage(surface,0,top,width,height)
    if(top){
      ctx.fillStyle='#e1e5ef'
      ctx.fillRect(24,top,width-48,1)
    }
    top+=height
  }
  return png(ctx.canvas)
}

async function wordFile(images:ChartImage[]){
  const {Document,ImageRun,Paragraph,Packer}=await import('docx')
  const children=await Promise.all(images.map(async({title,surface})=>{
    const data=await (await png(surface)).arrayBuffer()
    return new Paragraph({children:[new ImageRun({
      data,type:'png',altText:{name:title,title,description:title},
      transformation:{width:600,height:Math.round(600*surface.height/surface.width)}
    })]})
  }))
  return Packer.toBlob(new Document({sections:[{children}]}))
}

async function excelFile(images:ChartImage[]){
  const {default:ExcelJS}=await import('exceljs')
  const workbook=new ExcelJS.Workbook()
  const sheet=workbook.addWorksheet('Dashboard',{
    views:[{showGridLines:false}],
    properties:{defaultRowHeight:15},
    pageSetup:{fitToPage:true,fitToWidth:1,fitToHeight:0}
  })
  // Excel's 15-point rows are 20 pixels at 96 dpi. Leave one row between charts.
  let row=1
  for(const {surface} of images){
    const buffer=await (await png(surface)).arrayBuffer()
    const id=workbook.addImage({buffer,extension:'png'})
    const height=surface.height/scale
    sheet.addImage(id,{tl:{col:0,row},ext:{width,height}})
    row+=Math.ceil(height/20)+1
  }
  sheet.pageSetup.printArea='A1:M'+row
  return new Blob([await workbook.xlsx.writeBuffer()],{
    type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
  })
}

const writers={png:stackImages,docx:wordFile,xlsx:excelFile}
export type GraphFormat=keyof typeof writers

export async function exportGraphs(tiles:HTMLElement,format:GraphFormat){
  const cards=Array.from(tiles.querySelectorAll<HTMLElement>('article:is(.line,.bar,.pie,.scatter)'))
  const metrics=Array.from(tiles.querySelectorAll<HTMLElement>('article.kpi'))
  if(!cards.length&&!metrics.length)throw new GraphUnavailable('Show a KPI card or graph to export.')
  if(metrics.some(card=>!card.querySelector('.value'))){
    throw new GraphUnavailable('Wait for all visible KPI cards to load or resolve any errors before exporting.')
  }
  if(cards.some(card=>!card.querySelector('.plot[data-ready]'))){
    throw new GraphUnavailable('Wait for each visible graph to load, or hide graphs with no data and try again.')
  }
  const images:ChartImage[]=[]
  for(let i=0;i<metrics.length;i+=3)images.push(calculationRow(metrics.slice(i,i+3)))
  images.push(...await Promise.all(cards.map(chartImage)))
  const blob=await writers[format](images)
  const link=document.createElement('a')
  link.href=URL.createObjectURL(blob)
  link.download='OpsDIQ-dashboard.'+format
  link.click()
  setTimeout(()=>URL.revokeObjectURL(link.href),30000)
}
