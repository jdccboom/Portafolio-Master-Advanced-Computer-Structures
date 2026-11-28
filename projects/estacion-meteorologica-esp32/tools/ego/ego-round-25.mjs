const task = await taskSpace(2);
const page = task.page("p1");
await page.mouse.move(760, 120, { label: "activate simulator panel" });
await page.waitForTimeout(500);
const path = await page.screenshot({ path: "C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/docs/informe/evidencias/wokwi-panel-hover.png" });
console.log({ screenshot: path });
