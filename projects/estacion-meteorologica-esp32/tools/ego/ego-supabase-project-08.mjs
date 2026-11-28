const task = await taskSpace(2);
const page = task.page('p1');
await page.click('loc=role:button[name="Simulation"]');
await page.waitForTimeout(300);
const start = 'button[aria-label="Start the simulation"]';
if (await page.waitForSelector(start, { state: 'visible', timeout: 3000 }).catch(() => false)) {
  await page.click(start);
}
await page.waitForTimeout(7000);
console.log((await page.snapshot()).slice(-6000));
