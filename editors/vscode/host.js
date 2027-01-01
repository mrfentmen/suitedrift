const assert = require('node:assert/strict');
const path = require('node:path');

if (require.main === module) {
  require('@vscode/test-electron').runTests({
    extensionDevelopmentPath:__dirname,
    extensionTestsPath:__filename,
    launchArgs:['--disable-extensions','--disable-workspace-trust',process.env.SD_FIXTURE]
  }).catch(e=>{console.error(e);process.exitCode=1;});
}

exports.run = async function() {
  const v = require('vscode');
  const ext = v.extensions.getExtension('youssef-ali-elfar.suitedrift');
  await ext.activate();
  const refresh = ()=>v.commands.executeCommand('suitedrift.refresh');
  assert.equal(await refresh(),'1 MATCH');
  await v.workspace.fs.writeFile(v.Uri.file(path.join(process.env.SD_FIXTURE,'a.py')),Buffer.from('x=2'));
  assert.equal(await refresh(),'1 STALE');
  console.log('SuiteDrift host verified MATCH and STALE');
};
