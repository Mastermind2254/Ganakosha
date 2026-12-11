import fs from 'node:fs';
import { analyzeWord } from '../src/prosody.js';
const file = new URL('../data/words.json', import.meta.url);
const records = JSON.parse(fs.readFileSync(file, 'utf8'));
let done=0;
for (const r of records) {
  const a = analyzeWord(r.headword || '');
  r.bits = a.bits;
  r.count = a.count;
  r.pattern = a.pattern;
  r.initialGanaId = a.initialGanaId;
  r.exactGanaId = a.exactGana?.id || '';
  done++;
}
fs.writeFileSync(file, JSON.stringify(records));
console.log(`Precomputed prosody for ${done} entries.`);
