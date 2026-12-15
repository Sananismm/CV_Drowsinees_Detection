import csv
import json
import os
import pytest
from app.services.history import History


def decision(state='NORMAL', status='OK'):
    return {'driver_state': state, 'status': status, 'time_s': 1.0, 'smoothed_score': 0.2, 'reason': 'test'}


def test_history_retention_and_exports(tmp_path):
    store = History(tmp_path / 'history.db', max_sessions=2)
    for session in ('one', 'two', 'three'):
        store.start(session, 'camera')
        store.record(session, decision())
        store.finish(session)
    assert {event['session_id'] for event in store.events()} == {'two', 'three'}
    assert os.stat(store.path).st_mode & 0o077 == 0
    store.export(tmp_path / 'events.json', 'json')
    store.export(tmp_path / 'events.csv', 'csv')
    assert len(json.loads((tmp_path / 'events.json').read_text())) == 2
    with (tmp_path / 'events.csv').open() as stream:
        assert len(list(csv.DictReader(stream))) == 2
    store.close()


def test_invalid_export_does_not_truncate_file(tmp_path):
    store = History(tmp_path / 'history.db')
    target = tmp_path / 'existing'; target.write_text('keep')
    with pytest.raises(ValueError): store.export(target, 'invalid')
    assert target.read_text() == 'keep'
    store.close()


def test_event_count_is_bounded_within_long_session(tmp_path):
    store = History(tmp_path / 'history.db', max_events=2)
    store.start('long', 'camera')
    for state in ('NORMAL', 'WARNING', 'DROWSY'):
        store.record('long', decision(state))
    assert [event['state'] for event in store.events()] == ['DROWSY', 'WARNING']
    store.close()
