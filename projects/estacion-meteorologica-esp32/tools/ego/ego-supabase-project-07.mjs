const task = await taskSpace(2);
const page = task.page('p1');
await page.click('loc=role:menuitem[name="DHT sensor library for ESPx"]');
await page.waitForTimeout(900);
await page.click('loc=role:button[name="SAVE"]');
await page.waitForTimeout(700);
console.log(await page.snapshot());
