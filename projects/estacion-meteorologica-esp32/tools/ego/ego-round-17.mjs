const task = await taskSpace(2);
const page = task.page("p1");
await page.waitForTimeout(5000);
const controls = await page.evaluate(() => [...document.querySelectorAll("button")].map((button) => ({
  text: button.innerText?.trim(),
  aria: button.getAttribute("aria-label"),
  title: button.getAttribute("title"),
})).filter((item) => item.text || item.aria || item.title));
console.log(controls);
console.log(await page.snapshot({ scope: "full_page" }));
