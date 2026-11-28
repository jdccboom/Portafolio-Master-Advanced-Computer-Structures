const task = await taskSpace(2);
const page = task.page('p1');
const result = await page.cdp('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false, clip: { x: 460, y: 40, width: 460, height: 564, scale: 1 } });
const fs = await import('node:fs/promises');
const path = 'C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/docs/informe/evidencias/wokwi-supabase-running-v1.png';
await fs.writeFile(path, Buffer.from(result.data, 'base64'));
console.log(JSON.stringify({ path, serial: await page.evaluate(() => [...document.querySelectorAll('[role="tabpanel"]')].map((el) => (el.innerText || '').slice(-1500)).join('\n')) }, null, 2));
