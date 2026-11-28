const task = await taskSpace(2);
const page = task.page("p1");
await page.fill("@145", "DHT sensor library");
await page.waitForTimeout(1200);
console.log(await page.snapshot({ scope: "full_page" }));
