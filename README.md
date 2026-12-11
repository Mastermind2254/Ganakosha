# GanaKosha (गणकोश)

A responsive starter application for exploring Sanskrit/Hindi words through the eight traditional three-syllable ganas. It is a runnable prototype with an in-browser prosody analyzer, search/filtering, exact-word and occurrence modes, favorites, CSV export, and JSON data import.

## Important scope and accuracy note

The bundled `data/words.json` contains 194,083 distinct lookup keys extracted from the Monier-Williams Sanskrit-English Dictionary (1899) digital corpus distributed by the Cologne Digital Sanskrit Dictionaries project. These are dictionary lookup entries, not 194,083 manually verified poetic headwords: variants, cross-references, homonyms, subentries, and unusual forms may occur. A short English meaning is heuristically extracted for the main word card; the full original dictionary entry is stored separately in `data/dictionary-entries.json` and loaded only when a user expands Details. Some meanings remain marked as needing review because automatic extraction is not reliable for every dictionary format. The source SLP1 key, record IDs, and page reference are retained for traceability. Headwords are converted to Devanagari and IAST automatically; inspect them before scholarly use.

The syllabification module is a deliberately small first-pass Devanagari akshara analyzer, not a complete Sanskrit phonology implementation. The bundled MW corpus includes precomputed summaries to make startup faster; syllable breakdowns for visible cards are calculated on demand. It handles independent vowels, dependent vowel signs, inherent अ, basic conjuncts, long vowels, anusvara/visarga, final halant consonants, and a basic positional-weight rule. It splits visible clusters more readably (for example, अग्नि as अग् + नि) and treats अंहस् as two heavy syllables in this build. It does not yet correctly resolve all Hindi schwa deletion, complex Sanskrit consonant-cluster edge cases, sandhi across word boundaries, alternate recitations, or context-sensitive verse-final weight. Results are marked as automatic and should not be treated as manually verified. The tests are smoke tests, not a scholarly gold-standard corpus.

## Requirements

- Node.js 20+ (tested with Node 22)
- No npm dependencies are required for the current static application.

## Run locally

```bash
cd gana-kosha
npm start
```

Open <http://localhost:4173>. This lightweight server serves static files only. The current implementation intentionally avoids requiring a database or external API to make the starter easy to run. The bundled corpus is large, so first load may take longer than the original demo build.

## Tests

```bash
npm test
```

## Using the interface

- Search by Devanagari, IAST transliteration (with or without diacritics), cleaned meaning, SLP1 key, syllable pattern, or gana symbol sequence. Search uses a prebuilt compact index and avoids re-sorting the full corpus on every keystroke.
- Select a gana card or use the filters. The **Starts with** filter divides large gana lists by Devanagari initial letter, and the Copy action copies a word for use in a poem.
- **Gana occurrences in words** shows any indexed word containing a matching three-syllable window.
- **Exact three-syllable words** limits results to words with exactly three detected syllables whose complete pattern is a gana.
- Expand a result to load the full original dictionary entry on demand and inspect source metadata and syllable-weight explanations.
- Favorites are stored in this browser's `localStorage`.
- Export filtered results as UTF-8 CSV with a BOM for spreadsheet compatibility.
- Import a JSON array of records. Imports are held in memory for the current session and are not persisted to the repository or a server.

### JSON import shape

```json
[
  {
    "id": "sa-example-001",
    "headword": "कमल",
    "language": "sa",
    "transliteration": "kamala",
    "meaning": "lotus",
    "pos": "noun",
    "source": "Dictionary or dataset name",
    "sourceId": "entry identifier in source",
    "license": "SPDX identifier or explicit terms URL",
    "status": "automatic",
    "kind": "headword"
  }
]
```

`language` currently uses `sa` for Sanskrit and `hi` for Hindi. The importer updates an existing record with the same `id`; otherwise it appends the record. Always include a source identifier, license, edition/access date, and attribution terms when the source provides them. The demo importer does not independently validate licenses.

## MW 1899 dataset and rebuild workflow

The checked-in `data/words.json` is the preprocessed MW 1899 corpus. It is already usable; you do not need to rerun the importer to launch the app. If you need to rebuild it from the extracted CSV:

```powershell
python scripts/import_mw1899.py path\to\mw1899-extract.csv --output data/words.json
node scripts/precompute-mw.mjs
```

