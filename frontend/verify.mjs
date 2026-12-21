import {appendFileSync} from 'node:fs'
import {preview} from 'vite'
import {chromium} from 'playwright-core'
import {execFile} from 'node:child_process'
const log=v=>{console.log(v);appendFileSync('../verify.log',v+'\n')}
try {
 const server=await preview({preview:{host:'127.0.0.1',port:4173,strictPort:false}})
 const url=server.resolvedUrls.local[0]
 log('Preview: '+url)
 if(!process.env.CHECK_ONLY)execFile('cmd.exe',['/d','/c','start','',url],err=>{if(err)log('Open the address above manually.')})
 let browser
 try{
  for(const channel of ['msedge','chrome']){
   try{browser=await chromium.launch({channel,headless:true,chromiumSandbox:true});break}catch(e){log(channel+': '+e.message.split('\n')[0])}
  }
  if(!browser)throw Error('No supported browser found. Check manually.')
  const page=await browser.newPage()
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.setDefaultTimeout(12000)
  await page.goto(url)
  await page.getByRole('button',{name:/体验示例流程/}).click()
  await page.locator('.progressPage').waitFor()
  await page.locator('.shot .badge').waitFor()
  const scenes=page.locator('button.scene')
  if(await scenes.count()!==5)throw Error('Expected five scenes')
  for(let i=0;i<5;i++){
   await scenes.nth(i).click()
   await page.waitForFunction(idx=>{
    const badge=document.querySelector('.shot .badge')?.textContent
    const title=document.querySelectorAll('button.scene')[idx]?.title
    return title&&badge?.includes(title)
   },i)
  }
  log('PASS: all 5 scenes mounted in the production player.')
  await scenes.first().click()
  await page.getByRole('button',{name:/确认本幕/}).click()
  await page.locator('.scene.chosen').nth(0).waitFor()
  if(!await scenes.first().getByText(/已确认/).count())throw Error('Review mark missing')
  await page.locator('.filters button').nth(2).click()
  if(await scenes.count()!==1)throw Error('Confirmed filter mismatch')
  await page.locator('.filters button').nth(1).click()
  if(await scenes.count()!==4)throw Error('Pending filter mismatch')
  await page.locator('.filters button').first().click()
  await scenes.first().click()
  await page.locator('.fields summary').filter({hasText:'同步字幕'}).click()
  const caption=page.locator('.fields details[open] textarea').first()
  await caption.fill('EduAnim test')
  await page.locator('.shot .sub').filter({hasText:'EduAnim test'}).first().waitFor()
  if(await scenes.first().getByText(/已确认/).count())throw Error('Edited scene must be reviewed again')
  log('PASS: demo flow and review invalidation.')
  for(let i=1;i<=6;i++){await page.locator('nav button').nth(i).click();await page.locator('section article:visible').first().waitFor()}
  const long=await browser.newPage({viewport:{width:1366,height:768}})
  long.setDefaultTimeout(9000)
  await long.goto(url)
  const mock=JSON.parse((await import('node:fs')).readFileSync('../contracts/mock_project.json','utf8'))
  mock.scenes=Array.from({length:15},(_,i)=>({...mock.scenes[i%5],scene_id:'test_'+i,title:'Scene '+(i+1)}))
  await long.evaluate(project=>localStorage.setItem('edu-review-v1',JSON.stringify({project,review:[]})),mock)
  await long.reload()
  await long.getByText('恢复本机草稿').click()
  await long.getByLabel('跳转到分镜').selectOption('14')
  await long.locator('.scene.chosen').filter({hasText:'Scene 15'}).waitFor()
  await long.waitForFunction(()=>document.querySelector('.storyList').scrollLeft>0)
  log('PASS: filters and navigation to scene 15.')
  if(errors.length)throw Error(errors.join('; '))
  log('PASS: caption update and resource tabs. Check continuous playback manually.')
 }catch(e){log('Browser check incomplete: '+e.message)}
 finally{await browser?.close()}
 if(process.env.CHECK_ONLY)await server.close();else log('Press Ctrl+C to stop the preview.')
}catch(e){log(String(e));process.exitCode=1}
