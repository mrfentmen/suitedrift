const test = require('node:test');
const assert = require('node:assert/strict');
const {summary, executable, dashboard} = require('./extension');
const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');

test('keeps stale and missing evidence visible',()=>{
  assert.equal(summary(['MATCH','UNKNOWN','STALE','MATCH'].map(status=>({status}))), '1 STALE · 1 UNKNOWN · 2 MATCH');
});
test('rejects relative executable settings and relative PATH entries',()=>{
  assert.throws(()=>executable('./local'));
  assert.throws(()=>executable('', '.'));
  assert.equal(executable(process.execPath),process.execPath);
});
test('real CLI in a disposable repository',async t=>{
  const cwd=fs.mkdtempSync(path.join(require('node:os').tmpdir(),'SuiteDrift test '));
  t.after(()=>fs.rmSync(cwd,{recursive:true,force:true}));
  const cli=executable(process.env.SUITEDRIFT_CLI);
  const run=(file,...args)=>execFileSync(file,args,{cwd,stdio:'pipe'});
  await assert.rejects(dashboard(cwd,cli));
  run('git','init','-q');
  const read=async()=> (await dashboard(cwd,cli)).find(r=>r.suite==='default');
  assert.equal((await read()).status,'UNKNOWN');
  const file=path.join(cwd,'price file.py');
  fs.writeFileSync(file,'price=10');
  run(cli,'run',process.execPath,'-e','process.exit(0)');
  assert.equal((await read()).status,'MATCH');
  fs.writeFileSync(file,'price=12');
  const row=await read();
  assert.equal(row.status,'STALE');
  assert.deepEqual(row.changed,['price file.py']);
  assert.throws(()=>run(cli,'run',process.execPath,'-e','process.exit(1)'));
  assert.equal((await read()).status,'UNKNOWN');
});
