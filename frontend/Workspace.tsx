import React,{useEffect,useRef,useState} from 'react'
import {visibleScenes,stages,stageIndex,clock,formatRemaining,estimateRemaining} from './flow.mjs'
import type {Project} from './Film'

export function Brand(){
 return <b className="brand"><svg width="30" height="30" viewBox="0 0 32 32"><path fill="#5443ea" d="M3 2 L30 16 3 30Z"/><path fill="#9894ff" d="M3 2L16 9 3 16Z"/><path fill="white" d="M10 11L20 16 10 21Z"/></svg>EduAnim <span>Studio</span></b>
}
export function Surface({step=6}:{step?:number}){
 const point=(u:number,v:number)=>[320+210*u-112*v,303+54*v+22*u-165*(u*u+v*v)]
 const curve=(j:number,flip:boolean)=>Array.from({length:51},(_,k)=>{
  const u=k/25-1,v=j/12
  return (flip?point(v,u):point(u,v)).join(',')
 }).join(' ')
 const pos=(n:number)=>point(.94*Math.pow(.6,n),.24*Math.pow(.6,n))
 return <svg className="surface" viewBox="-8 -125 660 500" aria-label="二次损失曲面与负梯度迭代轨迹">
 <path d="M320 -105V303L530 325M320 303L170 375" stroke="#9ecfff" opacity=".55" fill="none" strokeWidth="2"/>
 {Array.from({length:25},(_,i)=><g key={i} fill="none" stroke="currentColor" opacity={i%3===0?.85:.48} strokeWidth={i%3===0?1.7:1}>
 <polyline points={curve(i-12,false)}/><polyline points={curve(i-12,true)}/></g>)}
 <polyline points={[...Array.from({length:Math.floor(step)+1},(_,i)=>pos(i)),pos(step)].map(v=>v.join(',')).join(' ')} fill="none" stroke="#ffbc56" strokeWidth="4"/>
 {Array.from({length:Math.floor(step)+1},(_,i)=><circle key={i} cx={pos(i)[0]} cy={pos(i)[1]} r="5" fill="#ffc454"/>)}
 <circle cx={pos(step)[0]} cy={pos(step)[1]} r="10" fill="#ffb13b" stroke="#fff0ae" strokeWidth="3"/>
 </svg>
}
export function Thumb({scene:v,live}:{scene:Project['scenes'][number],live:boolean}){
 return <span className="thumb">{live&&v.visual.image_url?<img src={v.visual.image_url} alt=""/>:
 v.scene_type==='manim_animation'&&v.pedagogy_phase==='原理剖析'?<svg viewBox="0 0 120 60"><text x="60" y="34" textAnchor="middle" fontSize="14" fill="white">θ′ = θ − η∇L</text></svg>:
 v.scene_type==='manim_animation'?<Surface/>:
 v.scene_type==='title_card'?<svg viewBox="0 0 100 54">{Array.from({length:10},(_,i)=><path key={i} d={'M0 '+(30+i*2)+' Q25 '+(27+i)+' 40 '+(10+i*3)+' T100 '+(28+i*2)} fill="none" stroke="#65c4ff"/>)}</svg>:
 v.scene_type==='summary_card'?'✓  '+v.pedagogy_phase:<svg viewBox="0 0 100 54"><path d="M12 6V48H92" fill="none" stroke="white"/><path d="M13 7Q17 40 90 44" fill="none" stroke="#ffbf67" strokeWidth="2"/><path d="M13 7Q27 36 90 34" fill="none" stroke="#54caff" strokeWidth="2"/></svg>}</span>
}
export function Progress({percent,stage,failed,simulation,logs,topic,back,startedAt,etaSec,etaUpdatedAt}:any){
 const index=stageIndex(percent)
 const [now,setNow]=useState(()=>Date.now())
 useEffect(()=>{
  if(failed||percent>=100)return
  const id=setInterval(()=>setNow(Date.now()),1000)
  return ()=>clearInterval(id)
 },[failed,percent])
 const elapsed=Math.max(0,(now-(startedAt||now))/1000)
 const liveServerEta=typeof etaSec==='number'?Math.max(percent>=100?0:5,etaSec-Math.max(0,(now-(etaUpdatedAt||now))/1000)):null
 const remaining=failed?0:estimateRemaining(percent,elapsed,simulation,liveServerEta)
 const estTotal=Math.max(1,elapsed+remaining)
 const timePct=failed?percent:percent>=100?100:Math.min(98,Math.max(percent,Math.round(elapsed/estTotal*100)))
 return <div className="progressPage"><div className="panel">
 <small>{simulation?'示例流程 · 不调用 AI 服务':'在线任务 · 后端实时状态'}</small>
 <h2>{topic}</h2><div className="row"><b>{failed?'任务未完成':stage}</b><strong>{percent}%</strong></div>
 <progress max={100} value={percent}/>
 {!failed&&<div className="etaCard">
  <div className="row">
   <span>⏱ 已用时间：<b>{clock(elapsed)}</b></span>
   <span className="etaText">⏳ 预计剩余：<b>{formatRemaining(remaining)}</b></span>
  </div>
  <div className="etaTrack" aria-label="预计剩余时间进度"><div className="etaFill" style={{width:timePct+'%'}}/></div>
  <small>预计总耗时约 {Math.max(0.1,estTotal/60).toFixed(1)} 分钟 · 随每个分镜渲染耗时实时校准</small>
 </div>}
 <div className="steps">{stages.map((label,i)=><div key={i} className={index===i?'active':index>i?'done':''}><i>{index>i?'✓':i+1}</i>{label}</div>)}</div>
 <h3>生成日志</h3><div className="logs" aria-live="polite">{logs.map((v:string,i:number)=><p key={i}>{v}</p>)}</div>
 {failed&&<><p role="alert">{failed}</p><button onClick={back}>返回创作页</button></>}
 </div></div>
}
export function StoryStrip({p,frames,go,live,n,approved}:any){
 const [filter,setFilter]=React.useState('全部')
 const list=useRef<HTMLDivElement>(null)
 const visible=visibleScenes(p.scenes,approved,filter)
 const active=visible.includes(n)
 useEffect(()=>{
  const node=list.current
  if(!node)return
  if(!active){node.scrollLeft=0;return}
  const button=node.querySelector<HTMLElement>('[aria-current="step"]')
  button?.scrollIntoView({block:'nearest',inline:'nearest'})
 },[n,filter,active,visible.length])
 function scroll(direction:number){
  const el=list.current
  if(el)el.scrollBy({left:direction*el.clientWidth*.85,behavior:'smooth'})
 }
 return <footer className="story">
 <div className="storyHead">
 <b>课程分镜</b><small>{approved.size} / {p.scenes.length} 已确认</small>
 <div className="filters">{['全部','待审阅','已确认'].map(v=><button key={v} aria-pressed={filter===v} onClick={()=>setFilter(v)}>{v}</button>)}</div>
 <span className="spacer"/>
 <small className="duration">共 {p.scenes.length} 幕 · {Number((frames/p.global_config.fps).toFixed(2))} 秒</small>
 {p.scenes.length>5&&<select aria-label="跳转到分镜" value={n} onChange={e=>{setFilter('全部');go(+e.target.value)}}>{p.scenes.map((v:any,i:number)=><option key={v.scene_id} value={i}>{i+1} · {v.title}</option>)}</select>}
 {visible.length>5&&<><button aria-label="向左翻页" onClick={()=>scroll(-1)}>‹</button><button aria-label="向右翻页" onClick={()=>scroll(1)}>›</button></>}
 </div>
 <div className="storyList" ref={list}>
 {visible.map((i:number)=>{
 const v=p.scenes[i],ok=approved.has(i)
 return <button key={v.scene_id} title={v.title} aria-current={n===i?'step':undefined} className={'scene '+(n===i?'chosen':'')} onClick={()=>go(i)}>
 <Thumb scene={v} live={live}/><span className="meta"><b>{String(i+1).padStart(2,'0')}　{v.pedagogy_phase}</b>
 <span>{v.title}</span><small>{v.duration_sec} 秒　<span className={ok?'ok':''}>{ok?'✓ 已确认':'待审阅'}</span></small></span></button>
 })}
 {!visible.length&&<small>{filter==='待审阅'?'全部分镜已确认':'还没有已确认的分镜'}</small>}
 </div></footer>
}
