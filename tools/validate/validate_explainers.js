// Checks every explainer: line numbers, actor ids, and that the narrated output matches running the code.
const h = require('./harness.js')(process.argv[2] || '../../CodePath/Resources');
const c = require(process.argv[3] || '../../CodePath/Resources/python.json');
let problems = 0, n = 0, steps = 0;
for (const u of c.units) for (const l of u.lessons) {
  const ex = l.explainer; if (!ex) { console.log('MISSING', l.id); problems++; continue; }
  n++; steps += ex.steps.length;
  const ids = new Set(); const outs = [];
  ex.steps.forEach((s, i) => {
    if (s.line !== undefined && (s.line < 0 || s.line >= ex.code.length)) { console.log('BAD LINE', l.id, i, s.line); problems++; }
    for (const a of (s.add || [])) ids.add(a.id);
    for (const up of (s.update || [])) if (!ids.has(up.id)) { console.log('UPDATE UNKNOWN', l.id, i, up.id); problems++; }
    for (const f of (s.focus || [])) if (!ids.has(f)) { console.log('FOCUS UNKNOWN', l.id, i, f); problems++; }
    for (const r of (s.remove || [])) { if (!ids.has(r)) { console.log('REMOVE UNKNOWN', l.id, i, r); problems++; } ids.delete(r); }
    if (s.out !== undefined) outs.push(s.out);
    if (!s.say || s.say.length > 260) { console.log('SAY LENGTH', l.id, i, (s.say||'').length); problems++; }
  });
  const r = h.run(ex.code.join('\n'), ex._inputs || []);
  if (r.error) { console.log('CODE ERROR', l.id, r.error); problems++; continue; }
  const got = r.printed.replace(/\s+$/, ''); const want = outs.join('\n');
  if (got !== want) { console.log('OUTPUT MISMATCH', l.id, '\n  program:', JSON.stringify(got), '\n  video:  ', JSON.stringify(want)); problems++; }
}
console.log(n, 'explainers,', steps, 'steps,', problems, 'problems');
