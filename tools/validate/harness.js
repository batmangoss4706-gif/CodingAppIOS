// Simulates JavaScriptCore: a bare context with no window/console/setTimeout.
const vm = require('vm'); const fs = require('fs');
module.exports = (dir='.') => {
  const ctx = vm.createContext({});
  for (const f of ['skulpt.min.js','skulpt-stdlib.js','runner.js']) vm.runInContext(fs.readFileSync(dir + '/' + f, 'utf8'), ctx, {filename: f});
  return {
    run: (code, inputs=[], ms=5000) => JSON.parse(vm.runInContext(`codepathRun(${JSON.stringify(code)}, ${JSON.stringify(JSON.stringify(inputs))}, ${ms})`, ctx)),
    grade: (code, ch, ms=5000) => JSON.parse(vm.runInContext(`codepathGrade(${JSON.stringify(code)}, ${JSON.stringify(JSON.stringify(ch))}, ${ms})`, ctx)),
  };
};
