#!/usr/bin/env python3
"""Turn raw OCR text of Black's Law Dictionary into structured entries.

Pipeline, per scan: clean -> paragraphs -> entry starts -> alphabetical sanity filter.
Across scans: pick the scan whose headwords the others confirm most, then repair
garbled headwords by voting against the other scans.

Standard library only. Usage:
	parse_blacks.py --edition 2nd-edition-1910 --year 1910 --out structured/2nd-edition-1910
	parse_blacks.py --input path/to/one.txt --out some/dir       # any plain-text OCR file
"""
from __future__ import annotations

import argparse
import bisect
import difflib
import json
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

LANG_TAGS = (
	'Law Lat.', 'Lat.', 'L. Fr.', 'Law Fr.', 'Fr.', 'Gr.', 'Sax.', 'Span.', 'Ger.', 'Norm.',
	'Scot.', 'Ital.', 'Hind.', 'Dutch', 'Old Eng.', 'Eng.', 'Port.', 'Arab.',
)
POS = r'(?:n|v|adj|adv|a|prep|pl|inf|pron)'
HEAD_RE = re.compile(r"^[\W_]{0,3}(?:[A-Za-z]{1,2}\s)?([A-Z][A-Za-z0-9'\u2019\-,;&()/ ]{1,70}?)\s?[.*:]\s+(?=\S)")
HEAD_COMMA_RE = re.compile(r"^[\W_]{0,3}(?:[A-Za-z]{1,2}\s)?([A-Z][A-Z0-9'\u2019\-;&()/ ]{1,60}?),\s+(?=(?:in|an?|the|See)\s)")
SUB_RE = re.compile(r"^[\u2014\u2013\-]{1,2}\s?([A-Z][^.]{1,60}?)[.:]\s+(?=\S)")
POS_TAIL_RE = re.compile(r',\s*(' + POS + r')$')
SEE_RE = re.compile(r'\bSee\s+([A-Z][A-Za-z0-9\'\u2019\- ]{1,60}?)(?=[.;,]|$)')
RUNNING_HEAD_MAX_TOKENS = 6


def clean_text(raw: str) -> str:
	text = unicodedata.normalize('NFKC', raw)
	text = text.replace('\x0c', '\n\n').replace('­', '')
	text = re.sub(r'[ \t]+', ' ', text)
	return text


def to_paragraphs(text: str) -> list[str]:
	paras: list[str] = []
	for block in re.split(r'\n\s*\n', text):
		lines = [ln.strip() for ln in block.split('\n') if ln.strip()]
		if not lines:
			continue
		joined = ''
		for ln in lines:
			if joined.endswith('-') and ln[:1].islower() and not joined.endswith('--'):
				joined = joined[:-1] + ln
			else:
				joined = (joined + ' ' + ln).strip()
		paras.append(joined)
	return paras


def is_running_head(p: str) -> bool:
	toks = p.split()
	if not toks or len(toks) > RUNNING_HEAD_MAX_TOKENS:
		return False
	if p.rstrip().endswith('.') and len(toks) > 1:
		return False
	letters = [c for c in p if c.isalpha()]
	if not letters:
		return True  # bare page number or rule
	upper = sum(c.isupper() for c in letters) / len(letters)
	return upper > 0.8 and head_match(p) is None


def norm_key(headword: str) -> str:
	return re.sub(r'[^a-z]', '', headword.lower())


def upper_ratio(h: str) -> float:
	letters = [c for c in h if c.isalpha()]
	return sum(c.isupper() for c in letters) / len(letters) if letters else 0.0


def head_match(p: str) -> tuple[str, str, str | None] | None:
	"""Return (headword, rest_of_paragraph, part_of_speech) if p opens a dictionary entry."""
	for rx in (HEAD_RE, HEAD_COMMA_RE):
		m = rx.match(p)
		if not m:
			continue
		h = m.group(1).strip(' ,;')
		h = re.sub(r'(?<=[A-Z])- (?=[A-Z])', '', h)
		pos = None
		pm = POS_TAIL_RE.search(h)
		if pm:
			pos = pm.group(1)
			h = h[:pm.start()].strip(' ,;')
		if upper_ratio(h) < 0.75 or not h[:2].isupper() or not valid_headword(h):
			continue
		return h, p[m.end():].strip(), pos
	return None


def valid_headword(h: str) -> bool:
	letters = re.sub(r'[^A-Za-z]', '', h)
	if len(letters) < 2 or len(h) > 70:
		return False
	if not re.search(r'[AEIOUY]', letters):
		return False
	if sum(c.isdigit() for c in h) > 2:
		return False
	return True


