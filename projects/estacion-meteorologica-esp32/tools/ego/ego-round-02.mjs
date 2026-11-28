const task = await taskSpace(2);
const page = task.page("p1");
await page.click("@3", { label: "open Wokwi sign in" });
await page.waitForTimeout(1000);
console.log({ url: await page.url(), title: await page.title() });
console.log(await page.snapshot({ scope: "full_page" }));
await task.handOff();
