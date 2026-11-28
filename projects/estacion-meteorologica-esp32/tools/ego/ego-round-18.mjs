const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@177", { label: "open Wokwi diagram" });
await page.waitForTimeout(1000);
const path = await page.screenshot({ path: "C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/docs/informe/evidencias/wokwi-diagram.png" });
console.log({ screenshot: path });
console.log(await page.snapshot({ scope: "full_page" }));
