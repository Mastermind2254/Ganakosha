import csv, json, re, unicodedata, collections, os, argparse
from pathlib import Path
parser=argparse.ArgumentParser(description='Convert the Cologne MW 1899 CSV extraction into a GanaKosha dataset.')
parser.add_argument('csv_file', help='Path to mw1899-extract.csv')
parser.add_argument('--output', default='data/words.json', help='Output JSON path (default: data/words.json)')
args=parser.parse_args()
src=args.csv_file
out=args.output
# Cologne SLP1 -> Devanagari mappings, using standard inherent-a behavior.
VOWELS = {'a':'अ','A':'आ','i':'इ','I':'ई','u':'उ','U':'ऊ','f':'ऋ','F':'ॠ','x':'ऌ','X':'ॡ','e':'ए','E':'ऐ','o':'ओ','O':'औ'}
MATRA = {'a':'','A':'ा','i':'ि','I':'ी','u':'ु','U':'ू','f':'ृ','F':'ॄ','x':'ॢ','X':'ॣ','e':'े','E':'ै','o':'ो','O':'ौ'}
CONS = {'k':'क','K':'ख','g':'ग','G':'घ','N':'ङ','c':'च','C':'छ','j':'ज','J':'झ','Y':'ञ','w':'ट','W':'ठ','q':'ड','Q':'ढ','R':'ण','t':'त','T':'थ','d':'द','D':'ध','n':'न','p':'प','P':'फ','b':'ब','B':'भ','m':'म','y':'य','r':'र','l':'ल','v':'व','S':'ष','z':'श','s':'स','h':'ह','L':'ळ'}
MARKS={'M':'ं','H':'ः','~':'ँ','/':'॑','^':'॒','\\':'॑'}
IAST={'a':'a','A':'ā','i':'i','I':'ī','u':'u','U':'ū','f':'ṛ','F':'ṝ','x':'ḷ','X':'ḹ','e':'e','E':'ai','o':'o','O':'au','k':'k','K':'kh','g':'g','G':'gh','N':'ṅ','c':'c','C':'ch','j':'j','J':'jh','Y':'ñ','w':'ṭ','W':'ṭh','q':'ḍ','Q':'ḍh','R':'ṇ','t':'t','T':'th','d':'d','D':'dh','n':'n','p':'p','P':'ph','b':'b','B':'bh','m':'m','y':'y','r':'r','l':'l','v':'v','S':'ṣ','z':'ś','s':'s','h':'h','L':'ḻ','M':'ṃ','H':'ḥ','~':'m̐','/':'́','^':'̀','\\':'̱','|':'ḻ'}
ALL_VOWELS=set(VOWELS)

def clean_mw_meaning(raw):
    """Extract a compact display definition; preserve raw entry separately for audit."""
    raw=re.sub(r'\s+',' ',str(raw or '')).strip()
    if not raw: return ''
    pos_re=re.compile(r'\b(?:mfn\.|mf\.|m\.\s*f\.|m\.\s*n\.|m\.\s*f\.\s*n\.|m\.|f\.|n\.|ind\.|adv\.|interj\.|prep\.|conj\.|pron\.|adj\.|vb\.|nom\.|fem\.|masc\.|neut\.)\s*')
    matches=list(pos_re.finditer(raw))
    if matches:
        text=raw[matches[-1].end():]
    else:
        m=re.search(r'\bN\.\s+of\s+',raw,re.I)
        if not m: return ''
        text='Name of '+raw[m.end():]
    text=re.sub(r'\[[^\]]*\]',' ',text)
    text=re.sub(r'\([^)]*(?:cf\.|fr\.|deriv\.|prob\.|perhaps|probably|Greek|Gk\.)[^)]*\)',' ',text,flags=re.I)
    citations=re.compile(r'\b(?:RV|AV|VS|TS|MS|ŚB|SB|AitBr|TBr|TāṇḍyaBr|L|T|P|Ā|MBh|R|Suśr|Gk|Lat|Goth|Germ|Eng|cf|Nir|Pāṇ|Yājñ|BhP|Bhāg|Hariv|Kāś)\.(?=\s|$|[,;])',re.I)
    text=citations.sub(' ',text)
    text=re.sub(r'\b[ivxlcdm]+,\s*\d+(?:,\s*\d+)?\s*;?',' ',text,flags=re.I)
    text=re.sub(r'&c\.|etc\.|q\.v\.', ' ',text,flags=re.I)
    text=re.sub(r'\s+',' ',text).strip(' ,;:.—-')
    if not text or re.match(r'^(?:or\b|and\b|,)',text,re.I): return ''
    if len(text)>240:
        cut=text.rfind(' ',0,237);text=text[:cut if cut>100 else 237].rstrip(' ,;:.')+'…'
    return text
