const task = await taskSpace(2);
const page = task.page('p1');
const path = 'C:/Users/david/Desktop/MASTER/_Advanced Computer Structures/Portafolio-Master-Advanced-Computer-Structures/projects/estacion-meteorologica-esp32/docs/informe/evidencias/wokwi-supabase-project-configurado.png';
await page.screenshot({ path });
console.log(path);
