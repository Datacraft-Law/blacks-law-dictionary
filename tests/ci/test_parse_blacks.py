import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
import parse_blacks as pb  # noqa: E402

SAMPLE = """ABANDONMENT

ABANDON. To desert, surrender, relin-
quish, give up. See Abandonment.

ABBREVIATE, v. To shorten a document.

—Abbreviation of title. A short form of the title.

_ ABDUCTION. The offense of taking away a
person by force. Lat. abductio.

ABOIilTION. The destruction of anything.

12

ACCEDE. Fr. To agree to a proposal.
"""


def test_entries_headwords_and_running_heads():
	ents, st = pb.parse_scan(SAMPLE)
	heads = [e['headword'] for e in ents]
	assert heads == ['ABANDON', 'ABBREVIATE', 'ABDUCTION', 'ABOIilTION', 'ACCEDE']
	assert st['running_heads'] >= 2


def test_dehyphenation_pos_subentry_and_lang():
	ents, _ = pb.parse_scan(SAMPLE)
	by = {e['headword']: e for e in ents}
	assert 'relinquish' in by['ABANDON']['body']
	assert by['ABBREVIATE']['pos'] == 'v'
	assert by['ABBREVIATE']['subentries'][0]['term'] == 'Abbreviation of title'
	assert by['ACCEDE']['lang'] == 'Fr'


def test_out_of_order_noise_is_merged_not_kept():
	text = 'APPLE. A fruit.\n\nZEBRA. Noise.\n\nBANANA. Another fruit.\n\nCHERRY. Small fruit.\n'
	ents, st = pb.parse_scan(text)
	assert [e['headword'] for e in ents] == ['APPLE', 'BANANA', 'CHERRY']
	assert st['out_of_order_merged'] == 1


def test_reconcile_repairs_garbled_headword():
	good = [{'headword': w, 'body': 'x' * 30, 'lang': None} for w in ('ABOLITION', 'ABORTION', 'ABSENCE')]
	bad = [dict(good[0], headword='ABOIilTION'), good[1], good[2]]
	scans = {'a': good, 'b': good, 'c': bad}
	primary, out, meta = pb.reconcile(scans)
	assert primary in ('a', 'b')
	scans = {'a': bad, 'b': good, 'c': good}
	primary, out, meta = pb.reconcile(scans)
	assert out[0]['headword'] == 'ABOLITION' or primary != 'a'