The CSV extraction is produced from the Cologne MW digital data. The importer groups fragments by lookup key, converts SLP1 to Devanagari and IAST, and keeps source record IDs and page references. The precompute script adds compact `bits`, `count`, `pattern`, `initialGanaId`, and `exactGanaId` fields so the app does not fully syllabify all 194,083 records at startup. The app calculates detailed syllable explanations only for visible result cards. Cleaned meanings live in `words.json`; original dictionary entries live in `dictionary-entries.json` so they are not loaded until Details is opened.

The automatic conversion is a practical first pass, not a critical edition. Some root forms have no written vowel, and source data may include variants or subentries. The five entries for which the current analyzer detects zero syllables are still retained in the data and fall into Misc. Review and improve the analyzer separately rather than silently deleting source entries.


## Hindi WordNet integration

The app now loads the Hindi WordNet lexical data from `data/hindi-wordnet.json` alongside the existing Sanskrit corpus. The source file is the synset-based JSON conversion of the Hindi WordNet database supplied in the IIT Bombay download archive. At startup, the browser builds one searchable entry per unique Hindi headword and retains all senses for that word. This avoids duplicating full definitions and synonym lists for every occurrence of a word in multiple synsets.

Hindi entries expose definitions, part of speech, synonyms, usage examples, and synset IDs in the Details panel. Search indexes the headword, all available senses, definitions, examples, and synonyms. Exact headword matches are shown in the dedicated area immediately below the search bar; the existing broader substring results remain below.

### Hindi WordNet attribution and licensing

- Lexical resource: **Hindi WordNet**, Centre for Indian Language Technology (CFILT), Department of Computer Science and Engineering, IIT Bombay.
- Official project page: <https://www.cfilt.iitb.ac.in/wordnet/webhwn/>
- Official project page states that the **Hindi WordNet API is GNU GPL v3.0 and the lexicon is GNU FDL**. These are separate components and licenses. This project imports the lexical data, not the Java API, so the data is identified as GNU FDL and is not relicensed as GPL.
- GNU FDL 1.3: <https://www.gnu.org/licenses/fdl-1.3.html>
- The downloaded archive's own `Readme.txt` identifies its contents as Hindi WordNet 1.4, even though the archive filename is `HindiWN_1_5.zip`. The exact release label should therefore not be inferred from the archive filename.
- The official IIT Bombay page directs commercial users to contact the project. Obtain written clarification from IIT Bombay before any commercial use or monetization.

The Hindi WordNet source data is modified by conversion from the source text format into UTF-8 JSON and by integration into the GanaKosha search model. Preserve attribution and comply with all GNU FDL requirements for redistribution of the modified data, including the required license copy and modification notices. **Before making the repository/public deployment available with the bundled Hindi data, add the complete GNU FDL text and verify the applicable FDL requirements for this specific database.** The license of GanaKosha's own code does not override the source-data license.

### Hindi prosody limitation

Hindi words currently pass through the existing GanaKosha syllable/mātrā analysis engine so the interface and filters are shared. However, the current analyzer does not model Hindi schwa deletion or all pronunciation-dependent exceptions. Hindi gana and mātrā results are therefore experimental and must not be presented as linguistically verified. Dictionary meanings and synonym data are separate from these automatic prosody estimates.

### Rebuilding the Hindi WordNet JSON

The source conversion utility is `scripts/convert_hindi_wordnet.py`. Given the original IIT Bombay download archive:

```powershell
python scripts/convert_hindi_wordnet.py path\to\HindiWN_1_5.zip --output data/hindi-wordnet.json
```

The app builds its unique-word index from the synsets at runtime. Do not expand the synset data into one JSON object per word-sense: that duplicates the same definitions and synonym lists many times and produces a much larger file.

## Gana mapping

GanaKosha display notation (custom): **| = laghu (L)** and **ऽ = guru/deergh (G)**. Note that ऽ is traditionally the avagraha sign; it is used here only because this project requested it as a visual marker for guru. In scholarly exports, retain the underlying `L`/`G` bits so the custom display symbols are not mistaken for standard notation.

| Gana | Display pattern | Bits |
|---|---|---|
| य-गण (Ya) | &#124; ऽ ऽ | LGG |
| म-गण (Ma) | ऽ ऽ ऽ | GGG |
| त-गण (Ta) | ऽ ऽ &#124; | GGL |
| र-गण (Ra) | ऽ &#124; ऽ | GLG |
| ज-गण (Ja) | &#124; ऽ &#124; | LGL |
| भ-गण (Bha) | ऽ &#124; &#124; | GLL |
| न-गण (Na) | &#124; &#124; &#124; | LLL |
| स-गण (Sa) | &#124; &#124; ऽ | LLG |

