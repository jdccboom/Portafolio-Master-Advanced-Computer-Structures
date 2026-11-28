const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@142", { label: "add DHT library" });
await page.waitForTimeout(500);
console.log(await page.snapshot({ scope: "full_page" }));
