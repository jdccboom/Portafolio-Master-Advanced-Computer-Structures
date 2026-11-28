const task = await taskSpace(2);
const page = task.page("p1");
await page.press("body", "Escape");
await page.click("@176", { label: "focus sketch tab" });
await page.focus('textarea[aria-label="Editor content;Press Alt+F1 for Accessibility Options."]');
await page.keyboard.press("Control+Enter");
await page.waitForTimeout(5000);
const path = await page.screenshot({ path: "C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/docs/informe/evidencias/wokwi-simulation-attempt.png" });
console.log({ screenshot: path, tabs: await task.tabs() });
