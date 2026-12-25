import csv
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

import pytest


with (Path(__file__).resolve().parents[1] / 'docs/events.csv').open(
    encoding='utf-8-sig', newline=''
) as source:
    events = list(csv.DictReader(source))


def test_catalog_coverage():
    ids = [row['event_id'] for row in events]
    assert len(ids) == len(set(ids))
    assert {'2015-dec', '2021-nov', '2023-dec'} <= set(ids)


@pytest.mark.parametrize('row', events, ids=[r['event_id'] for r in events])
def test_event(row):
    assert row['event_id'].strip() and row['verified'] == 'yes'
    assert date.fromisoformat(row['start_date']) <= date.fromisoformat(row['end_date'])
    assert row['areas_affected'].strip() and row['description'].strip()
    links = [urlsplit(row[key]) for key in ('source_1', 'source_2')]
    assert all(link.scheme == 'https' and link.hostname for link in links)
    assert links[0].hostname != links[1].hostname
