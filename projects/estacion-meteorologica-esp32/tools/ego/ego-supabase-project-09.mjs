const task = await taskSpace(2);
const page = task.page('p1');
await page.click('loc=role:button[name="sketch.ino"]');
await page.waitForTimeout(300);
await page.click('loc=role:button[name="Simulation"]');
await page.waitForTimeout(500);
console.log(await page.snapshot());
