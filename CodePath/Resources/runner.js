// CodePath runner: glue between Swift (JavaScriptCore) and Skulpt (Python in JS).
// Swift calls:
//   codepathRun(code, inputsJSON, timeLimitMs)   -> JSON string (RunResult)
//   codepathGrade(code, challengeJSON, timeLimitMs) -> JSON string (GradeResult)

// Fix: Skulpt prints floats with toPrecision(16), so 9.8 shows as 9.800000000000001
// and 0.1 + 0.2 shows as 0.3. Real Python uses the shortest round-trip digits,
// switching to scientific notation when the exponent is < -4 or >= 16.
var codepathFloatRepr = function (x) {
  if (x === 0) { return (1 / x === -Infinity) ? "-0.0" : "0.0"; }
  var neg = x < 0;
  var parts = Math.abs(x).toExponential().split("e");   // shortest unique digits
  var digits = parts[0].replace(".", "");
  var exp = parseInt(parts[1], 10);
  var out;
  if (exp < -4 || exp >= 16) {
    var mant = digits.length > 1 ? digits.charAt(0) + "." + digits.slice(1) : digits;
    out = mant + "e" + (exp < 0 ? "-" : "+") + (Math.abs(exp) < 10 ? "0" : "") + Math.abs(exp);
  } else if (exp < 0) {
    out = "0." + new Array(-exp).join("0") + digits;
  } else if (digits.length <= exp + 1) {
    out = digits + new Array(exp + 2 - digits.length).join("0") + ".0";
  } else {
    out = digits.slice(0, exp + 1) + "." + digits.slice(exp + 1);
  }
  return (neg ? "-" : "") + out;
};
(function () {
  var original = Sk.builtin.float_.prototype.str$;
  Sk.builtin.float_.prototype.str$ = function (base, sign) {
    if ((base === undefined || base === 10) && isFinite(this.v)) {
      var v = (sign === undefined || sign) ? this.v : Math.abs(this.v);
      return codepathFloatRepr(v);
    }
    return original.call(this, base, sign);
  };
})();

var codepathExecute = function (code, inputs, timeLimitMs) {
  var display = [];   // everything the user would see in a terminal (prompts, echoed input, prints)
  var printed = [];   // only what print() wrote: used for grading
  var inputIndex = 0;
  var result = { output: "", printed: "", error: null, errorType: null, line: null,
                 timedOut: false, inputsUsed: 0, needsMoreInput: false };

  Sk.configure({
    output: function (text) {
      display.push(text);
      printed.push(text);
      if (printed.length > 20000) {
        throw new Sk.builtin.RuntimeError("Too much output (over 20,000 prints). Is a loop running forever?");
      }
    },
    read: function (x) {
      if (Sk.builtinFiles === undefined || Sk.builtinFiles["files"][x] === undefined) {
        throw "File not found: '" + x + "'";
      }
      return Sk.builtinFiles["files"][x];
    },
    inputfun: function (prompt) {
      if (prompt) { display.push(String(prompt)); }
      if (inputIndex < inputs.length) {
        var v = String(inputs[inputIndex++]);
        display.push(v + "\n");
        return v;
      }
      result.needsMoreInput = true;
      throw new Sk.builtin.RuntimeError("EOF: input() was called but there was no more input to give it.");
    },
    inputfunTakesPrompt: true,
    execLimit: timeLimitMs || 5000,
    __future__: Sk.python3
  });
  Sk.execStart = Date.now();

  try {
    Sk.importMainWithBody("<stdin>", false, code, false);
  } catch (e) {
    var msg = String(e);
    var type = "Error";
    if (e && e.tp$name) { type = e.tp$name; }
    else if (e && e.constructor && e.constructor.prototype && e.constructor.prototype.tp$name) { type = e.constructor.prototype.tp$name; }
    if (e && e.traceback && e.traceback.length > 0) {
      var tb = e.traceback[e.traceback.length - 1];
      if (tb && tb.lineno) { result.line = tb.lineno; }
    }
    if (/TimeLimitError|timed out|run time limit/i.test(msg) || type === "TimeLimitError") {
      result.timedOut = true;
      type = "TimeoutError";
      msg = "TimeoutError: Your program ran too long (possible infinite loop).";
    }
    if (result.needsMoreInput) {
      type = "EOFError";
      msg = "EOFError: input() was called but there was no more input to give it.";
    }
    result.error = msg;
    result.errorType = type;
  }
  result.output = display.join("");
  result.printed = printed.join("");
  result.inputsUsed = inputIndex;
  return result;
};

