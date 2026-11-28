const task = await taskSpace("Advanced Computer Structures - Wokwi");
const page = task.page("p1");
await page.goto("https://wokwi.com", { timeout: 30000 });
await page.waitForLoadState("domcontentloaded");
console.log({
  taskSpaceId: task.spaceId,
  page: page.label,
  url: await page.url(),
  title: await page.title(),
});
console.log(await page.snapshot({ scope: "full_page" }));
