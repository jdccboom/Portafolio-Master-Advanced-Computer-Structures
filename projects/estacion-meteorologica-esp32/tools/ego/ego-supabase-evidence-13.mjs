const task = await takeOverTaskSpace(2);
const tabs = await task.tabs();
const active = tabs.find((item) => item.active) ?? tabs[0];
const page = active.label ? task.page(active.label) : await task.adopt(active.page);
const state = await page.evaluate(() => ({
  url: location.href,
  title: document.title,
  buttons: [...document.querySelectorAll('button')].map((b) => ({ aria: b.getAttribute('aria-label') || '', title: b.getAttribute('title') || '', text: (b.innerText || '').trim() })).filter((b) => b.aria || b.title || b.text),
  serial: [...document.querySelectorAll('[role="tabpanel"]')].map((el) => (el.innerText || '').slice(-5000)).join('\n')
}));
console.log(JSON.stringify(state, null, 2));
