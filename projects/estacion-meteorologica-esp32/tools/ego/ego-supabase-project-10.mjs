const task = await taskSpace(2);
const page = task.page('p1');
await page.click('loc=role:button[name="Simulation"]');
await page.waitForTimeout(600);
console.log(await page.snapshot());
