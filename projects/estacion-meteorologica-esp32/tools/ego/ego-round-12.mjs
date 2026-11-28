const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@125", { label: "save Wokwi project" });
await page.waitForTimeout(1800);
console.log({ url: await page.url(), title: await page.title() });
console.log(await page.snapshot({ scope: "full_page" }));
