const task = await taskSpace(2);
const page = task.page('p1');
await page.click('button[aria-label="Add a new library"]');
await page.waitForTimeout(600);
console.log(await page.snapshot());
