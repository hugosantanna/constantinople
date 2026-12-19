import { maxBytes,parseWalk,inspectWalk,pairFrame,walkReport } from './walk-data.mjs'
import { drawWalk,drawTrace } from './walk-trace.mjs'

const $=id=>document.getElementById(id)
const pt=new URLSearchParams(location.search).get('lang')==='pt'
const t=(en,br)=>pt?br:en
const names={
  title:t('Walk inspector','Análise do passeio'),play:t('Game','Jogo'),
  open:t('Open walk · A','Abrir passeio · A'),compare:t('Compare · B','Comparar · B'),
  swap:t('Swap A and B','Trocar A e B'),local:t('Local files only. Nothing is uploaded.','Apenas arquivos locais. Nada é enviado.'),
  begin:t('Where did the camera pull in?','Onde a câmera se aproximou?'),
  instructions:t('Open frames.csv from a packaged Unreal walk recorded with -LiveTiming. Drop a second walk on the page to compare the same turn.','Abra o arquivo frames.csv de um passeio gravado no jogo Unreal com -LiveTiming. Arraste outro passeio para comparar a mesma curva.'),
  label:t('label','nome'),route:t('Route','Percurso'),
  compareHow:t('Choose a slow frame or a sudden camera change. The map, timeline and frame readings move together. Earlier walks without camera data still show timings.','Escolha um quadro lento ou uma mudança brusca da câmera. O mapa, o gráfico e as leituras avançam juntos. Passeios antigos sem os dados da câmera ainda mostram os tempos.'),
  leg:t('Leg','Trecho'),above:t('Slower than','Acima de'),worst:t('Slowest frame','Mais lento'),
  snap:t('Largest pull-in','Maior aproximação'),near:t('Closest view','Mais perto'),report:t('Export JSON','Exportar JSON'),
  selected:t('Position and yaw','Posição e direção'),slow:t('Over budget','Acima do limite'),
  change:t('Pull-in over 16 cm','Aproximação acima de 16 cm'),frame:t('Frame readings','Leituras do quadro'),
  time:t('Along the walk','Ao longo do passeio'),plot:t('Plot','Série'),
  note:t('The opening and final legs are excluded as in measure.py. Time runs left to right. Milliseconds use a logarithmic scale to keep brief hitches visible. CPU and GPU counters can trail the frame. Use them as clues when investigating a stall.',
    'O início e o fim ficam de fora como em measure.py. O tempo avança da esquerda para a direita. A escala logarítmica em milissegundos mantém os picos visíveis. Os contadores de CPU e GPU podem ter atraso. Use-os como pistas ao investigar uma pausa.'),
  unknown:t('No matching leg in B.','O trecho não existe em B.'),
  format:t('Choose a numeric frames.csv from a Regia walk.','Escolha o frames.csv numérico de um passeio no Regia.'),
  size:t('Choose a complete CSV under 48 MiB with at most 320,000 frames.','Escolha um CSV completo com menos de 48 MiB e até 320 mil quadros.'),
  interval:t('This capture has no timed walk between its first and last stops.','Não há percurso cronometrado entre a primeira e a última parada.'),
  sequence:t('Check the order of the times and legs in this walk.','Confira a ordem dos tempos e trechos do passeio.'),
  far:t('The nearest sample on this leg is over 2 m away. Check that both walks follow the same route.','A amostra mais próxima deste trecho está a mais de 2 m. Verifique se os dois passeios seguem o mesmo percurso.'),
  already:t('A shows the selected walk. B follows the same leg and nearest position.','A mostra o passeio selecionado. B segue o mesmo trecho e a posição mais próxima.')
}
const plots={
  frame_ms:t('Frame · ms','Quadro · ms'),arm_cm:t('Arm · cm','Distância · cm'),
  view_pitch:t('Pitch · °','Inclinação · °'),side_cm:t('Offset · cm','Lateral · cm'),
  gpu_ms:'GPU · ms',game_ms:t('Game · ms','Jogo · ms'),render_ms:t('Render · ms','Renderização · ms'),rhi_ms:'RHI · ms',
  draws:t('Draw calls','Chamadas de desenho'),resident_mib:t('Resident · MiB','Residente · MiB')
}
document.documentElement.lang=pt?'pt-BR':'en'
document.title=names.title+' · Constantinople 1150'
for(const node of document.querySelectorAll('[data-t]')) node.textContent=names[node.dataset.t]
$('lang').href='?lang='+(pt?'en':'pt')
$('lang').textContent=pt?'EN':'PT-BR'
$('cursor').setAttribute('aria-label',names.frame)
$('prev').setAttribute('aria-label',t('Previous frame','Quadro anterior'))
$('next').setAttribute('aria-label',t('Next frame','Próximo quadro'))
const fmt=(value,decimals=2)=>value==null?'—':value.toFixed(decimals).replace('.',pt?',':'.')
const threshold=()=>Number($('target').value)
let a,b,range,stats,frame,mapping,timing,queued=0
const mobile=matchMedia('(max-width:760px)')
const metric=(n,label,left,right)=>[label,fmt(left,n),fmt(right,n)]
const status=(text,error=false)=>{
  $('status').classList.toggle('error',error)
  $('status').textContent=text
}
function summary() {
  const other=b && (range===a ? b : b.legs.get(a.fields.leg[range.start]))
  const ref=other && inspectWalk(b,other,threshold())
  const rows=[
    [names.route,'A',b?'B':''],
    metric(0,t('Frames','Quadros'),stats.frames,ref?.frames),
    metric(2,'FPS',stats.fps,ref?.fps),
    metric(2,'P95 · ms',stats.p95,ref?.p95),
    metric(2,'P99 · ms',stats.p99,ref?.p99),
    metric(2,t('Peak · ms','Pico · ms'),stats.max,ref?.max),
    metric(2,'GPU · ms',stats.gpu,ref?.gpu),
    metric(0,names.slow,stats.slow,ref?.slow)
  ]
  const parts=[]
  for(let i=0;i<rows.length;i++) for(let j=0;j<(b?3:2);j++) {
    const item=document.createElement(i===0?'b':j===0?'span':'strong')
    item.style.gridRow=1+(mobile.matches?i:j)
    item.style.gridColumn=1+(mobile.matches?j:i)
    item.textContent=rows[i][j]
    if (j===2) item.className='other'
    parts.push(item)
  }
  $('stats').replaceChildren(...parts)
}
function readings() {
  const sample=b && pairFrame(a,b,frame)
  const reading=(f,i)=>{
    const field=(key,n=2)=>fmt(f[key]?.[i],n)
    const vector=keys=>keys.map(k=>field(k)).join('   /   ')
    return [
      (i+2)+'  ·  '+field('leg',0),
      field('seconds',3)+' s',
      field('frame_ms',3)+' ms',
      vector(['game_ms','render_ms','rhi_ms']),
      field('gpu_ms')+' ms',
      vector(['x','y','z']),
      vector(['yaw','view_pitch']),
      vector(['arm_cm','side_cm']),
      f.body?field('body',0)+'  /  '+field('focus',0):'—',
      field('wanting',0)+'  /  '+field('pending_psos',0)
    ]
  }
  const labels=[t('CSV row · Leg','Linha · Trecho'),t('Run time','Tempo total'),
    t('Frame','Quadro'),t('Game / Render / RHI · ms','Jogo / Render. / RHI · ms'),
    'GPU','X / Y / Z · m',t('Yaw / Pitch · °','Direção / Inclinação · °'),
    t('Arm / Offset · cm','Distância / Lateral · cm'),t('Body / Focus','Corpo / Foco'),t('Streaming / PSOs','Recursos / PSOs')]
  const x=reading(a.fields,frame),y=sample && reading(b.fields,sample.index)
  const fragment=document.createDocumentFragment()
  for(let i=0;i<labels.length;i++) for(const [j,value] of [labels[i],x[i],y?.[i]??(b?'—':'')].entries()) {
    const node=document.createElement('span')
    node.textContent=value
    if (j===0) node.className='sample-name'
    fragment.append(node)
  }
  $('sample').classList.toggle('duo',Boolean(b))
  $('sample').replaceChildren(fragment)
  $('row').textContent=b?'A   /   B':'A'
  $('match').textContent=!b?t('Open B to find the same spot in another run.','Abra B para localizar a mesma posição em outro passeio.'):
    !sample?names.unknown:sample.distance>2?names.far:
    t('Separation ','Distância entre amostras ')+fmt(sample.distance,3)+' m'
}
function redraw() {
  if (!a || $('desk').hidden) return
  mapping=drawWalk($('map'),a,range,frame,threshold())
  timing=drawTrace($('plot'),a,range,frame,$('chart').value,threshold())
  $('scale').textContent=t('Grid ','Grade ')+fmt(mapping.gridMetres,0)+' m'
}
function go(index) {
  frame=Math.max(range.start,Math.min(range.end-1,index))
  $('cursor').value=frame
  $('seconds').textContent=fmt(a.fields.seconds[frame],3)+' s'
  $('prev').disabled=frame===range.start
  $('next').disabled=frame===range.end-1
  readings()
  redraw()
}
function selectRange(reset=true) {
  range=a.legs.get(Number($('leg').value))||a
  stats=inspectWalk(a,range,threshold())
  $('cursor').min=range.start
  $('cursor').max=range.end-1
  $('retract').disabled=!stats.retract?.amount
  $('close').disabled=stats.shortest==null
  $('changes').hidden=!a.fields.arm_cm
  summary()
  go(reset?stats.worst:frame)
}
function setup(reset=true) {
  const previous=reset?'':$('leg').value
  const chart=$('chart').value
  $('empty').hidden=true
  $('desk').hidden=false
  $('compare').disabled=false
  $('swap').hidden=!b
  $('leg').replaceChildren(new Option(t('Full walk','Passeio inteiro'),''),
    ...[...a.legs.keys()].map(n=>new Option(names.leg+' '+n,n)))
  $('leg').value=previous
  $('chart').replaceChildren(...Object.keys(plots).filter(k=>a.fields[k]).map(k=>new Option(plots[k],k)))
  $('chart').value=a.fields[chart]?chart:'frame_ms'
  status(b?names.already:names.local)
  selectRange(reset)
}
async function read(file) {
  if (file.size>=maxBytes) throw Error('size')
  return parseWalk(await file.text())
}
let revision=0
async function load(files,reference=false) {
  if (!files.length) return
  const rev=++revision
  status(t('Reading the walk…','Lendo o passeio…'))
  try {
    const first=await read(files[0])
    const other=files.length>1?await read(files[1]):null
    if (rev!==revision) return
    if (reference && a && !other) {
      b=first
      setup(false)
    } else {
      a=first
      b=other
      setup()
    }
  } catch(error) {
    if (rev===revision) status(names[error.message]||names.format,true)
  }
}
for(const [button,id] of [['load','fileA'],['compare','fileB']]) {
  $(button).onclick=()=>$(id).click()
  $(id).onchange=()=>{
    const files=Array.from($(id).files)
    $(id).value=''
    load(files,id==='fileB')
  }
}
document.addEventListener('dragover',event=>{
  event.preventDefault()
  document.body.classList.add('over-file')
})
document.addEventListener('dragleave',event=>{
  if (!event.relatedTarget) document.body.classList.remove('over-file')
})
document.addEventListener('drop',event=>{
  event.preventDefault()
  document.body.classList.remove('over-file')
  load(Array.from(event.dataTransfer.files),Boolean(a))
})
$('swap').onclick=()=>{
  const match=pairFrame(a,b,frame),leg=$('leg').value
  const old=a
  a=b
  b=old
  setup()
  if (match) {
    $('leg').value=leg
    selectRange()
    go(match.index)
  }
}
$('leg').onchange=()=>selectRange()
$('target').onchange=()=>selectRange(false)
$('chart').onchange=redraw
$('worst').onclick=()=>{ $('chart').value='frame_ms';go(stats.worst) }
$('retract').onclick=()=>{ $('chart').value='arm_cm';go(stats.retract.index) }
$('close').onclick=()=>{ $('chart').value='arm_cm';go(stats.shortest) }
$('prev').onclick=()=>go(frame-1)
$('next').onclick=()=>go(frame+1)
$('cursor').oninput=event=>go(event.target.valueAsNumber)
for(const id of ['map','plot']) {
  const node=$(id)
  const locate=event=>{
    const rect=node.getBoundingClientRect()
    const index=(id==='map'?mapping:timing).find(event.clientX-rect.left,event.clientY-rect.top)
    cancelAnimationFrame(queued)
    queued=requestAnimationFrame(()=>go(index))
  }
  node.onpointerdown=event=>{
    node.setPointerCapture(event.pointerId)
    locate(event)
  }
  node.onpointermove=event=>{ if (node.hasPointerCapture(event.pointerId)) locate(event) }
}
window.addEventListener('resize',()=>{if (a) {summary();redraw()}})
$('report').onclick=()=>{
  const data=walkReport(a,range,frame,threshold(),b)
  const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}))
  const link=document.createElement('a')
  link.download='regia-leg-'+data.selected.sample.leg+'-row-'+(frame+2)+'.json'
  link.href=url
  link.click()
  setTimeout(()=>URL.revokeObjectURL(url),1000)
}
