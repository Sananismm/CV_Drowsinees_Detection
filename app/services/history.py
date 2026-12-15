"""Bounded local transition history; camera images and landmarks are never stored."""
import csv
import json
import os
import sqlite3
import time
from pathlib import Path

DEFAULT_PATH = Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local' / 'share')) / 'driveguard' / 'history.sqlite3'


class History:
    def __init__(self, path=DEFAULT_PATH, max_sessions=100, max_events=10000):
        if max_sessions < 1 or max_events < 1:
            raise ValueError('retention limits must be positive')
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db = sqlite3.connect(self.path, timeout=3)
        os.chmod(self.path, 0o600)
        self.db.executescript('''
            PRAGMA journal_mode=DELETE;
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY, started REAL NOT NULL, ended REAL, source TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY, session_id TEXT NOT NULL, wall_time REAL NOT NULL,
                source_time REAL, state TEXT, status TEXT NOT NULL, score REAL, reason TEXT,
                FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
            );
            PRAGMA foreign_keys=ON;
        ''')
        self.max_sessions = max_sessions
        self.max_events = max_events

    def start(self, session_id, source):
        with self.db:
            self.db.execute('INSERT INTO sessions(id, started, source) VALUES (?, ?, ?)',
                            (session_id, time.time(), source))
            self.db.execute('DELETE FROM sessions WHERE id IN (SELECT id FROM sessions ORDER BY started DESC LIMIT -1 OFFSET ?)', (self.max_sessions,))

    def record(self, session_id, decision):
        with self.db:
            self.db.execute('INSERT INTO events(session_id, wall_time, source_time, state, status, score, reason) VALUES (?, ?, ?, ?, ?, ?, ?)',
                            (session_id, time.time(), decision.get('time_s'), decision.get('driver_state'),
                             decision['status'], decision.get('smoothed_score'), decision.get('reason')))
            self.db.execute('DELETE FROM events WHERE id IN (SELECT id FROM events ORDER BY id DESC LIMIT -1 OFFSET ?)', (self.max_events,))

    def finish(self, session_id):
        with self.db:
            self.db.execute('UPDATE sessions SET ended=? WHERE id=?', (time.time(), session_id))

    def events(self, limit=1000):
        if not 1 <= limit <= 10000:
            raise ValueError('limit must be between 1 and 10000')
        self.db.row_factory = sqlite3.Row
        return [dict(row) for row in self.db.execute('SELECT session_id, wall_time, source_time, state, status, score, reason FROM events ORDER BY id DESC LIMIT ?', (limit,))]

    def export(self, path, format):
        if format not in ('csv', 'json'):
            raise ValueError('unsupported export format')
        records = self.events(limit=10000)
        path = Path(path)
        with path.open('w', encoding='utf-8', newline='') as stream:
            if format == 'json':
                json.dump(records, stream, indent=2, allow_nan=False)
                stream.write('\n')
            elif format == 'csv':
                fields = ['session_id', 'wall_time', 'source_time', 'state', 'status', 'score', 'reason']
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader(); writer.writerows(records)
            else:
                raise ValueError('unsupported export format')

    def close(self):
        self.db.close()
