const task = await taskSpace(2);
const page = task.page("p1");
await page.mouse.click(500, 90, { label: "start canvas simulator" });
await page.waitForTimeout(5000);
const path = await page.screenshot({ path: "C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/docs/informe/evidencias/wokwi-after-canvas-click.png" });
console.log({ screenshot: path, url: await page.url() });
