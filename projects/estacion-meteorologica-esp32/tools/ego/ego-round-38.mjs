const task = await taskSpace(2);
const page = task.page('p1');
const data = await page.evaluate(() => ({
  viewport: { w: innerWidth, h: innerHeight },
  controls: [...document.querySelectorAll('button,[role="button"]')].map((el) => {
    const r = el.getBoundingClientRect();
    return { text: (el.innerText || '').trim(), aria: el.getAttribute('aria-label') || '', title: el.getAttribute('title') || '', x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height) };
  }).filter((x) => x.w && x.h),
  textNodes: [...document.querySelectorAll('*')].filter((el) => (el.innerText || '').trim() === 'Simulation').slice(0,5).map((el) => ({tag: el.tagName, cls: el.className, rect: (() => { const r=el.getBoundingClientRect(); return {x:r.x,y:r.y,w:r.width,h:r.height}; })() }))
}));
console.log(JSON.stringify(data, null, 2));
