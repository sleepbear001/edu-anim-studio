import {Surface} from './Workspace'
import React,{useState} from 'react'
import {AbsoluteFill,Sequence,useCurrentFrame,Audio,Video} from 'remotion'
import katex from 'katex'
import 'katex/dist/katex.min.css'
import {cue,timeline} from './core.mjs'
import type demo from '../contracts/mock_project.json'
export type Project=typeof demo
type Scene=Project['scenes'][number]
type Props={p:Project,s:Scene,live:boolean}
export function MathText({value}:{value?:string|null}){
 return value?<div className="formula" dangerouslySetInnerHTML={{__html:katex.renderToString(value,{throwOnError:false,trust:false})}}/>:null
}
function Points({s}:{s:Scene}){
 const f=useCurrentFrame()
 return <>{s.visual.template_props?.bullet_points?.map((v,i)=><div key={i} style={{opacity:Math.min(1,Math.max(.65,(f-7*i)/12)),marginTop:19}}> <strong>0{i+1}　</strong>{v}</div>)}</>
}
function TitleCardScene({p,s}:Props){
 return <><small>{s.visual.template_props?.subtitle||p.subject}</small><h1>{p.topic}</h1><MathText value={s.visual.template_props?.highlight_formula}/><Points s={s}/></>
}
function ConceptCardScene({s}:{s:Scene}){
 const v=s.visual.template_props
 return <><h2>{v?.subtitle||s.title}</h2><MathText value={v?.highlight_formula}/>{v?.bullet_points?.length?<Points s={s}/>:<p>{s.narration}</p>}</>
}
function SummaryCardScene({s}:Props){
 return <><small>回顾与巩固　/　播放后可进入随堂练习</small><ConceptCardScene s={s}/></>
}
function ManimVideoScene(props:Props){
 const {p,s,live}=props
 const [failed,setFailed]=useState(false)
 const t=useCurrentFrame()/p.global_config.fps
 if(live&&s.visual.video_url&&!failed)return <Video muted src={s.visual.video_url} onError={()=>setFailed(true)} style={{width:'100%',height:'100%',objectFit:'contain'}}/>
 if(p.project_id!=='proj_grad_descent_demo')return <><small>概念卡替代画面</small><ConceptCardScene {...props}/></>
 const step=Math.min(7,t/1.65)
 return <div className="graph"><div><small>二次损失曲面 · 示意</small><h2>沿负梯度迭代</h2>
 <MathText value={s.visual.template_props?.highlight_formula||'L(x,y)=x^2+y^2'}/>
 <p>学习率 η = 0.2</p>第 {Math.floor(step)} 次迭代</div><Surface step={step}/></div>
}
function Shot(props:Props){
 const {p,s,live}=props,c=p.global_config
 const f=useCurrentFrame(),[silent,setSilent]=useState(false)
 const Template=({title_card:TitleCardScene,concept_card:ConceptCardScene,summary_card:SummaryCardScene,manim_animation:ManimVideoScene})[s.scene_type]||ConceptCardScene
 const subtitle=cue(s,f/c.fps,26)
 const isManim=s.scene_type==='manim_animation'&&live&&!!s.visual.video_url
 const subSize=Math.max(20,Math.round(c.height*0.032))
 const badgeSize=Math.max(18,Math.round(c.height*0.025))
 return <AbsoluteFill className={'shot '+c.theme} style={{'--ink':c.primary_color} as React.CSSProperties}>
 <div className={'body'+(isManim?' manimBody':'')} style={{opacity:1,transform:isManim?'none':'translateY('+Math.max(0,14-f)+'px)'}}><Template {...props}/></div>
 <div className="badge" style={{fontSize:badgeSize}}>{s.pedagogy_phase}　/　{s.title}{silent?' · 音频不可用':''}</div>
 {live&&s.audio?.audio_url&&!silent&&<Audio src={s.audio.audio_url} onError={()=>setSilent(true)}/>}
 {c.show_subtitles&&subtitle&&<div className="sub" style={{fontSize:subSize}}>{subtitle}</div>}
 </AbsoluteFill>
}
export function Film({p,live}:{p:Project,live:boolean}){
 const times=timeline(p)
 return <AbsoluteFill>{p.scenes.map((s,i)=><Sequence key={s.scene_id+String(s.visual.video_url)+String(s.audio?.audio_url)} from={times[i].from} durationInFrames={times[i].length}><Shot p={p} s={s} live={live}/></Sequence>)}</AbsoluteFill>
}
