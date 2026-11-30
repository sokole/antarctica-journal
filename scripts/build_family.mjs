#!/usr/bin/env node
/**
 * Build the password-protected family page (for the boys) ON THIS LAPTOP.
 *
 * Why local? The GitHub repo is public, so the readable text must never be committed.
 * This script reads private notes from FAMILY_SRC (default: ./family-src, which is git-ignored),
 * turns them into one HTML page with photos embedded, and encrypts it with StatiCrypt into
 * public/family/index.html. Only that ENCRYPTED file is committed and published.
 *
 * Notes format: one Markdown file per note, named like 2026-12-14-hello-boys.md.
 * The first "# Heading" line is the title. Photos sit next to the .md file and are
 * referenced as ![what it shows](photo.jpg); they are shrunk to 1200 px and embedded.
 *
 * Usage:
 *   npm run family                       (asks for the password)
 *   FAMILY_PASSWORD=... npm run family   (non-interactive)
 *   FAMILY_SRC="C:/path/to/notes" npm run family
 *
 * IMPORTANT: always use the same password, or the boys' saved "remember me" stops working.
 */
import { readdir, readFile, writeFile, mkdir, rm, stat } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { marked } from 'marked';
import sharp from 'sharp';

const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const src = path.resolve(process.env.FAMILY_SRC || path.join(repo, 'family-src'));
const tmpDir = path.join(repo, 'family-build');
const outDir = path.join(repo, 'public', 'family');

if (!existsSync(src) || (await readdir(src)).filter((f) => f.endsWith(".md")).length === 0) {
  await mkdir(src, { recursive: true });
  await writeFile(
    path.join(src, '2026-12-01-welcome.md'),
    '# Hi boys!\n\nThis is our secret page. Only our family has the password.\n\nI love you and I will write here as often as I can!\n\n- Dad\n',
  );
  console.log(`Created ${src} with a sample note. Edit it, then run this again.`);
}

const files = (await readdir(src)).filter((f) => f.endsWith('.md')).sort().reverse(); // newest first
if (files.length === 0) {
  console.error(`No .md notes found in ${src}`);
  process.exit(1);
}

const escapeHtml = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

async function inlineImages(md, dir) {
  const re = /!\[([^\]]*)\]\(([^)\s]+)\)/g;
  let out = md;
  for (const [whole, alt, ref] of md.matchAll(re)) {
    if (/^(https?:|data:)/.test(ref)) continue;
    const file = path.resolve(dir, decodeURIComponent(ref));
    if (!existsSync(file)) {
      console.warn(`  missing image: ${ref}`);
      continue;
    }
    const buf = await sharp(file).rotate().resize({ width: 1200, height: 1200, fit: 'inside', withoutEnlargement: true }).jpeg({ quality: 75 }).toBuffer();
    out = out.replace(whole, `![${alt}](data:image/jpeg;base64,${buf.toString('base64')})`);
  }
  return out;
}

const notes = [];
for (const f of files) {
  const raw = await readFile(path.join(src, f), 'utf8');
  const date = f.match(/^(\d{4}-\d{2}-\d{2})/)?.[1] ?? '';
  const md = await inlineImages(raw, src);
  notes.push(`<article><div class="date">${escapeHtml(date)}</div>${marked.parse(md)}</article>`);
  console.log(`  + ${f}`);
}

const html = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>For my boys</title>
<style>
  body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;font-size:19px;line-height:1.6;background:#eaf4fb;color:#1b1b1b}
  header{background:#0b3954;color:#fff;padding:1rem}
  header h1{margin:0;font-size:1.6rem} header a{color:#fff}
  main{max-width:44rem;margin:0 auto;padding:1rem}
  article{background:#fff;border-radius:14px;padding:1rem 1.25rem;margin:1rem 0;box-shadow:0 1px 3px rgba(0,0,0,.1)}
  article h1{font-size:1.4rem;color:#0b3954;margin:.2rem 0 .6rem}
  .date{color:#4a5a66;font-size:.85rem}
  img{max-width:100%;height:auto;border-radius:10px}
</style></head>
<body><header><h1>&#x2764;&#xFE0F; For my boys</h1><a href="../">&larr; Back to the journal</a></header>
<main>${notes.join('\n')}</main></body></html>`;

await rm(tmpDir, { recursive: true, force: true });
await mkdir(tmpDir, { recursive: true });
await writeFile(path.join(tmpDir, 'index.html'), html);

const args = [
  path.join(repo, 'node_modules', 'staticrypt', 'cli', 'index.js'),
  path.join(tmpDir, 'index.html'),
  '-d', outDir,
  '--short',
  '--remember', '60',
  '--template-title', 'Family page',
  '--template-instructions', 'This page is just for our family. Type the secret password!',
  '--template-button', 'OPEN',
  '--template-color-primary', '#d1495b',
  '--template-color-secondary', '#eaf4fb',
];
if (process.env.FAMILY_PASSWORD) args.push('-p', process.env.FAMILY_PASSWORD);
// cwd = repo so StatiCrypt keeps its salt in .staticrypt.json (committed; it is not secret).
const outFile = path.join(outDir, 'index.html');
const before = existsSync(outFile) ? (await stat(outFile)).mtimeMs : 0;
const r = spawnSync(process.execPath, args, { cwd: repo, stdio: 'inherit' });
await rm(tmpDir, { recursive: true, force: true });
if (r.status !== 0) process.exit(r.status ?? 1);
// StatiCrypt exits 0 without writing anything if its password prompt gets no input
// (e.g. run from a non-interactive shell). Catch that instead of reporting success.
if (!existsSync(outFile) || (await stat(outFile)).mtimeMs <= before) {
  console.error('\nNo encrypted page was written. Run this in a regular terminal so you can type the password,');
  console.error('or set FAMILY_PASSWORD for a non-interactive run.');
  process.exit(1);
}
console.log(`\nEncrypted family page written to ${path.relative(repo, path.join(outDir, 'index.html'))}`);
console.log('Commit and push public/family/index.html to publish. Your notes in family-src/ stay private.');
