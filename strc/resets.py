"""Post-cutoff disclosures. The historical fit and its holdout stay frozen."""
from dataclasses import replace
from pathlib import Path
import json
import re
from .history import D, Announcement, load


def updated():
    vote, december, january = json.loads(
        (Path(__file__).resolve().parents[1]/'provenance/daily-notices.json').read_text())
    if 'November 1, 2026' not in vote['text']:
        raise ValueError('missing effective date')
    rows = load()
    rows[-2] = replace(rows[-2], end=D('2026-10-31'))
    rows[-1] = replace(rows[-1], regime='daily', note=vote['url'])
    for record, notice, start, end, month in [
        (december,'2026-11-15','2026-12-01','2026-12-31','December 1, 2026 through December 31, 2026'),
        (january,'2026-12-15','2027-01-01','2027-01-31','January 1, 2027 through January 31, 2027'),
    ]:
        match = re.search(re.escape(month) + r' at ([0-9]+\.[0-9]+)%', record['text'])
        if not match:
            raise ValueError(record['url'])
        rate = float(match[1])
        prior = rows[-1].rate
        rows.append(Announcement(D(notice), D(start), D(end), rate, prior,
                                'hold' if rate == prior else 'change', 'daily',
                                record['url'], match[0], 'Record dates, not payment dates'))
    return rows


def hold_errors(rows):
    """Retrospective signed error in bp vs the last October announcement."""
    return [round((rows[-3].rate - row.rate)*100, 6) for row in rows[-2:]]


if __name__ == '__main__':
    rows = updated()
    for row in rows[-3:]:
        print(row.start, row.end, row.rate, row.source_url, row.note)
    print('October hold baseline minus announced rate (bp), retrospective:', hold_errors(rows))
