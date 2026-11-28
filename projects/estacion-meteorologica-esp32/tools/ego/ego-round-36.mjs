const task = await takeOverTaskSpace(2);
const tabs = await task.tabs();
const active = tabs.find((item) => item.active) ?? tabs[0];
const page = active?.label ? task.page(active.label) : await task.adopt(active.page);

const state = await page.evaluate(() => ({
  url: location.href,
  title: document.title,
  text: (document.body?.innerText || '').slice(-5000),
  buttons: [...document.querySelectorAll('button')].map((b) => ({
    text: (b.innerText || '').trim(),
    aria: b.getAttribute('aria-label') || '',
    title: b.getAttribute('title') || ''
  })).filter((b) => b.text || b.aria || b.title)
}));

const screenshotPath = 'C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/docs/informe/evidencias/wokwi-evidencia-estado-actual.png';
await page.screenshot({ path: screenshotPath });
console.log(JSON.stringify({ state, screenshotPath }, null, 2));
