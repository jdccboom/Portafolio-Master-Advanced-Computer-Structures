const task = await taskSpace(2);
const page = task.page('p1');
await page.click('loc=href:/projects/new/esp32');
await page.waitForTimeout(1500);
console.log({ url: await page.url(), title: await page.title() });
console.log(await page.snapshot());
