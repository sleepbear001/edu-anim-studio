import React,{useState,useRef,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import {Player,type PlayerRef} from '@remotion/player'
import Markdown from 'react-markdown'
import demo from '../contracts/mock_project.json'
import {Film,MathText,type Project} from './Film'
import {timeline,patch,api,poll,correct,storyboard} from './core.mjs'
import './style.css'
import {Brand,Progress,StoryStrip,Surface} from './Workspace'
import {verdicts,nextPending,stages,renderFlags} from './flow.mjs'

const USE_MOCK=import.meta.env.VITE_USE_MOCK!=='false'
const tabs=['动画预览','知识卡片','随堂练习','脚本与课件','符号账本','知识解析','生成日志']
function download(name:string,content:string){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([content],{type:'text/plain;charset=utf-8'}))
 a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
function Quiz({q}:{q:Project['resources']['quizzes'][number]}){
 const [value,set]=useState(''),[done,submit]=useState(false)
 const short=q.question_type==='short_answer'
 return <article><small>{q.difficulty}</small><h3>{q.question}</h3>
 {short?<textarea value={value} disabled={done} onChange={e=>set(e.target.value)}/>:q.options.map(o=><button disabled={done} className={o===value?'chosen':''} key={o} onClick={()=>set(o)}>{o}</button>)}
 {done?<p><b>{short?'参考答案':correct(q,value)?'回答正确':'再想一想'} · {q.answer}</b>　{q.explanation}</p>:null}
 <button className="cta" disabled={!value.trim()} onClick={()=>{if(done)set('');submit(!done)}}>{done?'重新作答':'提交答案'}</button></article>
}
function Studio(){
 const [p,set]=useState<Project>(demo),[original,save]=useState<Project>(demo)
 const [n,select]=useState(0),[tab,view]=useState(0),[live,connect]=useState(false)
 const [busy,lock]=useState(false),[msg,tell]=useState('示例已加载 · 本地示意动画，无配音')
 const [logs,log]=useState<string[]>([]),[presets,list]=useState<Pick<Project,'project_id'|'topic'>[]>([])
 const [topic,input]=useState(''),[subject,choose]=useState(demo.subject)
 
 const [job,mode]=useState('audio')
 const player=useRef<PlayerRef>(null)
 const s=p.scenes[n],c=p.global_config,times=timeline(p),frames=times.at(-1).end
 const [page,show]=useState('home')
 const [online,network]=useState(!USE_MOCK)
 const [audience,target]=useState('大学本科生'),[scenario,sceneMode]=useState('微课讲解')
 const [progress,report]=useState({percent:0,stage:'准备中',simulation:false,failed:''})
 const [approved,review]=useState<Set<number>>(new Set())
 const [started,start]=useState(false)
 const [draft,hasDraft]=useState(()=>!!localStorage.getItem('edu-review-v1'))
 const [notice,inform]=useState('')
 function restore(){
  try{
   const data=JSON.parse(localStorage.getItem('edu-review-v1')||'null')
   open(data.project,false)
   review(new Set<number>(data.review))
   tell('已恢复此浏览器中的本地草稿')
  }catch{inform('无法读取本地草稿')}
 }
 function storeDraft(){
  localStorage.setItem('edu-review-v1',JSON.stringify({project:p,review:[...approved]}))
  hasDraft(true);save(p);tell('已保存到本机浏览器 · 可从首页恢复')
 }
 function approve(){
  const next=verdicts(approved,n,!approved.has(n))
  review(next)
  const pending=nextPending(p.scenes,next,n)
  if(next.has(n)&&pending>=0)go(pending)
  tell(next.size===p.scenes.length?'全部分镜已确认，可以导出':'已确认 '+next.size+' / '+p.scenes.length+' 幕')
 }
 async function generate(simulation:boolean){
  if(started&&!replace())return
  const base={percent:0,stage:'准备中',failed:'',simulation}
  report(base);log([]);show('progress')
  try{
   if(simulation){
    for(let i=0;i<stages.length;i++){
     report({...base,percent:[6,22,41,62,91][i],stage:stages[i]})
     log(old=>[...old,'示例 · '+stages[i]])
     await new Promise(done=>setTimeout(done,600))
    }
    open(demo,false)
   }else{
    const result=await api('projects/generate','POST',{topic:topic.trim(),subject,target_audience:audience.trim(),teaching_scenario:scenario,global_config:{theme:c.theme,voice:c.voice,speech_rate:c.speech_rate}})
    const data=await poll(result.project_id,(v:any)=>{
     report({...base,percent:Math.max(0,Math.min(100,v.progress_percent||0)),stage:v.current_stage})
     log(v.stage_logs||[])
    })
    open(data,true)
   }
  }catch(error){report(prev=>({...prev,failed:(error as Error).message||'请检查后端服务'}))}
 }
 const path='projects/'+encodeURIComponent(p.project_id)
 useEffect(()=>{
  const ref=player.current
  const follow=({detail}:{detail:{frame:number}})=>{
   const index=times.findIndex((v:any)=>detail.frame<v.end)
   if(index>=0&&index!==n)select(index)
  }
  ref?.addEventListener('frameupdate',follow)
  return ()=>ref?.removeEventListener('frameupdate',follow)
 },[p,live,page,n])
 const dirty=p!==original
 function update(values:Partial<typeof s>){
  review(verdicts(approved,n,false))
  set({...p,scenes:p.scenes.map((v,i)=>i===n?{...v,...values}:v)})
 }
 function config(values:Partial<typeof c>){review(new Set());set({...p,global_config:{...c,...values}})}
 function go(i:number,f=times[i].from){
  select(i);view(0);player.current?.pause();player.current?.seekTo(f)
 }
 useEffect(()=>{
  let active=true
  if(online){
   inform('正在连接后端…')
   api('presets').then(r=>{if(active){list(r.items);inform('已连接后端服务')}}).catch(()=>{if(active)inform('暂时无法连接后端，请检查 8000 端口')})
  }else inform('')
  return ()=>{active=false}
 },[online])
 useEffect(()=>{
  const fn=(e:BeforeUnloadEvent)=>{if(dirty){e.preventDefault();e.returnValue=true}}
  window.addEventListener('beforeunload',fn);return ()=>window.removeEventListener('beforeunload',fn)
 },[dirty])
 async function run(fn:()=>Promise<void>){
  player.current?.pause();lock(true);tell('处理中…')
  try{await fn()}catch(e){tell('未完成 · '+(e as Error).message)}finally{lock(false)}
 }
 function open(data:Project,remote:boolean){
  if(!data?.scenes?.length)throw Error('项目没有可播放分镜')
  start(true);show('review');review(new Set());mode('audio');save(data);set(data);select(0);view(0);connect(remote);player.current?.seekTo(0)
  tell(remote?'已载入 · '+data.status:'示例已加载 · 本地示意动画，无配音')
 }
 async function sync(render=false){
  if(!live){storeDraft();return}
  const next={...p,scenes:[...p.scenes]}
  if(c!==original.global_config)next.global_config=await api(path+'/config','PATCH',{theme:c.theme,primary_color:c.primary_color,show_subtitles:c.show_subtitles})
  for(const [i,v] of p.scenes.entries()){
   const url=path+'/scenes/'+encodeURIComponent(v.scene_id)
   if(v!==original.scenes[i])next.scenes[i]=await api(url,'PATCH',patch(v))
   if(render&&i===n)next.scenes[i]=await api(url+'/rerender','POST',renderFlags(job))
  }
  set(next);save(next);tell(render?'当前分镜已刷新':'已保存到后端')
  if(render){review(verdicts(approved,n,false));view(0);player.current?.seekTo(timeline(next)[n].from)}
 }
 async function output(format:string){
  if(format==='json'||format==='storyboard_md'){
   download(format==='json'?'project.json':'storyboard.md',format==='json'?JSON.stringify(p,null,2):storyboard(p))
   tell('已导出当前编辑内容');return
  }
  if(dirty)await sync()
  const data=await api(path+'/export','POST',{format})
  const url=new URL(data.download_url,location.href)
  if(!data.download_url||!['http:','https:'].includes(url.protocol))throw Error('无有效下载地址')
  const a=document.createElement('a');a.href=url.href;a.download='';a.target='_blank';a.rel='noopener';a.click();tell('导出完成')
 }
 const replace=()=>!dirty||confirm('切换后将丢弃未保存的编辑，继续吗？')
 const r=p.resources
 const cases=<select aria-label="打开案例" value="" onChange={e=>{
   const id=e.target.value
   if(!id||!replace())return
   log([]);if(id==='local')open(demo,false);else run(async()=>open(await api('projects/'+encodeURIComponent(id)),true))
  }}><option value="">打开案例</option><option value="local">本地 · 梯度下降</option>{online&&presets.map(v=><option key={v.project_id} value={v.project_id}>{v.topic}</option>)}</select>
 if(page==='progress')return <><header><Brand/><small>02　/　生成进度</small></header><Progress {...progress} logs={logs} topic={progress.simulation?demo.topic:topic} back={()=>show('home')}/></>
 if(page==='home')return <fieldset disabled={busy} className="home">
 <header><Brand/><div className="spacer"/>{started&&<button onClick={()=>show('review')}>返回审阅</button>}{cases}</header>
 <div className="landing"><div className="intro"><b>01　创作课程　 /　 02　生成动画　 /　 03　教师审阅</b>
 <h1>今天想讲解什么？</h1><p>从一个知识点开始，生成教学分镜、讲解词与随堂练习。</p></div>
 <div className="startgrid"><form className="panel" onSubmit={e=>{e.preventDefault();if(online&&topic.trim()&&audience.trim())generate(false)}}>
 <div className="row"><h3>新建课程</h3><label><input type="checkbox" checked={online} onChange={e=>network(e.target.checked)}/> 使用后端服务</label></div>
 <label>知识点<textarea required rows={3} placeholder="例如：快速排序的分治思想与分区过程" value={topic} onChange={e=>input(e.target.value)}/></label>
 <div className="pair"><label>学科<input list="subjects" required value={subject} onChange={e=>choose(e.target.value)}/><datalist id="subjects">{[demo.subject,'数据结构与算法','高等数学','大学物理'].map(x=><option key={x}>{x}</option>)}</datalist></label>
 <label>教学对象<input required value={audience} onChange={e=>target(e.target.value)}/></label></div>
 <label>教学场景<select value={scenario} onChange={e=>sceneMode(e.target.value)}>{['微课讲解','课堂导入','实验演示','复习巩固'].map(x=><option key={x}>{x}</option>)}</select></label>
 <button className="cta wide" disabled={!online||!topic.trim()||!audience.trim()||!subject.trim()}>✦　一键生成课程</button>
 <small>{online?notice||'将请求本机 8000 端口的课程服务':'自定义生成需要后端。可先体验右侧示例。'}</small></form>
 <div className="panel sample"><div className="poster"><Surface/><span>示例课程　/　机器学习</span></div>
 <h3>{demo.topic}</h3><small>{demo.scenes.length} 幕 · {demo.scenes.reduce((a,v)=>a+v.duration_sec,0)} 秒 · 本地演示，无配音</small>
 <button className="cta wide" onClick={()=>generate(true)}>体验示例流程　→</button>
 <button className="wide" onClick={()=>{if(replace()){log([]);open(demo,false)}}}>直接审阅示例</button>
 {draft&&<button className="wide" onClick={()=>replace()&&restore()}>恢复本机草稿</button>}</div></div>
 <small role="status">{busy||msg.startsWith('未完成')?msg:notice}</small></div></fieldset>
 return <fieldset disabled={busy} className="studio">
 <header><Brand/><b className="topic" title={p.topic}>{p.topic}</b>
 <small className="statusTag">{live?'在线项目':'本地示例'}</small>{cases}
 <button onClick={()=>{player.current?.pause();show('home')}}>＋ 新建课程</button>
 <select className="cta" aria-label="导出" value="" onChange={e=>{
  const f=e.target.value
  if(!f)return
  if(approved.size!==p.scenes.length&&!confirm('还有 '+(p.scenes.length-approved.size)+' 幕未经确认，仍要导出当前版本吗？'))return
  run(()=>output(f))
 }}><option value="">导出 ↓</option><option value="json">工程 JSON</option><option value="storyboard_md">分镜 MD</option><option disabled={!live} value="courseware_html">HTML 课件{!live?'（需后端）':''}</option><option disabled={!live} value="mp4">MP4 视频{!live?'（需后端）':''}</option></select></header>
 <main><section>
 <nav>{tabs.map((v,i)=><button key={v} className={i===tab?'chosen':''} onClick={()=>{player.current?.pause();view(i)}}>{v}</button>)}</nav>
 <div hidden={tab!==0} className="viewer"><div className="screen"><Player key={p.project_id+String(live)} ref={player} component={Film} inputProps={{p,live}} controls style={{width:'100%',maxWidth:'calc(100cqh * '+c.width/c.height+')',borderRadius:10,overflow:'hidden'}} compositionWidth={c.width} compositionHeight={c.height} fps={c.fps} durationInFrames={frames}/></div>
 </div>
 {tab===4&&<article><h3>符号账本</h3>{p.symbol_ledger?.map(v=><div className="symbol" key={v.symbol_id}><span style={{color:v.color_hex}}><MathText value={v.latex}/></span><b>{v.name}</b><span>{v.meaning}</span></div>)}</article>}
 {tab===5&&<article><h3>知识解析</h3>{p.knowledge_analysis?.summary}<h3>学习目标</h3>{p.knowledge_analysis?.learning_objectives?.map(v=><p key={v}>{v}</p>)}</article>}
 {tab===6&&<article><h3>生成日志</h3>{logs.length?logs.map((v,i)=><p key={i}>{v}</p>):msg}</article>}
 {tab===1&&r.knowledge_cards?.map(v=><article key={v.card_id}><small>{v.tag}</small><h3>{v.title}</h3><MathText value={v.formula_latex}/><p>{v.content}</p><b>{v.key_takeaway}</b></article>)}
 <div className="quizzes" hidden={tab!==2} key={p.project_id}>{r.quizzes?.map(q=><Quiz key={q.quiz_id} q={q}/>)}</div>
 {tab===3&&<article><table><tbody>{p.scenes.map(v=><tr key={v.scene_id}><th>{v.title}<br/>{v.duration_sec}s</th><td>{v.narration}</td></tr>)}</tbody></table><Markdown>{r.courseware_markdown||''}</Markdown></article>}
 <p role="status">{msg}</p></section>
 <aside className="editor" onFocus={()=>player.current?.pause()}><div className="row"><b>编辑分镜 · {n+1}</b><small>{approved.has(n)?'✓ 已确认':'待审阅'}{dirty?' · 未保存':''}</small></div>
 <div className="fields" key={s.scene_id}><label>标题<input value={s.title} onChange={e=>update({title:e.target.value})}/></label>
 <label>讲解词<textarea rows={4} value={s.narration} onChange={e=>update({narration:e.target.value})}/></label>
 <label>画面描述<textarea rows={3} value={s.visual_description} onChange={e=>update({visual_description:e.target.value})}/></label>
 <details><summary>公式与要点</summary><label>公式 · LaTeX<input value={s.visual.template_props?.highlight_formula||''} onChange={e=>update({visual:{...s.visual,template_props:{...s.visual.template_props,highlight_formula:e.target.value}}})}/></label>
 <MathText value={s.visual.template_props?.highlight_formula}/>
 <label>每行一个要点<textarea rows={4} value={s.visual.template_props?.bullet_points?.join('\n')||''} onChange={e=>update({visual:{...s.visual,template_props:{...s.visual.template_props,bullet_points:e.target.value?e.target.value.split('\n'):[]}}})}/></label>
 <small>模板内容即时更新。视频内的公式需要重新渲染。</small></details>
 <details><summary>同步字幕</summary>{s.audio?.subtitles?.map((v,i)=><label key={i}><button onClick={()=>{go(n);player.current?.seekTo(times[n].from+Math.ceil(v.start_sec*c.fps))}}>▶ {v.start_sec}s</button><textarea value={v.text} onChange={e=>update({audio:{...s.audio,subtitles:s.audio.subtitles.map((a,j)=>j===i?{...a,text:e.target.value}:a)}})}/></label>)}</details>
 {s.scene_type==='manim_animation'&&<details><summary>Manim 源码</summary><textarea rows={12} value={s.visual.manim_code||''} onChange={e=>update({visual:{...s.visual,manim_code:e.target.value}})}/></details>}
 <div className="palette"><b>主题色</b>{['#38bdf8','#6251ed','#ac9fff','#ffbf47'].map(color=><button key={color} aria-label={'选择颜色 '+color} style={{background:color}} onClick={()=>config({primary_color:color})}/> )}<input aria-label="主题色" type="color" value={c.primary_color} onChange={e=>config({primary_color:e.target.value})}/>
 <select aria-label="主题" value={c.theme} onChange={e=>config({theme:e.target.value})}><option value="dark_academic">学术深色</option><option value="light_clean">简洁浅色</option><option value="tech_blue">科技蓝</option></select>
 <label><input type="checkbox" checked={c.show_subtitles} onChange={e=>config({show_subtitles:e.target.checked})}/>字幕</label></div>
 <small>{live?'修改讲解词后请重做配音，字幕可单独编辑。':'本地草稿仅保留最近一次保存。连接后端项目可局部重生成。'}</small></div>
 <div className="actions"><div className="pair"><button onClick={()=>run(()=>sync())}>{live?'保存修改':'保存草稿'}</button>
 <button className="cta" onClick={approve}>{approved.has(n)?'撤销确认':'确认本幕 ✓'}</button></div>
 {live&&<div className="pair">
 <select className="wide" aria-label="局部重生成方式" disabled={!live} value={job} onChange={e=>mode(e.target.value)}><option value="audio">重做讲解配音</option><option value="video">按现有代码渲染</option><option value="ai">按描述重写代码并渲染</option></select>
 <button onClick={()=>run(()=>sync(true))}>局部重生成</button></div>}</div>
 </aside></main><StoryStrip key={p.project_id} {...{p,frames,go,live,n,approved}}/></fieldset>
}
createRoot(document.getElementById('root')!).render(<Studio/>)
