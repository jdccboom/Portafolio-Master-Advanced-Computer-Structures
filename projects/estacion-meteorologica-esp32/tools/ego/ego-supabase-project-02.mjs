const task = await taskSpace(2);
const tabs = await task.tabs();
const active = tabs.find((item) => item.active) ?? tabs[0];
const page = active.label ? task.page(active.label) : await task.adopt(active.page);
console.log({ url: await page.url(), title: await page.title(), tabs: await task.tabs() });
console.log(await page.snapshot());
