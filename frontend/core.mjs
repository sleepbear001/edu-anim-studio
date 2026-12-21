export function timeline(p){
 let end=0
 return p.scenes.map(s=>{
  const from=end
  end+=Math.max(1,Math.round(s.duration_sec*p.global_config.fps))
  return {from,end,length:end-from}
 })
}
export function cue(s,t,maxChars=0){
 const hit=s.audio?.subtitles?.find(c=>t>=c.start_sec&&t<c.end_sec)
 if(!hit)return !s.audio?.subtitles?.length?s.narration:''
 const text=hit.text||''
 if(!maxChars||text.length<=maxChars)return text
 const raw=text.match(/[^；;。！？!?，,、]+[；;。！？!?，,、]*/g)||[text]
 const parts=[]
 for(const seg of raw){
  if(parts.length&&(parts[parts.length-1].length+seg.length)<=maxChars)parts[parts.length-1]+=seg
  else if(seg.length<=maxChars)parts.push(seg)
  else{for(let i=0;i<seg.length;i+=maxChars)parts.push(seg.slice(i,i+maxChars))}
 }
 const total=parts.reduce((a,b)=>a+b.length,0)||1
 const span=Math.max(0.01,hit.end_sec-hit.start_sec)
 let cur=hit.start_sec
 for(const p of parts){
  const end=cur+span*(p.length/total)
  if(t<=end)return p.trim()
  cur=end
 }
 return parts[parts.length-1].trim()
}
export function correct(q,value){
 const i=q.options?.indexOf(value)??-1
 return value===q.answer||(i>=0&&String.fromCharCode(65+i)===q.answer)
}
export function patch(s){
 return {title:s.title,narration:s.narration,visual_description:s.visual_description,
 manim_code:s.visual.manim_code,subtitles:s.audio?.subtitles,template_props:s.visual.template_props}
}
export function storyboard(p){
 return '# '+p.topic+'\n\n'+p.scenes.map((s,i)=>'## '+(i+1)+'. '+s.title+' · '+s.duration_sec+' 秒\n\n'+s.narration+'\n\n画面：'+s.visual_description).join('\n\n')
}
export async function api(path,method='GET',body){
 const r=await fetch('/api/'+path,{method,headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal:AbortSignal.timeout(180000)})
 const json=await r.json().catch(()=>null)
 if(!r.ok||json?.code!==0)throw Error(json?.message||JSON.stringify(json?.detail)||'接口异常 '+r.status)
 return json.data
}
export async function poll(id,notify,request=api,delay=1500){
 for(let i=0;i<400;i++){
  const state=await request('projects/'+id+'/status')
  notify(state)
  if(state.status==='failed')throw Error(state.current_stage||'生成失败')
  if(['ready','partial_failed'].includes(state.status))return request('projects/'+id)
  await new Promise(resolve=>setTimeout(resolve,delay))
 }
 throw Error('等待生成超时，项目编号 '+id)
}
