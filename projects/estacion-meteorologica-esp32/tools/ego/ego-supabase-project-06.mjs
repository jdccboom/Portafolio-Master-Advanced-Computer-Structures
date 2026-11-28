const task = await taskSpace(2);
const page = task.page('p1');
await page.fill('@25', 'DHT sensor library for ESPx');
await page.waitForTimeout(1200);
console.log(await page.snapshot());
