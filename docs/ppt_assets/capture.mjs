import { chromium } from '../../frontend/node_modules/playwright-core/index.mjs'
import { mkdirSync } from 'node:fs'
import { resolve } from 'node:path'

const outDir = resolve('docs/ppt_assets')
mkdirSync(outDir, { recursive: true })

const browser = await chromium.launch({
  executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  headless: true,
  args: ['--no-sandbox', '--disable-gpu']
})

const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 })

async function waitStable(ms = 800) {
  await page.waitForTimeout(ms)
}

try {
  // 1. 首页全貌（含学段联动、4个场景卡片、2套精品课程、小智助手）
  await page.goto('http://localhost:5173/', { waitUntil: 'networkidle' })
  await page.waitForSelector('.presetCard', { timeout: 10000 }).catch(() => {})
  await waitStable(900)
  await page.screenshot({ path: resolve(outDir, '01_home.png'), fullPage: false })
  console.log('CAPTURED 01_home.png')

  // 2. 首页点开“小智”AI教研小助手 + 展示推荐方案卡片与一键填入按钮
  await page.click('.botTrigger')
  await waitStable(400)
  // 点击第一个快捷提问触发真实 DeepSeek 推荐方案卡片
  const starter = page.locator('.aiStarters button').first()
  if (await starter.count()) {
    await starter.click()
    await page.waitForSelector('.aiSugCard', { timeout: 30000 }).catch(() => {})
    await waitStable(600)
  }
  await page.screenshot({ path: resolve(outDir, '02_assistant.png'), fullPage: false })
  console.log('CAPTURED 02_assistant.png')

  // 点“一键填入创作表单”并关闭弹窗，方便展示回填后状态（可选），然后进入精品案例
  const applyBtn = page.locator('.aiApplyBtn').first()
  if (await applyBtn.count()) {
    await applyBtn.click()
    await waitStable(400)
  } else {
    await page.click('.aiClose').catch(() => {})
  }

  // 3. 点击第一套精品课程（梯度下降）进入工作台审阅页，切到第 2 幕 Manim 动画并定位到清晰帧
  const firstPreset = page.locator('.presetCard').first()
  await firstPreset.click()
  await page.waitForSelector('.studio', { timeout: 15000 })
  await waitStable(1000)
  // 切到第 2 幕（Manim 动画）
  const scenes = page.locator('.storyList .scene')
  if ((await scenes.count()) >= 2) {
    await scenes.nth(1).click()
    await waitStable(1200)
  }
  await page.screenshot({ path: resolve(outDir, '03_studio_video.png'), fullPage: false })
  console.log('CAPTURED 03_studio_video.png')

  // 4. 知识卡片 Tab
  await page.locator('nav button', { hasText: '知识卡片' }).click()
  await waitStable(500)
  await page.screenshot({ path: resolve(outDir, '04_knowledge_cards.png'), fullPage: false })
  console.log('CAPTURED 04_knowledge_cards.png')

  // 5. 随堂练习 Tab（模拟点选一道题并提交，展示即时判分与解析）
  await page.locator('nav button', { hasText: '随堂练习' }).click()
  await waitStable(400)
  const quizOpt = page.locator('.quizzes article').first().locator('button:not(.cta)').nth(1)
  if (await quizOpt.count()) {
    await quizOpt.click()
    await page.locator('.quizzes article').first().locator('button.cta').click()
    await waitStable(400)
  }
  await page.screenshot({ path: resolve(outDir, '05_quizzes.png'), fullPage: false })
  console.log('CAPTURED 05_quizzes.png')

  // 6. 符号账本 Tab（展示 Symbol Ledger 颜色与 LaTeX 规范）
  await page.locator('nav button', { hasText: '符号账本' }).click()
  await waitStable(400)
  await page.screenshot({ path: resolve(outDir, '06_symbol_ledger.png'), fullPage: false })
  console.log('CAPTURED 06_symbol_ledger.png')

  // 7. 脚本与课件 Tab
  await page.locator('nav button', { hasText: '脚本与课件' }).click()
  await waitStable(400)
  await page.screenshot({ path: resolve(outDir, '07_courseware.png'), fullPage: false })
  console.log('CAPTURED 07_courseware.png')
} finally {
  await browser.close()
}
