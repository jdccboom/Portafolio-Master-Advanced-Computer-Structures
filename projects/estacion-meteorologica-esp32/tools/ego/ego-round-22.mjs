const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@192", { label: "select sensor dependency" });
await page.waitForTimeout(800);
await page.click("@168", { label: "save dependency update" });
await page.waitForTimeout(1000);
console.log(await page.snapshot({ scope: "full_page" }));
