const h = require('./harness.js')('../../CodePath/Resources');
const c = require('../../CodePath/Resources/python.json');
let fails = 0, n = 0;
for (const u of c.units) for (const l of u.lessons) {
  n++;
  for (const s of l.sections) {
    if (s.kind === 'code') {
      const r = h.run(s.code, ['Ana']);
      if (r.error) { console.log('SECTION ERR', l.id, r.error); fails++; }
    }
    if (s.kind === 'quiz' && !(s.answer >= 0 && s.answer < s.options.length)) { console.log('QUIZ', l.id); fails++; }
  }
  for (const key of ['challenge', 'stretch']) {
    const ch = l[key]; if (!ch) continue;
    const g = h.grade(ch.solution, ch);
    if (!g.passed) { console.log('SOLUTION FAILS', l.id, key, JSON.stringify(g, null, 1)); fails++; }
    const g2 = h.grade(ch.starterCode, ch);
    if (g2.passed) { console.log('STARTER PASSES', l.id, key); fails++; }
    if (ch.hints.length !== 3) { console.log('HINTS', l.id); }
  }
}
console.log(n, 'lessons;', fails, 'problems');