Mnemonic: **यमाताराजभानसलगाः**.


## Manually expanding the dictionary

The most reliable way to add many words is to maintain a dataset file, not type words into the interface one by one. The interface's **Import JSON** feature only imports into the current browser session; it does not write back to `data/words.json`.

### Option A: Edit `data/words.json` directly

1. Stop the app with `Ctrl+C` in its terminal.
2. Open `data/words.json` in VS Code or another plain-text editor.
3. Add each entry as an object inside the JSON array, separating objects with commas.
4. Save the file, restart with `npm start`, and refresh the page.
5. Keep a backup before bulk edits. JSON must be valid; a missing comma can make the whole file fail to load.

Example record (replace the sample source details with the real source for your data):

```json
{
  "id": "hi-your-source-000001",
  "headword": "कमल",
  "language": "hi",
  "transliteration": "kamal",
  "meaning": "lotus",
  "pos": "noun",
  "source": "Name of dataset or dictionary",
  "sourceId": "source-entry-id",
  "license": "license identifier or terms URL",
  "status": "automatic",
  "kind": "headword"
}
```

Use `sa` for Sanskrit and `hi` for Hindi. Give every entry a stable unique `id`. Do not combine two different headwords just because their spellings normalize to the same form. Leave `meaning` blank if you do not have a verified meaning; do not invent one.

### Option B: Import a large CSV file into the JSON database

A helper script is included at `scripts/merge_words.py`. Make a UTF-8 CSV with a header row. Required columns are `headword` and `language`; recommended columns are `id`, `transliteration`, `meaning`, `pos`, `source`, `sourceId`, `license`, `status`, and `kind`. The script merges by stable `id`, preserving existing records that are not in the incoming file. If `id` is missing, it creates a deterministic ID from language, source, and headword. Review source IDs and licenses before using the data publicly.

```powershell
python scripts/merge_words.py --csv my_words.csv
```

By default, this updates `data/words.json`. To write a separate file for review first:

```powershell
python scripts/merge_words.py --csv my_words.csv --output data/words-review.json
```

After reviewing the output, replace `data/words.json` with it or merge again using the default output. For large datasets, precompute the summaries with `node scripts/precompute-mw.mjs` after running the MW importer. This importer does not validate legal licenses or guarantee phonological correctness.

### How the categories work

The eight main cards use the **first three detected syllables** as the primary category. Words with fewer than three detected syllables go into **Misc.** The separate “Any gana occurrence” mode still searches for matching three-syllable windows anywhere inside longer words. This is a first-pass automatic analysis, so inspect edge cases before treating the output as scholarly data.

## Suggested production architecture

For a large, trustworthy corpus, use Next.js/TypeScript or a comparable framework with PostgreSQL. Keep raw lexical entries, source/licensing metadata, morphological form type, syllable analyses, alternate readings, and precomputed gana windows in separate tables. Index `(pattern, language, syllable_count)` and `(word_id, start_syllable)` for fast filters. Ingestion jobs should be repeatable, preserve upstream identifiers, log parse failures, and re-index analyses when the engine version changes.

Source attribution: Monier-Williams, *A Sanskrit-English Dictionary* (1899), digital data from the Cologne Digital Sanskrit Dictionaries project. The 1899 printed work is old enough to be public domain in many jurisdictions, but the digital corpus may carry separate attribution, share-alike, or other terms. Check the current terms on the Cologne project website before redistributing or monetizing this bundled dataset. This project does not provide legal advice. A production-ready licensed importer, PostgreSQL migrations, authentication-backed collections, and a manually reviewed gold-standard corpus remain future work.

## Implemented vs planned

**Implemented:** responsive interface, dark mode, eight gana cards, MW 1899 dataset (194,083 lookup keys), source-key and record provenance, precomputed initial-gana summaries, normalized fast search, initial-letter filter, cleaned main-card meanings with lazy-loaded original entries, corrected handling for anusvara and word-final halant in cases such as अंहस्, copy-word action, language and syllable-count filters, exact/occurrence modes, sorting, pagination, expandable analysis/provenance, favorites, CSV export, JSON import, verse/word analyzer, automated tests.

**Planned / not production-ready:** PostgreSQL backend and migrations, persistent imports, licensed dictionary importers, reliable IAST transliteration generation, proper-noun/rarity metadata validation, robust Hindi schwa deletion, Sanskrit sandhi-aware analysis, alternate pronunciation support, phrase-level metrical scansion, synonym search, authentication and cloud collections, audio pronunciation, and a manually verified scholarly gold-standard corpus.
