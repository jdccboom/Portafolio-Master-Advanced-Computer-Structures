const spaces = await listTaskSpaces();
const entry = spaces.find((item) => item.id === 2);
const task = entry?.ownership === 'user' ? await claimTaskSpace(2) : await taskSpace(2);
const tabs = await task.tabs();
const active = tabs.find((item) => item.active) ?? tabs[0];
const page = active?.label ? task.page(active.label) : await task.adopt(active.page);
console.log(JSON.stringify({ ownership: task.ownership, page: page.label, tabs: await task.tabs(), snapshot: await page.snapshot() }, null, 2));
