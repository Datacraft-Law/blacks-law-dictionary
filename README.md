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
  pdf/     page images (Georgetown Law Library scan, split into parts)
2nd-edition-1910/
  text/    OCR text of five independent scans
  pdf/     page images
SOURCES.md     where every file came from, with checksums
```

Several scans exist for each edition, made by different libraries and volunteers. They carry different OCR errors, so a term that is garbled in one is often clean in another. Each file name starts with the scan it came from. [SOURCES.md](SOURCES.md) lists the Internet Archive identifier, the owner of the scan, its rights mark and the MD5 of each file.

## Why only two editions

Henry Campbell Black wrote the 1st and 2nd editions. In the United States, works published before 1931 are in the public domain as of 2026, which covers both. Black died in 1927, so both are also out of copyright in countries that protect works for the life of the author plus 70 years.

The 3rd edition came out in 1933 and enters the US public domain on 1 January 2029. The 4th edition (1951) and later were revised by other editors and are still protected. Scans of them exist on the Internet Archive as lending copies. Those are not open, and we have not copied them.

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
