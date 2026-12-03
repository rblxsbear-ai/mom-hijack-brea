from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import ctypes
import os
import threading
from urllib.error import URLError
from urllib.request import urlopen
import webbrowser
from urllib.parse import urlsplit


APP_DIRECTORY = Path(__file__).resolve().parent
APP_URL = "http://127.0.0.1:8768/"


class QuenchlyHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(APP_DIRECTORY), **kwargs)

    def do_GET(self):
        if urlsplit(self.path).path not in ("/", "/index.html"):
            self.send_error(404)
            return
        self.path = "/index.html"
        super().do_GET()

    def log_message(self, _format, *_args):
        return


def show_error(message):
    if os.name == "nt":
        ctypes.windll.user32.MessageBoxW(None, message, "Quenchly", 0x10)


def open_existing_instance():
    try:
        with urlopen(APP_URL, timeout=2) as response:
            page = response.read(4096).decode("utf-8", errors="replace")
            return response.status == 200 and "<title>Quenchly</title>" in page
    except (OSError, URLError, TimeoutError):
        return False


def main():
    try:
        server = ThreadingHTTPServer(("127.0.0.1", 8768), QuenchlyHandler)
    except OSError as error:
        if open_existing_instance():
            webbrowser.open(APP_URL, new=2)
            return
        show_error(
            "Quenchly could not start its local web server. "
            "Another app may already be using port 8768.\n\n"
            f"Details: {error}"
        )
        return

    server.daemon_threads = True
    with server:
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        if not webbrowser.open(APP_URL, new=2):
            show_error("Quenchly is running, but Windows could not open your browser.")
        server_thread.join()


if __name__ == "__main__":
    main()
