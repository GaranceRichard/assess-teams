import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
from threading import Event

import pytest


@pytest.mark.integration
def test_waitress_stop_allows_active_sqlite_transaction_to_commit(tmp_path, monkeypatch):
    operations = Path(__file__).resolve().parents[2] / "scripts/operations"
    wheel = next(operations.parents[1].glob("distribution/python/*/wheels/waitress-*.whl"))
    monkeypatch.syspath_prepend(str(wheel))
    monkeypatch.syspath_prepend(str(operations))
    from waitress_service import serve_wsgi

    database = tmp_path / "persistent.sqlite3"
    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute("CREATE TABLE receipt (id INTEGER PRIMARY KEY)")
    committing = Event()
    release = Event()
    stop = tmp_path / "stop"

    def application(environ, start_response):
        with closing(sqlite3.connect(database)) as connection, connection:
            connection.execute("INSERT INTO receipt VALUES (1)")
            committing.set()
            assert release.wait(8)
        start_response("200 OK", [("Content-Length", "2")])
        return [b"OK"]

    import socket
    import time

    with socket.socket() as available:
        available.bind(("127.0.0.1", 0))
        port = available.getsockname()[1]

    def request():
        connection = HTTPConnection("127.0.0.1", port, timeout=8)
        try:
            for _ in range(30):
                try:
                    connection.connect()
                    break
                except ConnectionRefusedError:
                    time.sleep(0.05)
            connection.request("POST", "/commit")
            return connection.getresponse().read()
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        serving = pool.submit(serve_wsgi, application, "127.0.0.1", port, stop)
        response = pool.submit(request)
        try:
            assert committing.wait(5)
            stop.touch()
            with closing(sqlite3.connect(database)) as connection:
                assert connection.execute("SELECT COUNT(*) FROM receipt").fetchone() == (0,)
            assert not serving.done()
        finally:
            stop.touch()
            release.set()
        # Normally Caddy has already drained its requests before the API stop signal.
        # This direct API request checks the commit even if its client is disconnected.
        serving.result(timeout=8)
        if response.exception() is None:
            assert response.result() == b"OK"
    with closing(sqlite3.connect(database)) as connection:
        assert connection.execute("SELECT id FROM receipt").fetchall() == [(1,)]
    with pytest.raises(ConnectionRefusedError), socket.create_connection(("127.0.0.1", port)):
        pass
