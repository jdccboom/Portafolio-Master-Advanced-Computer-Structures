const task = await taskSpace(2);
const page = task.page('p1');
const result = await page.cdp('Page.captureScreenshot', {
  format: 'png',
  captureBeyondViewport: false,
  clip: { x: 460, y: 40, width: 460, height: 564, scale: 1 }
});
const fs = await import('node:fs/promises');
const screenshotPath = 'C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/docs/informe/evidencias/wokwi-evidencia-monitor-serial-recortada.png';
await fs.writeFile(screenshotPath, Buffer.from(result.data, 'base64'));
console.log(JSON.stringify({ screenshotPath, bytes: result.data.length }, null, 2));
