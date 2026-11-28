const task = await taskSpace(2);
const page = task.page('p1');
await page.goto('https://wokwi.com/dashboard');
await page.waitForTimeout(1500);
console.log(await page.snapshot({ scope: 'full_page' }));