# Handle the transliteration's consonant clusters using inherent vowel suppression when next is not a vowel.
def to_deva(s):
    s=str(s or '').replace('|','Lh')
    out=[]; i=0
    while i<len(s):
        ch=s[i]
        if ch in CONS:
            out.append(CONS[ch])
            if i+1<len(s) and s[i+1] in VOWELS:
                out.append(MATRA[s[i+1]]); i+=2; continue
            # No vowel immediately follows: suppress the inherent vowel.
            out.append('्')
        elif ch in VOWELS:
            out.append(VOWELS[ch])
        elif ch in MARKS:
            out.append(MARKS[ch])
        elif ch in "'-_./\\":
            out.append(ch)
        else:
            out.append(ch)
        i+=1
    # A terminal halant is right for consonant-final Sanskrit roots; punctuation artifacts remain visible.
    return unicodedata.normalize('NFC',''.join(out))
def to_iast(s):
    return unicodedata.normalize('NFC',''.join(IAST.get(ch,ch) for ch in str(s or '')))
# Group records by normalized lookup key and retain each source entry's sense text.
groups={}
with open(src,encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f):
        key=(row.get('lookup_key') or row.get('headword_slp1') or '').strip()
        if not key: continue
        # Keys containing the source's rare separator are kept, but marked by transliteration.
        g=groups.setdefault(key, {'texts':[], 'page':row.get('page_column',''), 'ids':[], 'homonyms':[]})
        txt=(row.get('entry_text_english') or '').strip()
        if txt and txt not in g['texts']:
            g['texts'].append(txt)
        rid=(row.get('record_id') or '').strip()
        if rid and rid not in g['ids']: g['ids'].append(rid)
        hom=(row.get('homonym') or '').strip()
        if hom and hom not in g['homonyms']:g['homonyms'].append(hom)
records=[]
full_entries={}
for idx,(key,g) in enumerate(groups.items(),1):
    head=to_deva(key)
    # Preserve meaningful source text but keep each record manageable. All original IDs retained in metadata.
    raw_entry=' '.join(g['texts'])
    raw_entry=re.sub(r'\s+',' ',raw_entry).strip()
    if len(raw_entry)>1800: raw_entry=raw_entry[:1797].rstrip()+'…'
    meaning=clean_mw_meaning(raw_entry)
    # Rough POS hints from MW abbreviations; they are not a fully parsed grammar layer.
    pos='dictionary entry'
    pos_text=(g['texts'][0] if g['texts'] else meaning)[:180]
    if re.search(r'^\s*(?:[^.]{0,30}\s)?N\.\s+of\b', pos_text, re.I):
        pos='proper noun / name'
    else:
        m=re.search(r'\b(mfn\.|mf\.|m\.\s*f\.|m\.\s*n\.|m\.|f\.|n\.|ind\.|adv\.|interj\.|prep\.|conj\.|pron\.|adj\.)', pos_text, re.I)
        if m: pos={'m.':'noun (masculine)','f.':'noun (feminine)','n.':'noun (neuter)','mfn.':'adjective (three genders)','mf.':'adjective (masculine/feminine)','ind.':'indeclinable','adv.':'adverb','interj.':'interjection','prep.':'preposition','conj.':'conjunction','pron.':'pronoun','adj.':'adjective'}.get(m.group(1).lower(),m.group(1))
    # Don't misrepresent every dictionary subentry as a verified headword.
    record_id=f'mw1899-{idx:06d}'
    full_entries[record_id]=raw_entry
    records.append({
      'id':record_id, 'headword':head,
      'transliteration':to_iast(key), 'meaning':meaning, 'pos':pos,
      'sourceKeySLP1':key, 'sourceRecordIds':','.join(g['ids']), 'page':g['page']
    })
Path(out).parent.mkdir(parents=True,exist_ok=True)
with open(out,'w',encoding='utf-8') as f: json.dump(records,f,ensure_ascii=False,separators=(',',':'))
full_path=Path(out).parent/'dictionary-entries.json'
with open(full_path,'w',encoding='utf-8') as f: json.dump(full_entries,f,ensure_ascii=False,separators=(',',':'))
print('records',len(records),'json bytes',os.path.getsize(out),'full entries bytes',os.path.getsize(full_path))
print('sample')
for r in records[:12]: print(r['headword'],r['transliteration'],r['meaning'][:120],r['sourceKeySLP1'])
