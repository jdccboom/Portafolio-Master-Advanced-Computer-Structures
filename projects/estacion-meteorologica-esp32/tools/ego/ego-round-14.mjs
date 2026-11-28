const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@182", { label: "open simulation panel" });
await page.waitForTimeout(700);
console.log(await page.snapshot({ scope: "full_page" }));
