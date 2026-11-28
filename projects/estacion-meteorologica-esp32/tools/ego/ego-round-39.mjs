const task = await taskSpace(2);
const page = task.page('p1');
await page.click('button[title="Expand"]');
await page.waitForTimeout(700);
const screenshotPath = 'C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/docs/informe/evidencias/wokwi-monitor-serial-funcionando.png';
await page.screenshot({ path: screenshotPath });
const state = await page.evaluate(() => ({
  text: (document.body?.innerText || '').slice(-4500),
  hasSecretInVisibleText: (document.body?.innerText || '').includes('KG7Z74P14V68NNVG')
}));
console.log(JSON.stringify({ screenshotPath, state }, null, 2));
