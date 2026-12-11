import test from 'node:test';
import assert from 'node:assert/strict';
import {GANAS, syllabify, analyzeWord, ganaForBits} from '../src/prosody.js';

test('the traditional mnemonic maps to all eight unique patterns',()=>{
 assert.equal(GANAS.length,8); assert.equal(new Set(GANAS.map(g=>g.bits)).size,8);
 for(const g of GANAS){assert.equal(g.bits.length,3);assert.equal(ganaForBits(g.bits).id,g.id)}
});
test('short and long independent vowels are recognized',()=>{
 assert.equal(syllabify('अ').length,1);assert.equal(syllabify('अ')[0].weight,'L');
 assert.equal(syllabify('आ')[0].weight,'G');
});
test('dependent long vowel signs make the syllable heavy',()=>{
 const a=syllabify('का');assert.equal(a.length,1);assert.equal(a[0].weight,'G');
});
test('anusvara and visarga can make a syllable heavy',()=>{
 assert.equal(syllabify('अं')[0].weight,'G');assert.equal(syllabify('अः')[0].weight,'G');
});
test('consonant clusters are represented and can create positional weight',()=>{
 const a=syllabify('अक्त');assert.ok(a.length>=1);assert.ok(a.every(s=>s.text.length>0));
});
test('analysis returns three-syllable windows only where three syllables exist',()=>{
 const a=analyzeWord('कमल');assert.equal(a.count,3);assert.equal(a.matches.length,1);
 const b=analyzeWord('अआअ');assert.equal(b.count,3);assert.equal(b.matches.length,1);
});
test('Unicode NFC normalization preserves Devanagari input',()=>{
 const word='कि'.normalize('NFD');assert.equal(syllabify(word.normalize('NFC'))[0].text,'कि');
});

test('GanaKosha custom display symbols are used and initial category is computed',()=>{
 assert.equal(GANAS.find(g=>g.id==='ya').pattern,'| ऽ ऽ');
 assert.equal(GANAS.find(g=>g.id==='ma').pattern,'ऽ ऽ ऽ');
 const a=analyzeWord('कमल');
 assert.equal(a.initialGanaId,'na');
 assert.equal(a.pattern,'| | |');
 const short=analyzeWord('आ');
 assert.equal(short.initialGanaId,null);
});


test('anusvara syllable and final halant are counted as guru in अंहस्', () => {
  const a = analyzeWord('अंहस्');
  assert.equal(a.count, 2);
  assert.equal(a.bits, 'GG');
  assert.deepEqual(a.syllables.map(s => s.text), ['अं', 'हस्']);
});

test('consonant clusters split for readable syllable display and positional weight', () => {
  const a = analyzeWord('अग्नि');
  assert.deepEqual(a.syllables.map(s => s.text), ['अग्', 'नि']);
  assert.equal(a.bits, 'GL');
  assert.equal(a.syllables[0].weight, 'G');
});
