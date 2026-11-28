const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@184", { label: "add sensor dependency" });
await page.waitForTimeout(300);
const search = "input[type=text]";
await page.fill(search, "Adafruit Unified Sensor");
await page.waitForTimeout(1000);
console.log(await page.snapshot({ scope: "full_page" }));
