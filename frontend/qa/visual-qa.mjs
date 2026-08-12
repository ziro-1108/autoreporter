import { chromium } from 'playwright-core'
import path from 'node:path'
import { fileURLToPath } from 'node:url'


const here = path.dirname(fileURLToPath(import.meta.url))
const workDir = path.resolve(here, '../../../work')
const browser = await chromium.launch({
  executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: true,
})
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1 })
const pageErrors = []
page.on('pageerror', (error) => pageErrors.push(error.message))

await page.goto('http://127.0.0.1:5173/', { waitUntil: 'networkidle' })
await page.getByRole('heading', { name: '수질 정기 분석' }).waitFor()
await page.screenshot({ path: path.join(workDir, 'dashboard-qa.png'), fullPage: true })

await page.getByRole('button', { name: '분석 종류 등록' }).click()
await page.getByRole('dialog', { name: '분석 종류 등록' }).waitFor()
await page.waitForTimeout(250)
await page.screenshot({ path: path.join(workDir, 'analysis-modal-qa.png'), fullPage: true })
await page.getByRole('dialog', { name: '분석 종류 등록' }).getByRole('button', { name: '닫기' }).click()

await page.getByRole('button', { name: '분석 레포트 생성' }).click()
await page.getByRole('dialog', { name: '분석 레포트 생성' }).waitFor()
await page.waitForTimeout(250)
await page.screenshot({ path: path.join(workDir, 'create-modal-qa.png'), fullPage: true })
const createModalRendered = await page.getByRole('dialog', { name: '분석 레포트 생성' }).isVisible()
await page.getByRole('dialog', { name: '분석 레포트 생성' }).getByRole('button', { name: '닫기' }).click()

const failedExcelButton = page.locator('.file-button.excel.error').first()
let uploadModalVisible = false
if (await failedExcelButton.count()) {
  await failedExcelButton.click()
  const uploadDialog = page.getByRole('dialog', { name: '파일 직접 업로드' })
  await uploadDialog.waitFor()
  await page.waitForTimeout(250)
  uploadModalVisible = await uploadDialog.isVisible()
  await page.screenshot({ path: path.join(workDir, 'upload-modal-qa.png'), fullPage: true })
  await uploadDialog.getByRole('button', { name: '닫기' }).click()
}

await page.locator('.report-card').first().getByRole('button', { name: '작업 메뉴' }).click()
await page.getByRole('button', { name: '작업 삭제' }).click()
const reportDeleteDialog = page.getByRole('alertdialog', { name: '삭제 확인' })
await reportDeleteDialog.waitFor()
await page.waitForTimeout(200)
const reportDeleteVisible = await reportDeleteDialog.isVisible()
await page.screenshot({ path: path.join(workDir, 'report-delete-modal-qa.png'), fullPage: true })
await reportDeleteDialog.getByRole('button', { name: '닫기' }).click()

await page.getByRole('button', { name: '수질 정기 분석 수정', exact: true }).click()
const editDialog = page.getByRole('dialog', { name: '분석 종류 수정' })
await editDialog.waitFor()
await editDialog.getByRole('button', { name: '분석 종류 삭제' }).click()
const analysisDeleteDialog = page.getByRole('alertdialog', { name: '삭제 확인' })
await analysisDeleteDialog.waitFor()
await page.waitForTimeout(200)
const analysisDeleteVisible = await analysisDeleteDialog.isVisible()
await page.screenshot({ path: path.join(workDir, 'analysis-delete-modal-qa.png'), fullPage: true })

const result = {
  title: await page.title(),
  reportCards: await page.locator('.report-card').count(),
  createModalVisible: createModalRendered,
  uploadModalVisible,
  reportDeleteVisible,
  analysisDeleteVisible,
  pageErrors,
}
console.log(JSON.stringify(result))
await browser.close()
