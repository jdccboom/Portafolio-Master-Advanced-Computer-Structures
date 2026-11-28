const fs = await import('node:fs/promises');
const spaces = await listTaskSpaces();
const entry = spaces.find((item) => item.id === 2);
const task = entry?.ownership === 'user' ? await claimTaskSpace(2) : await taskSpace(2);
const pages = await task.pages();
let page = pages[0];
if (!page) {
  const tab = (await task.tabs()).find((item) => item.active) ?? (await task.tabs())[0];
  page = tab.label ? task.page(tab.label) : await task.adopt(tab.page);
}

const sketch = await fs.readFile('C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/sketch.ino', 'utf8');
const diagram = await fs.readFile('C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/diagram.json', 'utf8');

await page.click('button[aria-label="Editor content;Press Alt+F1 for Accessibility Options."]');
await page.fill('textarea[aria-label="Editor content;Press Alt+F1 for Accessibility Options."]', sketch);
await page.click('loc=role:button[name="diagram.json"]');
await page.waitForTimeout(300);
await page.fill('textarea[aria-label="Editor content;Press Alt+F1 for Accessibility Options."]', diagram);
await page.click('loc=role:button[name="SAVE"]');
await page.waitForTimeout(1000);
console.log({ url: await page.url(), title: await page.title() });
console.log((await page.snapshot()).slice(-5000));
