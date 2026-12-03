import sqlite3
import time

from django.db.backends.sqlite3.base import DatabaseWrapper as DjangoSQLite

OPEN_RETRY_DELAYS = (0.05, 0.1)
OPEN_RETRY_WINDOW_SECONDS = 1.0


class DatabaseWrapper(DjangoSQLite):
    def get_new_connection(self, conn_params):
        deadline = time.monotonic() + OPEN_RETRY_WINDOW_SECONDS
        for delay in OPEN_RETRY_DELAYS:
            try:
                return super().get_new_connection(conn_params)
            except sqlite3.OperationalError as error:
                # Retry an early BUSY before the connection reaches any caller.
                if (
                    getattr(error, "sqlite_errorcode", None) != sqlite3.SQLITE_BUSY
                    or time.monotonic() + delay >= deadline
                ):
                    raise
            time.sleep(delay)
        return super().get_new_connection(conn_params)
