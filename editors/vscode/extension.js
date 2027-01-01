'use strict';
const path = require('node:path');
const fs = require('node:fs');
const run = require('./run').invoke;

function executable(config, envPath = process.env.PATH || '') {
  if (config) {
    if (!path.isAbsolute(config)) throw Error('Use an absolute executable path');
    return config;
  }
  const name = process.platform === 'win32' ? 'suitedrift.exe' : 'suitedrift';
  for (const dir of envPath.split(path.delimiter).filter(p => path.isAbsolute(p))) {
    const file = path.join(dir, name);
    if (fs.statSync(file, {throwIfNoEntry:false})?.isFile()) return file;
  }
  throw Error('SuiteDrift not found');
}

async function dashboard(cwd, file, signal) {
  const {stdout} = await run(file, ['dashboard', '--json'], {
    cwd, signal, timeout:30000, maxBuffer:4194304, windowsHide:true
  });
  const {suites} = JSON.parse(stdout);
  if (!Array.isArray(suites) || !suites.length || !suites.every(r =>
    typeof r.suite === 'string' && ['MATCH','STALE','UNKNOWN'].includes(r.status) &&
    Array.isArray(r.changed) && r.changed.every(f => typeof f === 'string')
  )) throw Error('Invalid dashboard');
  return suites;
}

function summary(rows) {
  return ['STALE','UNKNOWN','MATCH'].map(s => {
    const count = rows.filter(r => r.status === s).length;
    return count ? count + ' ' + s : '';
  }).filter(Boolean).join(' · ');
}

function activate(context) {
  const v = require('vscode');
  const w = v.workspace;
  const {provider,suiteNode} = require('./sidebar');
  const tree = provider(v);
  const notice = label => tree.replace([{label,icon:'info'}]);
  context.subscriptions.push(tree, v.window.registerTreeDataProvider('suitedrift.suites',tree));
  const bar = v.window.createStatusBarItem('suitedrift.results', v.StatusBarAlignment.Left, 25);
  bar.name = 'SuiteDrift';
  bar.command = 'suitedrift.show';
  const config = () => w.getConfiguration('suitedrift');
  let timer, controller, generation = 0, closed = false;
  function cancel() {
    generation++;
    clearTimeout(timer);
    controller?.abort();
    tree.replace([]);
  }
  function render(text, hint) {
    bar.text = '$(beaker) SuiteDrift  ' + text;
    bar.tooltip = hint;
    bar.show();
  }
  async function refresh(show = false) {
    cancel();
    if (closed || !w.isTrusted || !w.workspaceFolders?.length) return bar.hide();
    const id = generation;
    controller = new AbortController();
    const signal = controller.signal;
    notice('Checking saved files…');
    render('Checking…', 'Comparing saved files');
    let cli;
    try {
      cli = config().get('executable') ? executable(config().get('executable')) : require('./run').bundled(config());
    } catch {
      notice('Set the Python 3.11+ path in SuiteDrift settings.');
      render('Setup', 'Check Python 3.11+ and Git');
      if (show) {
        const action = await v.window.showInformationMessage('Check your Python 3.11+ runtime or custom CLI path.', 'Settings', 'Install guide');
        if (action === 'Settings') await v.commands.executeCommand('workbench.action.openSettings','@ext:youssef-ali-elfar.suitedrift');
        if (action === 'Install guide') await v.env.openExternal(v.Uri.parse('https://github.com/youssef-ali-elfar/suitedrift#try-it'));
      }
      return;
    }
    const items = [], rows = [], nodes = [];
    let failed = 0;
    for (const folder of w.workspaceFolders) {
      if (signal.aborted) return;
      try {
        const list = await dashboard(folder.uri.fsPath, cli, signal);
        for (const row of list) {
          rows.push(row);
          nodes.push(suiteNode(row,folder,cli,signal));
          items.push({label:row.status + '   ' + row.suite, description:folder.name,
            detail:'Last run ' + (row.last_result || 'unknown') + ' · ' + row.changed.length + ' changed', row});
        }
      } catch {
        failed++;
        nodes.push({label:folder.name,description:'Unavailable',icon:'warning',tooltip:'Check Git and the SuiteDrift executable.'});
        items.push({label:'Unavailable', description:folder.name,
          detail:'Check Git and the CLI path. Try suitedrift dashboard --json in this folder.'});
      }
    }
    if (id !== generation) return;
    tree.replace(nodes);
    const text = [summary(rows), failed ? failed + ' unavailable' : ''].filter(Boolean).join(' · ');
    render(text, 'Saved files only. Click to refresh and inspect suites.');
    if (show) {
      const selected = await v.window.showQuickPick(items,{title:'SuiteDrift · saved files',placeHolder:'Choose a suite to inspect changed paths',matchOnDescription:true});
      if (!selected?.row || closed) return;
      const row = selected.row;
      if (row.changed.length) {
        await v.window.showQuickPick(row.changed.map(f=>({label:JSON.stringify(f)})),{title:row.suite + ' · paths at last refresh',placeHolder:'Filter changed files'});
      } else {
        v.window.showInformationMessage(row.status === 'MATCH' ? 'Saved files match the recorded scope.' : 'No usable passing result. Rerun the suite in your terminal.');
      }
    }
    return text;
  }
  function schedule() {
    cancel();
    if (!w.workspaceFolders?.length) return bar.hide();
    notice('Waiting for saves…');
    render('Pending', 'Waiting for saves to finish');
    timer = setTimeout(()=>refresh(), 900);
  }
  context.subscriptions.push(bar, {dispose(){ closed = true; cancel(); }},
    v.commands.registerCommand('suitedrift.getStarted',()=>v.commands.executeCommand('workbench.action.openWalkthrough','youssef-ali-elfar.suitedrift#welcome',false)),
    v.commands.registerCommand('suitedrift.runTest',node=>require('./run').start(v,config(),node,()=>refresh())),
    v.commands.registerCommand('suitedrift.record',()=>require('./run').record(v,config(),()=>refresh())),
    v.commands.registerCommand('suitedrift.refresh',()=>refresh()),
    v.commands.registerCommand('suitedrift.show',()=>refresh(true)),
    w.onDidSaveTextDocument(doc=>{if (config().get('refreshOnSave') && w.getWorkspaceFolder(doc.uri)) schedule();}),
    w.onDidChangeConfiguration(e=>{if(e.affectsConfiguration('suitedrift')) schedule();}),
    w.onDidChangeWorkspaceFolders(schedule));
  return refresh().then(()=>({tree}));
}
module.exports = {activate, dashboard, summary, executable};
