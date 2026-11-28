const task = await takeOverTaskSpace(2);
const userPage = task.userPage();
const page = await task.adopt(userPage);
console.log({
  taskSpaceId: task.spaceId,
  page: page.label,
  url: await page.url(),
  title: await page.title(),
});
console.log(await page.snapshot({ scope: "full_page" }));
