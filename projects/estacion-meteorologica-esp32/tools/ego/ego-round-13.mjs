const task = await taskSpace(2);
const page = task.page("p1");
await page.fill("@160", "Estacion Meteorologica ESP32 DHT22");
await page.click("@162", { label: "set project public" });
await page.click("@165", { label: "confirm public save" });
await page.waitForTimeout(2500);
console.log({ url: await page.url(), title: await page.title() });
console.log(await page.snapshot({ scope: "full_page" }));