def lis_mask(keys: list[str], width: int = 2) -> list[bool]:
	"""True for entries kept in the longest non-decreasing run of key prefixes."""
	pre = [k[:width] for k in keys]
	tails: list[str] = []
	tail_idx: list[int] = []
	prev = [-1] * len(pre)
	for i, v in enumerate(pre):
		pos = bisect.bisect_right(tails, v)
		if pos == len(tails):
			tails.append(v)
			tail_idx.append(i)
		else:
			tails[pos] = v
			tail_idx[pos] = i
		prev[i] = tail_idx[pos - 1] if pos > 0 else -1
	keep = [False] * len(pre)
	k = tail_idx[-1] if tail_idx else -1
	while k != -1:
		keep[k] = True
		k = prev[k]
	return keep


def split_lang(body: str) -> tuple[str | None, str]:
	for tag in LANG_TAGS:
		if body.startswith(tag + ' ') or body.startswith(tag + ','):
			return tag.rstrip('.'), body[len(tag):].lstrip(' ,')
	return None, body


def parse_scan(raw: str) -> tuple[list[dict[str, Any]], dict[str, int]]:
	paras = to_paragraphs(clean_text(raw))
	starts: list[dict[str, Any]] = []
	stats = {'paragraphs': len(paras), 'running_heads': 0, 'continuations': 0, 'subentries': 0}
	for p in paras:
		hm = head_match(p)
		sm = SUB_RE.match(p)
		if hm:
			starts.append({'headword': hm[0], 'body': hm[1], 'pos': hm[2], 'subentries': []})
		elif sm and starts:
			starts[-1]['subentries'].append({'term': sm.group(1).strip(), 'body': p[sm.end():].strip()})
			stats['subentries'] += 1
		elif is_running_head(p):
			stats['running_heads'] += 1
		elif starts:
			if starts[-1]['subentries']:
				starts[-1]['subentries'][-1]['body'] += ' ' + p
			else:
				starts[-1]['body'] = (starts[-1]['body'] + '\n\n' + p).strip()
			stats['continuations'] += 1
	keys = [norm_key(x['headword']) for x in starts]
	keep = lis_mask(keys)
	entries: list[dict[str, Any]] = []
	stats['out_of_order_merged'] = 0
	for x, ok in zip(starts, keep):
		if ok or not entries:
			entries.append(x)
		else:
			entries[-1]['body'] += '\n\n' + x['headword'] + '. ' + x['body']
			entries[-1]['subentries'] += x['subentries']
			stats['out_of_order_merged'] += 1
	for e in entries:
		lang, rest = split_lang(e['body'])
		e['lang'] = lang
		e['body'] = rest
	stats['entries'] = len(entries)
	return entries, stats


def build_index(scans: dict[str, list[dict[str, Any]]]) -> dict[str, set[str]]:
	idx: dict[str, set[str]] = defaultdict(set)
	for name, ents in scans.items():
		for e in ents:
			idx[norm_key(e['headword'])].add(name)
	return idx


def reconcile(scans: dict[str, list[dict[str, Any]]]) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
	idx = build_index(scans)
	score = {}
	for name, ents in scans.items():
		score[name] = sum(1 for e in ents if len(idx[norm_key(e['headword'])]) > 1)
	primary = max(score, key=lambda n: score[n])
	buckets: dict[str, list[str]] = defaultdict(list)
	for k, who in idx.items():
		if len(who) >= 2 and len(k) >= 2:
			buckets[k[:2]].append(k)
	out: list[dict[str, Any]] = []
	repaired = 0
	for e in scans[primary]:
		k = norm_key(e['headword'])
		agree = len(idx[k]) - 1
		rec = dict(e)
		rec['headword_ocr'] = None
		if agree == 0 and len(k) >= 4:
			cands = difflib.get_close_matches(k, buckets.get(k[:2], []), n=1, cutoff=0.86)
			if cands:
				fixed = cands[0]
				donor = next((x for n, ents in scans.items() if n != primary for x in ents if norm_key(x['headword']) == fixed), None)
				if donor:
					rec['headword_ocr'] = e['headword']
					rec['headword'] = donor['headword']
					agree = len(idx[fixed]) - 1
					repaired += 1
		rec['scans_agreeing'] = max(agree, 0)
		out.append(rec)
	present = {norm_key(e['headword']) for e in out}
	recovered = 0
	ranked = sorted((n for n in scans if n != primary), key=lambda n: -score[n])
	for k, who in sorted(idx.items()):
		if len(who) < 3 or k in present or len(k) < 3:
			continue
		donor = None
		for n in ranked:
			donor = next((x for x in scans[n] if norm_key(x['headword']) == k), None)
			if donor and len(donor['body']) >= 20:
				donor = dict(donor, recovered_from=n)
				break
			donor = None
		if not donor:
			continue
		donor.update({'headword_ocr': None, 'scans_agreeing': len(who) - 1})
		keys = [norm_key(e['headword']) for e in out]
		same = [i for i, kk in enumerate(keys) if kk[:1] == k[:1]]
		at = next((i for i in same if keys[i] > k), (same[-1] + 1) if same else len(out))
		out.insert(at, donor)
		present.add(k)
		recovered += 1
	meta = {'primary_scan': primary, 'scan_scores': score, 'repaired_headwords': repaired, 'recovered_entries': recovered}
	return primary, out, meta


