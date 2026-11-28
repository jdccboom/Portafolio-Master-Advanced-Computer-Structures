const task = await takeOverTaskSpace(2);
const pages = await task.pages();
const tabs = await task.tabs();
console.log({
  taskSpaceId: task.spaceId,
  pages: pages.map((item) => ({ label: item.label, openedBy: item.openedBy })),
  tabs: tabs.map((item) => ({ label: item.label, title: item.title, url: item.url, active: item.active, openedBy: item.openedBy })),
});
const page = pages[0] ?? (tabs[0] && tabs[0].page);
if (page) {
  console.log({ url: await page.url(), title: await page.title() });
  console.log(await page.snapshot({ scope: "full_page" }));
}
