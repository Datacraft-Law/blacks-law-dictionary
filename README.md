# Black's Law Dictionary: public domain editions

The public domain editions of *Black's Law Dictionary*, with the full OCR text of every scan we could verify and the page images for the best of them.

| Edition | Title as published | Year | Publisher | Status |
| --- | --- | --- | --- | --- |
| 1st | *A Dictionary of Law* | 1891 | West Publishing Co., St. Paul | Public domain |
| 2nd | *A Law Dictionary* | 1910 | West Publishing Co., St. Paul | Public domain |

The 3rd edition (1933) and every later edition are not here. See [Why only two editions](#why-only-two-editions).

## What is in this repository

```
1st-edition-1891/
  text/    OCR text of three independent scans
  pdf/     page images (Georgetown Law Library scan, 2 parts)
2nd-edition-1910/
  text/    OCR text of five independent scans
  pdf/     page images (Georgetown scan in 4 parts, plus the Google scan)
structured/    entries as JSON and one Markdown file per letter, per edition
tools/         parse_blacks.py, the parser that builds structured/
SOURCES.md     where every file came from, with checksums
```

Several scans exist for each edition, made by different libraries and volunteers. They carry different OCR errors, so a term that is garbled in one is often clean in another. Each file name starts with the scan it came from. [SOURCES.md](SOURCES.md) lists the Internet Archive identifier, the owner of the scan, its rights mark and the MD5 of each file.

## Page images

Scanned page images (PDF, from the Internet Archive; checksums in [SOURCES.md](SOURCES.md)). The Georgetown scans are split by page range to stay under GitHub's 100 MiB file limit.

| Edition | PDF | Pages |
| --- | --- | --- |
| 1891 | [Georgetown part 1](1st-edition-1891/pdf/georgetown-part1.pdf) | 1 to 637 |
| 1891 | [Georgetown part 2](1st-edition-1891/pdf/georgetown-part2.pdf) | 638 to 1274 |
| 1910 | [Georgetown part 1](2nd-edition-1910/pdf/georgetown-part1.pdf) | 1 to 336 |
| 1910 | [Georgetown part 2](2nd-edition-1910/pdf/georgetown-part2.pdf) | 337 to 672 |
| 1910 | [Georgetown part 3](2nd-edition-1910/pdf/georgetown-part3.pdf) | 673 to 1008 |
| 1910 | [Georgetown part 4](2nd-edition-1910/pdf/georgetown-part4.pdf) | 1009 to 1342 |
| 1910 | [Google scan](2nd-edition-1910/pdf/google-alawdictionaryc00unkngoog.pdf) | 1 to 1328 |

## Why only two editions

Henry Campbell Black wrote the 1st and 2nd editions. In the United States, works published before 1931 are in the public domain as of 2026, which covers both. Black died in 1927, so both are also out of copyright in countries that protect works for the life of the author plus 70 years.

The 3rd edition came out in 1933 and enters the US public domain on 1 January 2029. The 4th edition (1951) and later were revised by other editors and are still protected. Scans of them exist on the Internet Archive as lending copies. Those are not open, and we have not copied them.

## Structured data

`structured/<edition>/entries.json` holds one record per dictionary entry, and `structured/<edition>/markdown/a.md` to `z.md` hold the same entries as readable Markdown. `quality.json` next to them reports how clean the parse is.

| Edition | Entries | Headwords confirmed by a second scan | Headwords repaired |
| --- | ---: | ---: | ---: |
| 1st (1891) | 17,587 | 94.1% | 116 |
| 2nd (1910) | 12,793 | 90.9% | 260 |

Each JSON entry has `headword`, `lang` (such as `Lat` or `Fr`), `pos`, `body`, `subentries` (the indented "&mdash;Subtopic." entries), `see_also`, and provenance fields: `source_scan`, `scans_agreeing`, `headword_ocr` (the garbled original when the headword was repaired) and `recovered_from` (when an entry was missing from the main scan and taken from another).

How it is built, in `tools/parse_blacks.py`:

1. Clean each scan's OCR and rejoin hyphenated line breaks.
2. Drop running page heads and page numbers.
3. Start a new entry wherever a paragraph opens with a capitalised headword.
4. Throw out entry starts that break alphabetical order and fold them into the previous entry.
5. Compare the scans. Use the one the others confirm most, repair headwords that no other scan has by matching them to near-identical ones that several scans share, and fill gaps from the other scans when three or more agree an entry exists.

Known limits. Latin maxims that the book prints as plain sentences, not capitalised headwords, are folded into the entry before them. Case citations stay inside `body` as text. About one headword in ten is confirmed by only one scan, so treat those as unchecked. Run `python3 -m pytest -q tests/ci` for the parser tests.

## Editions still under copyright

The 3rd edition (1933) was renewed by West Publishing in 1960 (renewal R264497), so it is protected in the United States until the end of 2028. The 4th edition (1951) and later are protected as well. This repository does not contain them and git is set up to refuse them: `.gitignore` excludes `private/` and any `3rd`-or-later edition folder.

If you hold a lawfully obtained copy of a later edition as plain text, put its OCR text in `private/<edition>/text/` and run the parser on it. The output stays on your machine:

```sh
python3 tools/parse_blacks.py --input private/3rd-edition-1933/text/my-copy.txt --out private/structured/3rd-edition-1933
```

The parser was tuned on the 1891 and 1910 layouts. A later edition will likely need adjustments, and its OCR quality will decide the result.

## Caveats

- **The text is raw OCR.** It has errors, broken hyphenation and page headers mixed into entries. Do not quote it without checking the page image.
- **These are 19th and early 20th century definitions.** The law has moved on. Use the dictionary for historical meaning and for terms of art that have not changed.
- **A scan being public domain does not guarantee the file is.** We list the rights mark each host gives, but we did not make these scans, and we cannot vouch for them beyond that.

## Using the text

```sh
git clone https://github.com/Datacraft-Law/blacks-law-dictionary
cd blacks-law-dictionary
grep -n -i -A8 "^MENS REA" 2nd-edition-1910/text/georgetown-law-library.txt
```

Entries are in capitals at the start of a paragraph, so searching for a capitalised term at the start of a line usually finds the entry.

## Where this fits

This repository belongs to [Datacraft Law](https://github.com/Datacraft-Law), a collection of African legal resources. Black's is an American and English dictionary, and it explains the common law terms that many African legal systems inherited, so it is a useful companion to the legislation and case law repositories there.
