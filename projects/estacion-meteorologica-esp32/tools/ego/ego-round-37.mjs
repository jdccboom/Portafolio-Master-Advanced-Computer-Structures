const task = await taskSpace(2);
const pages = await task.pages();
const page = pages[0] ?? await task.adopt((await task.tabs())[0].page);
const collapse = 'button[title="Collapse"]';
if (await page.waitForSelector(collapse, { state: 'visible', timeout: 3000 }).catch(() => false)) {
  await page.click(collapse);
  await page.waitForTimeout(800);
}
const screenshotPath = 'C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/docs/informe/evidencias/wokwi-simulacion-funcionando.png';
await page.screenshot({ path: screenshotPath });
const state = await page.evaluate(() => ({
  url: location.href,
  text: (document.body?.innerText || '').slice(-3500),
  hasSecretInVisibleText: (document.body?.innerText || '').includes('KG7Z74P14V68NNVG')
}));
console.log(JSON.stringify({ screenshotPath, state }, null, 2));
