const fs=require('fs'),binary=fs.readFileSync('game.wasm'),levels=require('./levels.json')
const e=new WebAssembly.Instance(new WebAssembly.Module(binary)).exports
e.__wasm_call_ctors?.()
const p=e.blood_alloc(101,16),b=new Uint8Array(e.memory.buffer,p,101)
for(const {grid,solution} of levels){
 b.set(Array.from(grid,Number))
 for(let i=0;i<solution.length;i++){
  const r=e.step(p,101,BigInt(solution[i]))
  if(r!==(i===solution.length-1?2n:1n))throw Error('Invalid solution '+solution+' at '+i)
 }
}
console.log('Verified '+levels.length+' levels')
fs.writeFileSync('Play.html',fs.readFileSync('shell.html','utf8').replace('LEVELDATA',JSON.stringify(levels)).replace('WASMDATA',binary.toString('base64')))
