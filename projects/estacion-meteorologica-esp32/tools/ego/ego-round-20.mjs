const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@179", { label: "open library manager" });
await page.waitForTimeout(400);
console.log(await page.snapshot({ scope: "full_page" }));
