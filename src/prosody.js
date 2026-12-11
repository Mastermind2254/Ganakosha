export const GANAS = [
 {id:'ya',name:'य-गण',latin:'Ya',pattern:'| ऽ ऽ',bits:'LGG',guide:'लघु गुरु गुरु'},
 {id:'ma',name:'म-गण',latin:'Ma',pattern:'ऽ ऽ ऽ',bits:'GGG',guide:'गुरु गुरु गुरु'},
 {id:'ta',name:'त-गण',latin:'Ta',pattern:'ऽ ऽ |',bits:'GGL',guide:'गुरु गुरु लघु'},
 {id:'ra',name:'र-गण',latin:'Ra',pattern:'ऽ | ऽ',bits:'GLG',guide:'गुरु लघु गुरु'},
 {id:'ja',name:'ज-गण',latin:'Ja',pattern:'| ऽ |',bits:'LGL',guide:'लघु गुरु लघु'},
 {id:'bha',name:'भ-गण',latin:'Bha',pattern:'ऽ | |',bits:'GLL',guide:'गुरु लघु लघु'},
 {id:'na',name:'न-गण',latin:'Na',pattern:'| | |',bits:'LLL',guide:'लघु लघु लघु'},
 {id:'sa',name:'स-गण',latin:'Sa',pattern:'| | ऽ',bits:'LLG',guide:'लघु लघु गुरु'}
];
const vowels = new Set([...'अआइईउऊऋॠऌॡएऐओऔ']);
const longVowels = new Set([...'आईऊॠॡएऐओऔ']);
const consonants = new Set([...'कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ']);
const dependentVowels = new Set([...'ािीुूृॄॢॣेैोौ']);
const diacritics = new Set([...'ंःँ़']);
const virama='्';
export function syllabify(word){
 const a=Array.from(String(word||'').normalize('NFC').trim()); const out=[]; let i=0;
 while(i<a.length){
   let onset='', vowel='', marks='', consonantCount=0, displayText='';
   if(vowels.has(a[i])) { vowel=a[i]; displayText=a[i]; i++; }
   else if(consonants.has(a[i])) {
     while(i<a.length && consonants.has(a[i])) {
       onset+=a[i]; consonantCount++; i++;
       if(a[i]==='़'){onset+=a[i];i++;}
       if(a[i]===virama){
         onset+=a[i];i++;
         if(i<a.length&&consonants.has(a[i])) continue;
         // A word-final halant consonant is a coda, not a vowel-bearing syllable.
         vowel=''; break;
       }
       if(i<a.length&&dependentVowels.has(a[i])){
         vowel=({'ा':'आ','ि':'इ','ी':'ई','ु':'उ','ू':'ऊ','ृ':'ऋ','ॄ':'ॠ','ॢ':'ऌ','ॣ':'ॡ','े':'ए','ै':'ऐ','ो':'ओ','ौ':'औ'})[a[i]];
         onset+=a[i];i++; break;
       }
       vowel='अ'; break;
     }
     displayText=onset;
   } else { i++; continue; }
   if(!vowel){
     // Attach a terminal consonant (e.g. स् in हस्) to the preceding syllable.
     if(out.length){out[out.length-1].text+=onset;out[out.length-1]._closed=true;}
     continue;
   }
   while(i<a.length&&diacritics.has(a[i])){marks+=a[i];displayText+=a[i];i++;}
   const intrinsic=longVowels.has(vowel)?'G':'L';
   out.push({text:displayText||onset||vowel,vowel,intrinsic,weight:intrinsic,reason:intrinsic==='G'?'दीर्घ स्वर':'ह्रस्व स्वर',_marks:marks,_onsetCount:consonantCount,_closed:false});
 }
 for(let k=0;k<out.length;k++){
   const s=out[k], next=out[k+1];
   // In a consonant cluster between vowels, display the first consonant as the prior
   // syllable's coda (kar-ma, ag-ni), while the cluster still makes that syllable guru.
   if(next&&next._onsetCount>=2){
     const first=next.text.match(/^([क-हळ]़?्)/u);
     if(first){s.text+=first[1];next.text=next.text.slice(first[1].length);}
   }
   if(s.intrinsic==='G'){s.weight='G';s.reason='दीर्घ स्वर';continue;}
   if(/[ंःँ]/u.test(s._marks)){s.weight='G';s.reason='अनुस्वार/विसर्ग से गुरु';continue;}
   if(s._closed){s.weight='G';s.reason='शब्दान्त व्यंजन से बन्द अक्षर (गुरु)';continue;}
   if(next&&next._onsetCount>=2){s.weight='G';s.reason='अगले व्यंजन-समूह के कारण गुरु (स्थिति-गुरु)';continue;}
   s.weight='L';s.reason='ह्रस्व स्वर, गुरु करने वाला कारण नहीं मिला';
 }
 return out.map(({_marks,_onsetCount,_closed,...s})=>s);
}
export function analyzeWord(word){
 const syllables=syllabify(word); const bits=syllables.map(s=>s.weight).join('');
 const matches=[]; for(let i=0;i<=bits.length-3;i++){const segment=bits.slice(i,i+3); const gana=GANAS.find(g=>g.bits===segment); if(gana) matches.push({ganaId:gana.id,ganaName:gana.name,latin:gana.latin,start:i+1,end:i+3,bits:segment,pattern:gana.pattern});}
 const initialBits=bits.slice(0,3); const initialGana=syllables.length>=3?(GANAS.find(g=>g.bits===initialBits)||null):null;
 return {word,syllables,bits,pattern:syllables.map(s=>s.weight==='L'?'|':'ऽ').join(' '),count:syllables.length,matches,initialGana,initialGanaId:initialGana?.id||null,exactGana:syllables.length===3?(GANAS.find(g=>g.bits===bits)||null):null,confidence:'automatic',notes:'प्रारम्भिक स्वचालित विश्लेषण; संयुक्ताक्षर और पद-संधि की जटिल स्थितियों में मानवीय समीक्षा आवश्यक है।'};
}
export function ganaForBits(bits){return GANAS.find(g=>g.bits===bits)||null;}
