"""Authoritative race rankings. Exact competitive ties share a position."""
from datetime import datetime, timezone

ELIGIBLE = {'ready', 'sailing', 'expired', 'finished'}
LAST = datetime.max.replace(tzinfo=timezone.utc)


def ranking_key(row):
    finished = row['status'] == 'finished'
    return (0 if finished else 1,
            (row['finished_at'] or LAST) if finished else LAST,
            -row['progress'], row['incorrect_attempts'],
            row['advanced_at'] or LAST,
            -row['health'], -row['fuel'], -row['gold'])


def rank_rows(rows, started=True):
    eligible = sorted((r for r in rows if r['status'] in ELIGIBLE),
                      key=lambda r: (ranking_key(r), str(r['id'])))
    excluded = sorted((r for r in rows if r['status'] not in ELIGIBLE),
                      key=lambda r: (r['captain'].casefold(), str(r['id'])))
    result = []
    previous = None
    position = None
    for i, row in enumerate(eligible, 1):
        key = ranking_key(row)
        if key != previous:
            position = i
        result.append(dict(row, rank=position if started else None))
        previous = key
    return result + [dict(r, rank=None) for r in excluded]
