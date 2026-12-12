# Sources

Every file in this repository came from the Internet Archive (archive.org). Each text file is the `_djvu.txt` OCR output of the item named below, unmodified. The MD5 values were checked against the checksums the Internet Archive publishes for each item before the files were added.

Rights marks are what the host records, not our own determination. "PDM" is the Creative Commons Public Domain Mark 1.0. The legal basis for treating the editions as public domain is in the [README](README.md).

## 1st edition (1891), *A Dictionary of Law*

| File in `1st-edition-1891/text/` | Internet Archive item | Scan by | Rights mark | Bytes | MD5 |
| --- | --- | --- | --- | ---: | --- |
| `georgetown-law-library.txt` | [dictionaryof_blac_1891_00_20160211](https://archive.org/details/dictionaryof_blac_1891_00_20160211) | Georgetown University Law Library | PDM | 6,294,752 | `09a9ff24e6a92a7c5c532781eb28e6fd` |
| `internet-archive-202209.txt` | [blacks-law-dictionary-1891_202209](https://archive.org/details/blacks-law-dictionary-1891_202209) | Uploader, 2022 | none given | 5,550,187 | `48087562883cd4d141654bb837222308` |
| `petition-of-right-scan.txt` | [blacks-law-dictionary-1st-edition-1891_Petition-of-Right](https://archive.org/details/blacks-law-dictionary-1st-edition-1891_Petition-of-Right) | Uploader "Petition of Right" | none given | 3,836,141 | `0c78af72359d4a9661004718f7ed4f4b` |

## 2nd edition (1910), *A Law Dictionary*

| File in `2nd-edition-1910/text/` | Internet Archive item | Scan by | Rights mark | Bytes | MD5 |
| --- | --- | --- | --- | ---: | --- |
| `georgetown-law-library.txt` | [lawdictionar_blac_1910_00](https://archive.org/details/lawdictionar_blac_1910_00) | Georgetown University Law Library | PDM | 8,229,686 | `182a7cab74587a9719d6df8d74fd0c04` |
| `google-books-alawdictionaryc00unkngoog.txt` | [alawdictionaryc00unkngoog](https://archive.org/details/alawdictionaryc00unkngoog) | Google Books | "not in copyright" | 8,160,362 | `b58e27c294296972455d53c169a1a1b8` |
| `google-books-R2c8AAAAIAAJ.txt` | [bub_gb_R2c8AAAAIAAJ](https://archive.org/details/bub_gb_R2c8AAAAIAAJ) | Google Books | PDM | 8,103,693 | `a355ad56828457749106badc7a54b9a1` |
| `folkscanomy-ALawDictionary1910.txt` | [ALawDictionary1910](https://archive.org/details/ALawDictionary1910) | Folksonomy collection | PDM | 8,092,289 | `0beec6f0870348aeb4e312e520f03f90` |
| `petition-of-right-scan.txt` | [blacks-law-dictionary-2nd-edition-1910_Petition-of-Right](https://archive.org/details/blacks-law-dictionary-2nd-edition-1910_Petition-of-Right) | Uploader "Petition of Right" | none given | 7,164,766 | `f344cde36ee6508d996dfe1752b5abee` |

## Page-image PDFs

Original PDFs from the Internet Archive, checked against the Archive's md5 before splitting. GitHub rejects files over 100 MiB, so the Georgetown scans are split by page range without re-encoding.

| File in repo | Archive item | Original md5 | Pages |
|---|---|---|---|
| `1st-edition-1891/pdf/georgetown-part1.pdf`, `part2` | dictionaryof_blac_1891_00_20160211 | `e316c5f5c6ce43abfdcf0703a6b49d0c` | 1 to 637, 638 to 1274 |
| `2nd-edition-1910/pdf/georgetown-part1.pdf` to `part4` | lawdictionar_blac_1910_00 | `6eeb4c8e7811c7cf9701dba4d8433773` | 336 pages each, last 334 |
| `2nd-edition-1910/pdf/google-alawdictionaryc00unkngoog.pdf` | alawdictionaryc00unkngoog | `815b7355b9200433e9bf89f1b6b284c5` | 1,328, unsplit |

## Considered and left out

- **3rd edition (1933) and later.** Not yet in the US public domain. The copies on the Internet Archive are lending copies.
- **"Black's Law Dictionary 4th Edition 1891"** ([blacks-law-dictionary-4th-edition-1891](https://archive.org/details/blacks-law-dictionary-4th-edition-1891)). The title contradicts itself and the item is 11 MB of text, much larger than the 1891 edition. We could not confirm which edition it is, so we left it out.
- **Other GitHub repositories.** `nathanReitinger/Blacks-Law-Dictionary` is a macOS app and `qyopw/BlackLawDictionarySearch` is a lookup program. Neither is a source text.
