const task = await taskSpace(2);
const page = task.page('p1');
await page.fill('@180', 'Estacion Meteorologica ESP32 Supabase');
await page.click('@182');
await page.click('@185');
await page.waitForTimeout(1800);
console.log({ url: await page.url(), title: await page.title() });
console.log(await page.snapshot());
