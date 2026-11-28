const task = await taskSpace(2);
const page = task.page('p1');
await page.click('loc=href:/esp32');
await page.waitForTimeout(1200);
console.log(await page.snapshot({ scope: 'full_page' }));
