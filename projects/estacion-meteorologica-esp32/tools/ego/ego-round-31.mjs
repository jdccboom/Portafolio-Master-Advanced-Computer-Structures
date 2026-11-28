const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@26", { label: "install DHTesp library" });
await page.waitForTimeout(1800);
console.log(await page.snapshot({ scope: "full_page" }));
