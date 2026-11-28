const task = await taskSpace(2);
await task.finish({ keep: ['p1'] });
console.log('Wokwi quedó abierto para continuar manualmente.');
