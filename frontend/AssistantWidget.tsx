import React,{useEffect,useRef,useState} from 'react'
import {api} from './core.mjs'

export type AssistantSuggestion={
 topic:string
 target_audience:string
 subject:string
 teaching_scenario:string
}
type ChatMsg={
 role:'user'|'assistant'
 content:string
 suggestion?:AssistantSuggestion|null
}
const STARTERS=[
 '帮我策划一个高中物理微课动画选题',
 '推荐一个大学数据结构动态演示主题',
 '怎么写知识点描述，生成的动画效果最好？'
]

function MascotAvatar({happy=false,mini=false}:{happy?:boolean,mini?:boolean}){
 return <svg className={'botSvg '+(mini?'mini':'')+(happy?' happy':'')} viewBox="0 0 96 100" aria-hidden="true">
  <defs>
   <linearGradient id="botBody" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stopColor="#818cf8"/><stop offset="55%" stopColor="#4f46e5"/><stop offset="100%" stopColor="#2563eb"/>
   </linearGradient>
   <linearGradient id="botScreen" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stopColor="#0f172a"/><stop offset="100%" stopColor="#1e293b"/>
   </linearGradient>
  </defs>
  {/* 发光天线 */}
  <line x1="48" y1="15" x2="48" y2="25" stroke="#6366f1" strokeWidth="3.5" strokeLinecap="round"/>
  <circle className="botSpark" cx="48" cy="11" r="5.5" fill="#fbbf24"/>
  <circle cx="48" cy="11" r="9" fill="#fbbf24" opacity=".24"/>
  {/* 左侧招手小手臂 */}
  <g className="botArmLeft">
   <path d="M18 58 Q7 50 11 39" fill="none" stroke="#6366f1" strokeWidth="7" strokeLinecap="round"/>
   <circle cx="11" cy="38" r="4.5" fill="#38bdf8"/>
  </g>
  {/* 右侧小手臂 */}
  <path d="M78 58 Q87 64 84 72" fill="none" stroke="#4f46e5" strokeWidth="7" strokeLinecap="round"/>
  <circle cx="84" cy="73" r="4.2" fill="#38bdf8"/>
  {/* 机身主体 */}
  <rect x="24" y="61" width="48" height="27" rx="13" fill="url(#botBody)"/>
  <circle cx="48" cy="74" r="5" fill="#38bdf8" opacity=".9"/>
  <circle cx="48" cy="74" r="2.3" fill="#e0f2fe"/>
  {/* 头部外框 + 小耳朵 */}
  <rect x="13" y="38" width="7" height="14" rx="3.5" fill="#38bdf8"/>
  <rect x="76" y="38" width="7" height="14" rx="3.5" fill="#38bdf8"/>
  <rect x="18" y="23" width="60" height="44" rx="19" fill="url(#botBody)" stroke="#e0e7ff" strokeWidth="2.5"/>
  {/* 脸部屏幕 */}
  <rect x="25" y="30" width="46" height="30" rx="12" fill="url(#botScreen)"/>
  {/* 腮红 */}
  <ellipse cx="31" cy="51" rx="3.5" ry="2" fill="#f472b6" opacity=".55"/>
  <ellipse cx="65" cy="51" rx="3.5" ry="2" fill="#f472b6" opacity=".55"/>
  {/* 眼睛：正常眨眼 / 开心眯眼笑 */}
  {happy?<>
   <path d="M33 45 Q38 39 43 45" fill="none" stroke="#38bdf8" strokeWidth="3.2" strokeLinecap="round"/>
   <path d="M53 45 Q58 39 63 45" fill="none" stroke="#38bdf8" strokeWidth="3.2" strokeLinecap="round"/>
  </>:<g className="botEyes">
   <circle cx="38" cy="44" r="4.2" fill="#38bdf8"/><circle cx="39.5" cy="42.5" r="1.4" fill="white"/>
   <circle cx="58" cy="44" r="4.2" fill="#38bdf8"/><circle cx="59.5" cy="42.5" r="1.4" fill="white"/>
  </g>}
  {/* 微笑嘴巴 */}
  <path d="M43 52 Q48 56.5 53 52" fill="none" stroke="#7dd3fc" strokeWidth="2.4" strokeLinecap="round"/>
 </svg>
}

