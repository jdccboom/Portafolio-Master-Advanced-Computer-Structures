const task = await taskSpace(2);
const page = task.page('p1');
await page.goto('https://wokwi.com/');
await page.waitForTimeout(1200);
console.log(await page.snapshot({ scope: 'full_page' }));
