const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@74", { label: "open ESP32 starter" });
await page.waitForTimeout(2000);
console.log({ url: await page.url(), title: await page.title() });
console.log(await page.snapshot({ scope: "full_page" }));
