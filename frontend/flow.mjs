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
export const CUSTOM_SUBJECT='__custom__'
export const SUBJECT_CATALOG={
 '小学高年级':[{group:'基础学科',items:['语文','数学','英语','科学','道德与法治','信息科技']}],
 '初中生':[{group:'初中学科',items:['语文','数学','英语','物理','化学','生物','道德与法治（政治）','历史','地理','信息技术']}],
 '高中生':[{group:'高中学科',items:['语文','数学','英语','物理','化学','生物','思想政治','历史','地理','信息技术与通用技术']}],
 '大学本科生':[
  {group:'工科',items:['人工智能与机器学习','数据结构与算法','计算机组成与操作系统','计算机网络','电子电路与信号系统','自动控制原理','机械原理与工程力学','土木与材料工程']},
  {group:'理科',items:['高等数学与线性代数','概率论与数理统计','大学物理','无机与有机化学','分子生物学与生态学']},
  {group:'文科与社科',items:['中国语言文学','历史学','哲学与逻辑学','法学','新闻传播与社会学','外国语言文学']},
  {group:'医学与生命科学',items:['人体解剖与生理学','病理与药理学','临床医学基础','生物医学工程']},
  {group:'经管与交叉',items:['微观与宏观经济学','金融学','管理学与运筹学','统计学与数据科学']}
 ],
 '硕士/博士研究生':[
  {group:'工科前沿',items:['大语言模型与深度学习','计算机视觉与多模态','分布式系统与体系结构','机器人与控制工程']},
  {group:'理科前沿',items:['应用数学与最优化理论','凝聚态与量子物理','计算化学与材料','生物信息学']},
  {group:'人文与社科',items:['计量经济学','数字人文与社会计算','比较法与知识产权']},
  {group:'医学前沿',items:['精准医学与基因工程','医学影像分析','转化药理学']}
 ],
 '职业教育/工程实训':[
  {group:'实训方向',items:['软件开发与运维实训','嵌入式与物联网实训','机电一体化与PLC','工业机器人与数控','虚拟仿真实验教学','电子商务与数据分析']}
 ]
}
export const AUDIENCES=Object.keys(SUBJECT_CATALOG)
export function subjectGroups(audience){
 return SUBJECT_CATALOG[audience]||SUBJECT_CATALOG['大学本科生']
}
export function resolveSubject(audience,current){
 const all=subjectGroups(audience).flatMap(g=>g.items)
 return all.includes(current)?current:all[0]
}
const HINTS={
 '小学高年级':'例如：分数的加减法与通分直观理解',
 '初中生':'例如：凸透镜成像规律与光路分析',
 '高中生':'例如：牛顿第二定律与受力分析 / 导数的几何意义',
 '大学本科生':'例如：快速排序的分治思想与分区过程',
 '硕士/博士研究生':'例如：Transformer 自注意力机制 QKV 矩阵推导',
 '职业教育/工程实训':'例如：三相异步电动机正反转 PLC 控制回路'
}
export function topicHint(audience){
 return HINTS[audience]||HINTS['大学本科生']
}
export function formatRemaining(seconds){
 const s=Math.max(0,Math.round(seconds||0))
 if(s<=3)return '即将完成'
 if(s<60)return `约 ${s} 秒（< 1 分钟）`
 const mins=Math.floor(s/60),rem=s%60,dec=(s/60).toFixed(1)
 return rem?`约 ${mins} 分 ${rem} 秒（约 ${dec} 分钟）`:`约 ${mins} 分钟`
}
export function estimateRemaining(percent,elapsedSec,simulation,serverEtaSec){
 if(percent>=100)return 0
 if(simulation)return Math.max(0,Math.round((100-percent)*0.035))
 if(typeof serverEtaSec==='number'&&Number.isFinite(serverEtaSec)&&serverEtaSec>=0)return Math.round(serverEtaSec)
 if(percent>8&&elapsedSec>2)return Math.max(5,Math.round(elapsedSec*(100-percent)/percent))
 return 120
}
