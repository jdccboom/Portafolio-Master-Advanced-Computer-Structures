const task = await taskSpace(2);
const page = task.page('p1');
await page.click('loc=role:button[name="Library Manager"]');
await page.waitForTimeout(800);
console.log(await page.snapshot());
