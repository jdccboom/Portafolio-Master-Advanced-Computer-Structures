const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@18", { label: "start Wokwi simulation" });
await page.waitForTimeout(7000);
const path = await page.screenshot({ path: "C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/docs/informe/evidencias/wokwi-simulacion-dht22.png" });
console.log({ screenshot: path, url: await page.url(), title: await page.title() });
console.log(await page.snapshot({ scope: "full_page" }));
