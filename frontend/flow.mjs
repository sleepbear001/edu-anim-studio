export const stages=['知识解析','分镜脚本','配音与字幕','动画渲染','资源合成']
export function stageIndex(percent){
 return [15,35,55,85,101].findIndex(end=>percent<end)
}
export function clock(seconds){
 const n=Math.floor(seconds)
 return [Math.floor(n/60),n%60].map(v=>String(v).padStart(2,'0')).join(':')
}
export function verdicts(approved,index,ok){
 const next=new Set(approved)
 if(ok)next.add(index)
 else next.delete(index)
 return next
}
export function nextPending(scenes,approved,start){
 for(let i=1;i<=scenes.length;i++){
  const ix=(start+i)%scenes.length
  if(!approved.has(ix))return ix
 }
 return -1
}
export function renderFlags(job){
 return {regenerate_audio:job==='audio',regenerate_manim_code:job==='ai',rerender_video:job!=='audio'}
}
export function visibleScenes(scenes,approved,filter){
 return scenes.map((_,i)=>i).filter(i=>filter==='全部'||approved.has(i)===(filter==='已确认'))
}