export function AssistantWidget({
 audience,
 subject,
 backendReady,
 onApply
}:{
 audience:string
 subject:string
 backendReady:boolean
 onApply:(sug:AssistantSuggestion)=>void
}){
 const [open,setOpen]=useState(false)
 const [hover,setHover]=useState(false)
 const [draft,setDraft]=useState('')
 const [loading,setLoading]=useState(false)
 const [messages,setMessages]=useState<ChatMsg[]>([
  {
   role:'assistant',
   content:'你好！我是 AI 教研小助手 ✨\n告诉我你想讲什么课或面向哪个学段，我可以帮你构思最适合做教学动画的选题，并支持「一键填入创作表单」！'
  }
 ])
 const listRef=useRef<HTMLDivElement>(null)
 useEffect(()=>{
  if(open&&listRef.current)listRef.current.scrollTop=listRef.current.scrollHeight
 },[messages,open,loading])

 async function send(text:string){
  const q=text.trim()
  if(!q||loading)return
  const next:ChatMsg[]=[...messages,{role:'user',content:q}]
  setMessages(next)
  setDraft('')
  setLoading(true)
  try{
   const payload={
    messages:next.map(m=>({role:m.role,content:m.content})),
    current_audience:audience,
    current_subject:subject
   }
   const res=await api('assistant/chat','POST',payload)
   setMessages(prev=>[...prev,{role:'assistant',content:res.reply,suggestion:res.suggestion||null}])
  }catch(err){
   setMessages(prev=>[...prev,{role:'assistant',content:'小助手暂时连不上后端服务（'+(err as Error).message+'），请确认 8000 端口运行正常后再试。'}])
  }finally{
   setLoading(false)
  }
 }

 return <div className="aiWidget">
  {open&&<div className="aiPanel" role="dialog" aria-label="AI 教研小助手">
   <div className="aiHead">
    <div className="aiHeadLeft">
     <MascotAvatar happy mini/>
     <div>
      <b>AI 教研小助手 · 小智</b>
      <small>{backendReady?'DeepSeek 在线 · 支持一键回填表单':'等待连接后端服务'}</small>
     </div>
    </div>
    <button type="button" className="aiClose" aria-label="关闭小助手" onClick={()=>setOpen(false)}>✕</button>
   </div>

   <div className="aiBody" ref={listRef}>
    {messages.map((m,i)=><div key={i} className={'aiMsg '+m.role}>
     <div className="aiBubble">{m.content}</div>
     {m.suggestion&&<div className="aiSugCard">
      <div className="aiSugTags">
       <span>{m.suggestion.target_audience}</span>
       <span>{m.suggestion.subject}</span>
       <span>{m.suggestion.teaching_scenario}</span>
      </div>
      <strong>{m.suggestion.topic}</strong>
      <button type="button" className="aiApplyBtn" onClick={()=>{onApply(m.suggestion!);setOpen(false)}}>
       ✦ 一键填入创作表单
      </button>
     </div>}
    </div>)}
    {loading&&<div className="aiMsg assistant"><div className="aiBubble aiTyping">正在构思教学方案…</div></div>}
    {messages.length===1&&<div className="aiStarters">
     {STARTERS.map(s=><button key={s} type="button" onClick={()=>send(s)}>{s}</button>)}
    </div>}
   </div>

   <form className="aiInputBar" onSubmit={e=>{e.preventDefault();send(draft)}}>
    <input
     placeholder="问我选题、教学设计或动画建议…"
     value={draft}
     disabled={loading}
     onChange={e=>setDraft(e.target.value)}
    />
    <button type="submit" className="cta" disabled={loading||!draft.trim()}>发送</button>
   </form>
  </div>}

  <div className="botLauncher">
   {!open&&<div className="botTip" onClick={()=>setOpen(true)}>Hi~ 需要帮你策划选题吗？✨</div>}
   <button
    type="button"
    className={'botTrigger '+(open?'opened':'')}
    aria-label={open?'收起 AI 教研小助手':'打开 AI 教研小助手'}
    onMouseEnter={()=>setHover(true)}
    onMouseLeave={()=>setHover(false)}
    onClick={()=>setOpen(v=>!v)}
   >
    <span className="botFloatWrap"><MascotAvatar happy={open||hover}/></span>
    <span className="botShadow"/>
    <span className="botTag">{open?'收起':'小智助手'}</span>
   </button>
  </div>
 </div>
}
