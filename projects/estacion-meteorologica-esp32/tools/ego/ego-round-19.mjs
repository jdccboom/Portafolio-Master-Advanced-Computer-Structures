const task = await taskSpace(2);
const page = task.page("p1");
await page.press("body", "Control+Enter");
await page.waitForTimeout(5000);
console.log({ url: await page.url(), title: await page.title() });
console.log(await page.snapshot({ scope: "full_page" }));
