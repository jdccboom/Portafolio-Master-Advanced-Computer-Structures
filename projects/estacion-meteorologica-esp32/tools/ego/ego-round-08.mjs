const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@133", { label: "open library manager" });
await page.waitForTimeout(800);
console.log(await page.snapshot({ scope: "full_page" }));
