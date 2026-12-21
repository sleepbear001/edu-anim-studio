import test from 'node:test'
import assert from 'node:assert/strict'
import {existsSync,readFileSync} from 'node:fs'
import {timeline,cue,correct,patch,poll,api,storyboard} from './core.mjs'
const p=JSON.parse(readFileSync(process.argv[2]||(existsSync('../contracts/mock_project.json')?'../contracts/mock_project.json':'mock_project.json'),'utf8'))
test('五幕时间轴无空隙',()=>{
 assert.deepEqual(timeline(p).map(t=>[t.from,t.end]),[[0,345],[345,885],[885,1335],[1335,1860],[1860,2190]])
})
test('字幕换句和尾部静音',()=>{
 const s=p.scenes[0]
 assert.equal(cue(s,4.2),s.audio.subtitles[1].text)
 assert.equal(cue(s,10.9),'')
 assert.ok(cue(s,4.3,20).length<=20)
 assert.equal(patch(s).subtitles,s.audio.subtitles)
 assert.ok(storyboard(p).includes(p.scenes[4].narration))
})
test('选择题和判断题',()=>{
 const [a,b,c]=p.resources.quizzes
 assert.ok(correct(a,a.options[1])&&!correct(a,a.options[0])&&correct(b,b.options[0])&&correct(c,'正确')&&!correct(c,'错误'))
})
test('轮询状态与错误',async()=>{
 const states=['planning','rendering','partial_failed']
 assert.equal(await poll('x',()=>{},async path=>path.endsWith('status')?{status:states.shift()}:p,0),p)
 await assert.rejects(poll('x',()=>{},async()=>({status:'failed'})))
})
test('接口包装与错误传播',async()=>{
 const original=global.fetch
 try{
 global.fetch=async(url,init)=>{assert.equal(url,'/api/projects/x/config');assert.equal(init.method,'PATCH');return Response.json({code:0,data:JSON.parse(init.body)})}
 assert.deepEqual(await api('projects/x/config','PATCH',{theme:'tech_blue'}),{theme:'tech_blue'})
 global.fetch=async()=>Response.json({code:4001,message:'无效'})
 await assert.rejects(api('presets'),/无效/)
 }finally{global.fetch=original}
})
import {nextPending,verdicts,stageIndex,clock,renderFlags} from './flow.mjs'
test('确认后跳转，修改后退回待审阅',()=>{
 let approved=new Set()
 for(let i=0;i<5;i++){
  approved=verdicts(approved,i,true)
  assert.equal(nextPending(p.scenes,approved,i),i===4?-1:i+1)
 }
 const edited=verdicts(approved,2,false)
 assert.equal(nextPending(p.scenes,edited,4),2)
 assert.equal(approved.size,5)
})
test('时间刻度与后端阶段映射',()=>{
 assert.equal(clock(73),'01:13')
 assert.deepEqual([5,15,35,55,85,100].map(stageIndex),[0,1,2,3,4,4])
})
test('重生成模式互不混用',()=>{
 assert.deepEqual(Object.values(renderFlags('audio')),[true,false,false])
 assert.deepEqual(Object.values(renderFlags('video')),[false,false,true])
 assert.deepEqual(Object.values(renderFlags('ai')),[false,true,true])
})
import {visibleScenes,AUDIENCES,subjectGroups,resolveSubject,formatRemaining,estimateRemaining} from './flow.mjs'
test('剩余时间格式化与动态估算',()=>{
 assert.equal(formatRemaining(2),'即将完成')
 assert.ok(formatRemaining(45).includes('45 秒'))
 assert.ok(formatRemaining(95).includes('1 分 35 秒')&&formatRemaining(95).includes('1.6 分钟'))
 assert.equal(estimateRemaining(100,40,false,0),0)
 assert.equal(estimateRemaining(50,30,false,62),62)
 assert.equal(estimateRemaining(50,30,false,null),30)
})
test('教学对象与学科联动及大类分组',()=>{
 assert.ok(AUDIENCES.includes('初中生')&&AUDIENCES.includes('高中生')&&AUDIENCES.includes('大学本科生'))
 const high=subjectGroups('高中生').flatMap(g=>g.items)
 for(const s of ['语文','数学','英语','物理','化学','生物','思想政治','历史','地理'])assert.ok(high.includes(s))
 const univGroups=subjectGroups('大学本科生').map(g=>g.group)
 for(const g of ['工科','理科','文科与社科','医学与生命科学','经管与交叉'])assert.ok(univGroups.includes(g))
 assert.equal(resolveSubject('高中生','人工智能与机器学习'),'语文')
 assert.equal(resolveSubject('高中生','物理'),'物理')
})
for(const count of [1,3,5,8,15,30]){
 test(count+' 幕的筛选、原始序号和定位',()=>{
  const scenes=Array.from({length:count},(_,i)=>({...p.scenes[i%5],scene_id:'id'+i}))
  const all=scenes.map((_,i)=>i),done=new Set(all.filter(i=>i%2===0))
  assert.deepEqual(visibleScenes(scenes,done,'全部'),all)
  assert.deepEqual(visibleScenes(scenes,done,'已确认'),[...done])
  assert.deepEqual(visibleScenes(scenes,done,'待审阅'),all.filter(i=>i%2))
  const slots=timeline({...p,scenes})
  for(const i of all)assert.equal(slots.findIndex(v=>slots[i].from<v.end),i)
 })
}