def slugify(h: str, seen: Counter) -> str:
	base = re.sub(r'[^a-z0-9]+', '-', h.lower()).strip('-') or 'entry'
	seen[base] += 1
	return base if seen[base] == 1 else f'{base}-{seen[base]}'


def see_also(body: str) -> list[str]:
	return sorted({m.group(1).strip() for m in SEE_RE.finditer(body)})


def letter_of(h: str) -> str:
	for c in h:
		if c.isalpha():
			return c.upper()
	return '#'


def write_outputs(entries: list[dict[str, Any]], out: Path, meta: dict[str, Any]) -> None:
	out.mkdir(parents=True, exist_ok=True)
	seen: Counter = Counter()
	for i, e in enumerate(entries):
		e['id'] = slugify(e['headword'], seen)
		e['order'] = i
		e['body'] = re.sub(r'\s+', ' ', e['body'].replace('\n\n', ' ¶ ')).strip()
		e['see_also'] = see_also(e['body'])
	doc = {**meta, 'entry_count': len(entries), 'entries': entries}
	(out / 'entries.json').write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
	md_dir = out / 'markdown'
	md_dir.mkdir(exist_ok=True)
	by_letter: dict[str, list[dict[str, Any]]] = defaultdict(list)
	for e in entries:
		by_letter[letter_of(e['headword'])].append(e)
	for letter, ents in sorted(by_letter.items()):
		lines = [f'# {letter}', '']
		for e in ents:
			lines.append(f"### {e['headword']}")
			lines.append('')
			lang = f"*{e['lang']}* " if e['lang'] else ''
			lines.append(f"{lang}{e['body']}")
			lines.append('')
		name = 'other' if letter == '#' else letter.lower()
		(md_dir / f'{name}.md').write_text('\n'.join(lines), encoding='utf-8')


def quality(entries: list[dict[str, Any]], scans_stats: dict[str, Any], meta: dict[str, Any]) -> dict[str, Any]:
	n = len(entries) or 1
	agreed = sum(1 for e in entries if e['scans_agreeing'] > 0)
	bad_chars = sum(1 for e in entries if re.search(r'[^A-Za-z0-9\'’\-,&()/ .]', e['headword']))
	empty = sum(1 for e in entries if len(e['body']) < 8)
	rng = random.Random(7)
	sample = rng.sample(entries, min(15, len(entries)))
	return {
		'entries': len(entries),
		'headword_confirmed_by_other_scan_pct': round(100 * agreed / n, 1),
		'headwords_repaired': meta['repaired_headwords'],
		'entries_recovered_from_other_scans': meta['recovered_entries'],
		'headwords_with_odd_chars': bad_chars,
		'entries_with_near_empty_body': empty,
		'scan_stats': scans_stats,
		'sample': [{'headword': e['headword'], 'agreeing': e['scans_agreeing'], 'body': e['body'][:140]} for e in sample],
	}


def main(argv: list[str]) -> int:
	ap = argparse.ArgumentParser(description=__doc__)
	ap.add_argument('--edition', help='folder such as 2nd-edition-1910 holding text/*.txt')
	ap.add_argument('--year', type=int)
	ap.add_argument('--input', action='append', default=[], help='an OCR text file; repeat for several scans')
	ap.add_argument('--out', required=True, type=Path)
	ap.add_argument('--root', type=Path, default=Path(__file__).resolve().parent.parent)
	a = ap.parse_args(argv)
	files = [Path(p) for p in a.input]
	if a.edition:
		files += sorted((a.root / a.edition / 'text').glob('*.txt'))
	if not files:
		ap.error('give --edition or at least one --input')
	assert all(f.exists() for f in files), 'missing input file'
	scans: dict[str, list[dict[str, Any]]] = {}
	scans_stats: dict[str, Any] = {}
	for f in files:
		ents, st = parse_scan(f.read_text(encoding='utf-8', errors='replace'))
		scans[f.stem] = ents
		scans_stats[f.stem] = st
		print(f'{f.name}: {st}', file=sys.stderr)
	primary, entries, rmeta = reconcile(scans) if len(scans) > 1 else (next(iter(scans)), [dict(e, headword_ocr=None, scans_agreeing=0) for e in next(iter(scans.values()))], {'primary_scan': next(iter(scans)), 'scan_scores': {}, 'repaired_headwords': 0, 'recovered_entries': 0})
	meta = {'edition': a.edition or 'custom', 'year': a.year, 'scans_used': sorted(scans), **rmeta}
	for e in entries:
		e['source_scan'] = primary
	write_outputs(entries, a.out, meta)
	q = quality(entries, scans_stats, rmeta)
	(a.out / 'quality.json').write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding='utf-8')
	print(json.dumps({k: v for k, v in q.items() if k not in ('sample', 'scan_stats')}, indent=1))
	assert len(entries) > 0, 'no entries parsed'
	return 0


if __name__ == '__main__':
	raise SystemExit(main(sys.argv[1:]))