var codepathRun = function (code, inputsJSON, timeLimitMs) {
  var inputs = [];
  try { inputs = JSON.parse(inputsJSON || "[]"); } catch (e) { inputs = []; }
  return JSON.stringify(codepathExecute(code, inputs, timeLimitMs));
};

// Normalise output for comparison: unify newlines, strip trailing spaces on each line, drop trailing blank lines.
var codepathNormalize = function (s) {
  var lines = String(s || "").replace(/\r\n/g, "\n").split("\n");
  for (var i = 0; i < lines.length; i++) { lines[i] = lines[i].replace(/\s+$/, ""); }
  while (lines.length > 0 && lines[lines.length - 1] === "") { lines.pop(); }
  return lines.join("\n");
};

// Remove comments and string contents so "mustUse" checks look at real code only.
var codepathCodeOnly = function (code) {
  return String(code)
    .replace(/("""[\s\S]*?"""|'''[\s\S]*?''')/g, '""')
    .replace(/"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'/g, '""')
    .replace(/#.*$/gm, "");
};

var codepathGrade = function (code, challengeJSON, timeLimitMs) {
  var ch = JSON.parse(challengeJSON);
  var tests = ch.tests || [];
  var out = { passed: true, results: [], ruleFailures: [], firstError: null };

  var stripped = codepathCodeOnly(code);
  var rules = ch.mustUse || [];
  for (var r = 0; r < rules.length; r++) {
    var re = new RegExp(rules[r].pattern, "m");
    if (!re.test(stripped)) { out.ruleFailures.push(rules[r].message); out.passed = false; }
  }
  var bans = ch.mustNotUse || [];
  for (var b = 0; b < bans.length; b++) {
    var re2 = new RegExp(bans[b].pattern, "m");
    if (re2.test(stripped)) { out.ruleFailures.push(bans[b].message); out.passed = false; }
  }

  for (var i = 0; i < tests.length; i++) {
    var t = tests[i];
    var src = code;
    // "vars": swap the starting value of given variables, to test the same program with other data.
    if (t.vars) {
      for (var key in t.vars) {
        if (!Object.prototype.hasOwnProperty.call(t.vars, key)) { continue; }
        var line = key + " = " + t.vars[key];
        var vre = new RegExp("^" + key + "[ \\t]*=(?!=).*$", "m");
        if (vre.test(src)) { src = src.replace(vre, function () { return line; }); }
        else { src = line + "\n" + src; }
      }
    }
    if (t.assertCode) { src = src + "\n\n" + t.assertCode + "\n"; }
    var res = codepathExecute(src, t.inputs || [], timeLimitMs);
    var tr = { name: t.name || ("Test " + (i + 1)), hidden: !!t.hidden, passed: true,
               expected: null, got: codepathNormalize(res.printed), error: null, errorType: null, line: null,
               inputs: t.inputs || [] };
    if (res.error) {
      tr.passed = false;
      tr.error = res.error;
      tr.errorType = res.errorType;
      // Lines past the user's code belong to the hidden checker, not the learner.
      var userLines = code.split("\n").length;
      tr.line = (res.line && res.line <= userLines) ? res.line : null;
      if (res.errorType === "AssertionError") {
        var m = res.error.replace(/^AssertionError:?\s*/, "").replace(/ on line \d+$/, "");
        tr.error = "Check failed: " + (m || "the result wasn't what was expected.");
      }
      if (!out.firstError && res.errorType !== "AssertionError") {
        out.firstError = { error: res.error, errorType: res.errorType, line: tr.line };
      }
    }
    if (tr.passed && typeof t.expectedOutput === "string") {
      tr.expected = codepathNormalize(t.expectedOutput);
      if (tr.got !== tr.expected) { tr.passed = false; }
    }
    if (!tr.passed) { out.passed = false; }
    out.results.push(tr);
  }
  return JSON.stringify(out);
};
