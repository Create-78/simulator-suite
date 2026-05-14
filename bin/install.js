#!/usr/bin/env node

const fs = require('fs');
const path = require('path');
const os = require('os');

const PLUGIN_NAME = 'Simulator Suite';
const DIST_DIR = path.join(__dirname, '..', 'dist', 'claude-code');

function copyRecursive(src, dest) {
  if (!fs.existsSync(src)) return;
  const stat = fs.statSync(src);
  if (stat.isDirectory()) {
    if (!fs.existsSync(dest)) fs.mkdirSync(dest, { recursive: true });
    for (const item of fs.readdirSync(src)) {
      copyRecursive(path.join(src, item), path.join(dest, item));
    }
  } else {
    const destDir = path.dirname(dest);
    if (!fs.existsSync(destDir)) fs.mkdirSync(destDir, { recursive: true });
    fs.copyFileSync(src, dest);
  }
}

const args = process.argv.slice(2);
const isGlobal = args.includes('--global') || args.includes('-g');

console.log('');
console.log('  Simulator Suite');
console.log('  ──────────────────────────────────────────────');
console.log('');

if (isGlobal) {
  const claudeDir = path.join(os.homedir(), '.claude');
  copyRecursive(path.join(DIST_DIR, '.claude'), claudeDir);

  console.log('  ✓ Installed globally to ~/.claude/');
  console.log('');
  console.log('  /simulate and /build-personas are now available in all Claude Code projects.');
  console.log('');
  console.log('  Requires: pip install numpy scipy pandas (for Monte Carlo mode)');
  console.log('');
} else {
  const targetDir = process.cwd();
  copyRecursive(path.join(DIST_DIR, '.claude'), path.join(targetDir, '.claude'));

  if (fs.existsSync(path.join(DIST_DIR, 'simulations'))) {
    copyRecursive(path.join(DIST_DIR, 'simulations'), path.join(targetDir, 'simulations'));
  }

  console.log('  ✓ Installed to ' + targetDir);
  console.log('');
  console.log('  Open Claude Code in this folder and type:');
  console.log('');
  console.log('    /simulate                  guided mode');
  console.log('    /simulate monte-carlo      run MC directly');
  console.log('    /simulate panel            run panel directly');
  console.log('    /simulate both             run both + synthesis');
  console.log('');
  console.log('  Requires: pip install numpy scipy pandas (for Monte Carlo mode)');
  console.log('');
}
