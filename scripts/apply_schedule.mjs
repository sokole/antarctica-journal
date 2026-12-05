// Apply the scheduled "Where is Eric now?" status from src/data/schedule.json to src/data/site.json.
//
// Picks the latest switch whose date has arrived (in the schedule's time zone) and applies it,
// unless site.json was already updated on or after that switch's date (so manual updates win).
//
// Usage:
//   node scripts/apply_schedule.mjs                       apply today's switch, if any
//   node scripts/apply_schedule.mjs --dry-run             show what would change, change nothing
//   node scripts/apply_schedule.mjs --today 2026-12-11    pretend it's another day (for testing)
import { readFileSync, writeFileSync, appendFileSync } from 'node:fs';

const SITE = 'src/data/site.json';
const SCHEDULE = 'src/data/schedule.json';
const args = process.argv.slice(2);
const dryRun = args.includes('--dry-run');
const todayArg = args.includes('--today') ? args[args.indexOf('--today') + 1] : undefined;

const setOutput = (changed) => {
  if (process.env.GITHUB_OUTPUT) appendFileSync(process.env.GITHUB_OUTPUT, `changed=${changed}\n`);
};
const done = (msg, changed = false) => { console.log(msg); setOutput(changed); process.exit(0); };
const fail = (msg) => { console.error(`ERROR: ${msg}`); process.exit(1); };

const siteText = readFileSync(SITE, 'utf8');
const site = JSON.parse(siteText);
const schedule = JSON.parse(readFileSync(SCHEDULE, 'utf8'));

if (schedule.enabled === false) done('Schedule is turned off ("enabled": false). Nothing to do.');

const isDate = (d) => /^\d{4}-\d{2}-\d{2}$/.test(d ?? '');
const tz = schedule.timezone || 'Pacific/Auckland';
const today = todayArg ?? new Intl.DateTimeFormat('en-CA', { timeZone: tz }).format(new Date()); // YYYY-MM-DD
if (!isDate(today)) fail(`bad --today date "${today}" (use YYYY-MM-DD)`);

// Check every switch up front, so a typo fails loudly instead of silently never switching.
const stopIds = new Set(site.stops.map((s) => s.id));
const switches = schedule.switches ?? [];
switches.forEach((s, i) => {
  if (!isDate(s.date)) fail(`switch #${i + 1}: date "${s.date}" must look like 2026-12-08`);
  if (!stopIds.has(s.stop)) fail(`switch #${i + 1}: stop "${s.stop}" is not one of: ${[...stopIds].join(', ')}`);
  if (!s.note?.trim()) fail(`switch #${i + 1} (${s.date}): note is empty`);
});

const due = switches.filter((s) => s.date <= today).sort((a, b) => a.date.localeCompare(b.date)).at(-1);
if (!due) done(`Today is ${today} (${tz}). No switch is due yet.`);
if (site.statusUpdated && due.date <= site.statusUpdated) {
  done(`Today is ${today} (${tz}). Latest due switch (${due.date}, ${due.stop}) is not newer than the current status (updated ${site.statusUpdated}). Nothing to do.`);
}

// Replace only these three values, so the rest of site.json keeps its formatting.
let out = siteText;
for (const [key, value] of [['currentStop', due.stop], ['statusNote', due.note.trim()], ['statusUpdated', today]]) {
  const re = new RegExp(`("${key}"\\s*:\\s*)"(?:[^"\\\\]|\\\\.)*"`);
  if (!re.test(out)) fail(`could not find "${key}" in ${SITE}`);
  out = out.replace(re, (_, pre) => pre + JSON.stringify(value));
}
JSON.parse(out); // sanity check

console.log(`Today is ${today} (${tz}). Applying switch from ${due.date}:`);
console.log(`  currentStop: ${site.currentStop} -> ${due.stop}`);
console.log(`  statusNote:  ${due.note.trim()}`);
if (dryRun) done('(dry run: site.json not changed)');
writeFileSync(SITE, out);
done('Updated site.json.', true);
