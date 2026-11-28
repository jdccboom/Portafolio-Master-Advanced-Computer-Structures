const task = await taskSpace(2);
const page = task.page("p1");
await page.click('loc=role:button[name="Simulation"]', { label: "expand simulation panel" });
await page.waitForTimeout(1000);
console.log(await page.snapshot({ scope: "full_page" }));
