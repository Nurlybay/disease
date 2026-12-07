// Runs every tools/test-*.js in turn; exits 1 if any fails.
// Browser tests need Playwright and are skipped when it is not installed.
//   node tools/run-tests.js
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process');

const root = path.resolve(__dirname, '..');
let playwright = true;
try { require.resolve('playwright', { paths: [root] }); } catch (e) { playwright = false; }

const tests = fs.readdirSync(__dirname).filter(f => /^test-[\w-]+\.js$/.test(f)).sort();
const failed = [];
for (const name of tests) {
  const file = path.join(__dirname, name), source = fs.readFileSync(file, 'utf8');
  if (!playwright && /require\('(playwright|\.\/test-teacher-wizard\.js)'\)/.test(source)) {
    console.log(`skip  ${name} (needs Playwright)`);
    continue;
  }
  const started = Date.now(), run = spawnSync(process.execPath, [file], { cwd: root, encoding: 'utf8' });
  const ok = run.status === 0, seconds = ((Date.now() - started) / 1000).toFixed(1);
  console.log(`${ok ? 'ok   ' : 'FAIL '} ${name} ${seconds}s`);
  if (!ok) { failed.push(name); process.stdout.write(run.stdout.slice(-2000) + run.stderr.slice(-4000)); }
}
console.log(failed.length ? `\n${failed.length} failed: ${failed.join(', ')}` : '\nAll tests passed.');
process.exit(failed.length ? 1 : 0);
