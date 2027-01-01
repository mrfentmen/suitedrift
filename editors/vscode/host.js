const assert = require('node:assert/strict');
const path = require('node:path');

if (require.main === module) {
  require('@vscode/test-electron').runTests({
    extensionDevelopmentPath:__dirname,
    extensionTestsPath:__filename,
    launchArgs:['--disable-extensions','--skip-welcome','--skip-release-notes','--disable-telemetry','--start-maximized','--disable-workspace-trust',process.env.SD_FIXTURE]
  }).catch(e=>{console.error(e);process.exitCode=1;});
}

exports.run = async function() {
  const v = require('vscode');
  const ext = v.extensions.getExtension('youssef-ali-elfar.suitedrift');
  const {tree} = await ext.activate();
  await v.commands.executeCommand('suitedrift.suites.focus');
  const refresh = ()=>v.commands.executeCommand('suitedrift.refresh');
  assert.equal(await refresh(),'1 MATCH');
  await v.workspace.fs.writeFile(v.Uri.file(path.join(process.env.SD_FIXTURE,'a.py')),Buffer.from('x=2'));
  assert.equal(await refresh(),'1 STALE');
  const [suite] = await tree.getChildren();
  assert.match(tree.getTreeItem(suite).description,/STALE/);
  const [,files,suggestions] = await tree.getChildren(suite);
  assert.equal((await tree.getChildren(files))[0].label,'a.py');
  assert.ok((await tree.getChildren(suggestions)).some(t=>t.label==='test_a.py'));
  assert.equal(tree.getTreeItem((await tree.getChildren(suggestions)).find(t=>t.testPath)).contextValue,'suggestedTest');
  if (process.env.SD_SCREENSHOT) {
    await v.window.showTextDocument(v.Uri.file(path.join(process.env.SD_FIXTURE,'test_a.py')));
    await v.commands.executeCommand('suitedrift.suites.focus');
    await v.commands.executeCommand('list.focusFirst');
    await v.commands.executeCommand('list.expand');
    await v.commands.executeCommand('list.focusDown');
    await v.commands.executeCommand('list.focusDown');
    await v.commands.executeCommand('list.expand');
    await new Promise(resolve=>setTimeout(resolve,1600));
    require('node:child_process').execFileSync('import',['-window','root',process.env.SD_SCREENSHOT]);
  }
  console.log('Explorer verified changed files and suggestions');
  console.log('SuiteDrift host verified MATCH and STALE');
};
