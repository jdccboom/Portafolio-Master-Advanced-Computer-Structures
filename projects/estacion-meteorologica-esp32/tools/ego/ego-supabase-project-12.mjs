const task = await taskSpace(2);
const page = task.page('p1');
await page.reload();
await page.waitForTimeout(1800);
console.log(await page.snapshot());
