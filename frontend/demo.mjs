import {existsSync,readFileSync,writeFileSync} from 'node:fs'
import {cue,correct,timeline} from './core.mjs'
const data=JSON.parse(readFileSync(process.argv[2]||(existsSync('../contracts/mock_project.json')?'../contracts/mock_project.json':'mock_project.json'),'utf8'))
function boot(p){
 const $=id=>document.getElementById(id)
 const times=timeline(p),fps=p.global_config.fps,end=times.at(-1).end
 let frame=0,selected=-1,origin=null,raf
 function button(label,parent,action){
  const b=document.createElement('button');b.textContent=label;b.onclick=action;parent.append(b);return b
 }
 function pause(){
  cancelAnimationFrame(raf);origin=null;$('play').textContent='▶ 播放'
 }
 function seek(f){
  frame=Math.min(end-1,Math.max(0,f))
  const i=times.findIndex(v=>v.end>frame),s=p.scenes[i],v=s.visual.template_props
  const t=(frame-times[i].from)/fps
  if(selected!==i){
   selected=i
   Array.from($('list').children).forEach((b,j)=>b.classList.toggle('chosen',i===j))
   $('head').textContent=i===0?p.topic:s.title
   $('phase').textContent='0'+(i+1)+'　/　'+s.pedagogy_phase
   $('points').textContent=v?.bullet_points?.join('\n')||v?.subtitle||''
   $('plot').style.display=i===1||i===2?'block':'none'
   $('edit').replaceChildren()
   s.audio.subtitles.forEach(c=>{
    button('▶ '+c.start_sec+' 秒',$('edit'),()=>{pause();seek(times[i].from+Math.ceil(c.start_sec*fps))})
    const input=document.createElement('textarea');input.value=c.text;input.rows=3
    input.onfocus=pause
    input.oninput=()=>{c.text=input.value;seek(frame)}
    $('edit').append(input)
   })
  }
  const u=Math.min(7,t/1.6),x=2*.6**Math.floor(u)*(1-.4*(u%1))
  $('dot').setAttribute('cx',200+x*75);$('dot').setAttribute('cy',190-26*x*x)
  $('points').style.opacity=Math.min(1,.3+t)
  $('sub').textContent=cue(s,t)
  $('seek').value=frame
  $('time').textContent=(frame/fps).toFixed(1)+' / '+end/fps+' s'
 }
 function tick(now){
  seek(Math.floor((now-origin)*fps/1000))
  if(frame>=end-1)pause();else raf=requestAnimationFrame(tick)
 }
 $('play').onclick=()=>{
  if(origin!==null)return pause()
  if(frame===end-1)seek(0)
  origin=performance.now()-frame*1000/fps
  $('play').textContent='Ⅱ 暂停';raf=requestAnimationFrame(tick)
 }
 $('seek').max=end-1;$('seek').oninput=e=>{pause();seek(+e.target.value)}
 $('color').oninput=e=>{
  p.global_config.primary_color=e.target.value
  $('screen').style.setProperty('--ink',e.target.value)
 }
 p.scenes.forEach((s,i)=>button('0'+(i+1)+' · '+s.duration_sec+' 秒\n'+s.title,$('list'),()=>{pause();seek(times[i].from)}).className='scene')
 for(const [name,id] of [['动画预览','film'],['知识卡片','cards'],['随堂练习','quiz'],['分镜脚本','script']]){
  const b=button(name,$('tabs'),()=>{
   pause()
   for(const child of $('resources').children)child.hidden=child.id!==id
   for(const child of $('tabs').children)child.classList.toggle('chosen',child===b)
  })
  if(id==='film')b.className='chosen'
 }
 function card(parent,title,copy){
  const a=document.createElement('article'),h=document.createElement('h3')
  h.textContent=title;a.append(h,document.createTextNode(copy));$(parent).append(a);return a
 }
 p.resources.knowledge_cards.forEach(c=>card('cards',c.title,c.content+'\n'+c.key_takeaway))
 p.scenes.forEach(s=>card('script',s.title,s.narration))
 p.resources.quizzes.forEach(q=>{
  const a=card('quiz',q.question,''),result=document.createElement('p')
  q.options.forEach(o=>button(o,a,()=>{result.textContent=(correct(q,o)?'回答正确。':'再想一想。')+q.explanation}))
  a.append(result)
 })
 $('save').onclick=()=>{
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(p,null,2)]));a.download='project.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
 }
 seek(0)
}
const css=readFileSync('style.css','utf8').replace('@tailwind utilities;','')
const html=`<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>EduAnim Studio · 离线演示</title>
<style>${css}
header,#bar{display:flex;align-items:center;gap:12px;flex-wrap:wrap}header b{margin-right:auto}
#screen{--ink:#38bdf8;position:relative;aspect-ratio:16/9;container-type:inline-size;color:white;border-radius:16px;padding:5%;background:radial-gradient(ellipse at 90% 15%,#244577,transparent 70%),#091833;overflow:hidden}
#head{font-size:4.5cqw;line-height:1.3;margin:3% 0}
#points,.scene,article{white-space:pre-line}
#points{font-size:2.45cqw;line-height:2}
#phase{font-size:2.3cqw;color:var(--ink)}
#sub{position:absolute;text-align:center;bottom:6%;left:5%;right:5%;font-size:2.45cqw;border-bottom:3px solid var(--ink)}
#plot{width:52%;margin:auto;height:47%}
#seek{flex:1;min-width:70px;accent-color:#3158ce}
#bar{margin-top:14px}
</style>
<header><b class="brand">◈ EduAnim <span>Studio</span></b>离线演示 · 无配音<button class="cta" id="save">导出工程 JSON</button></header>
<main><aside><b>课程分镜</b><div id="list"></div></aside>
<section><small>人工智能与机器学习　/　微课讲解</small><h2>梯度下降算法原理与几何直观</h2><nav id="tabs"></nav>
<div id="resources"><div id="film"><div id="screen"><div id="phase"></div><h1 id="head"></h1><div id="points"></div>
<svg id="plot" viewBox="0 0 400 230"><path d="M0 190H400 M200 0V215" stroke="#657590"/><path d="M5 14.24 Q200 365.76 395 14.24" fill="none" stroke="var(--ink)" stroke-width="5"/><circle id="dot" r="10" fill="#ffb544"/><text x="182" y="225" fill="white">θ=3</text></svg>
<div id="sub"></div></div><div id="bar"><button id="play">▶ 播放</button><input aria-label="播放进度" id="seek" type="range" min="0"><span id="time"></span><input aria-label="主题色" id="color" type="color" value="#38bdf8"></div><p>第 2、3 幕采用本地函数示意图。点击字幕时间可定位到对应画面。</p></div>
<div hidden id="cards"></div><div hidden id="quiz"></div><div hidden id="script"></div></div></section>
<aside><b>同步字幕</b><p>修改后请导出工程，刷新将恢复示例。</p><div id="edit"></div></aside></main>
<script>${timeline}\n${cue}\n${correct}\n(${boot})(${JSON.stringify(data).replaceAll('<','\\u003c')})</script></html>`
writeFileSync('演示.html',html)
