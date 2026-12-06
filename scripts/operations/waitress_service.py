"""Drain admitted WSGI work when the operator closes the API."""

import socket
from threading import Lock


class Admission:
    def __init__(self, application):
        self.application = application
        self.lock = Lock()
        self.accepting = True
        self.active = 0

    def __call__(self, environ, start_response):
        with self.lock:
            accepted = self.accepting
            if accepted:
                self.active += 1
        if not accepted:
            start_response("503 Service Unavailable", [("Content-Length", "0")])
            return
        try:
            response = self.application(environ, start_response)
            try:
                yield from response
            finally:
                if hasattr(response, "close"):
                    response.close()
        finally:
            with self.lock:
                self.active -= 1

    def drained(self):
        with self.lock:
            self.accepting = False
            return not self.active


def serve_wsgi(application, host, port, stop):
    from waitress import create_server, wasyncore

    if stop.exists():
        return
    admission = Admission(application)
    channels = {}
    with socket.socket() as listener:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        listener.bind((host, port))
        listener.listen()
        server = create_server(
            admission,
            map=channels,
            sockets=[listener],
            clear_untrusted_proxy_headers=False,
        )
        try:
            while channels:
                if stop.exists() and admission.drained():
                    return
                wasyncore.loop(timeout=0.25, count=1, map=channels)
            raise RuntimeError("waitress stopped unexpectedly")
        finally:
            server.task_dispatcher.shutdown()
            wasyncore.close_all(channels)


def serve(stop):
    from config.wsgi import application
    from django.conf import settings

    services = settings.INSTALLATION["services"]
    serve_wsgi(application, services["api_host"], services["api_port"], stop)
