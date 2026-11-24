"""Local preview of the site, as GitHub Pages serves it.

    py -3 tools/serve.py [port]      # http://127.0.0.1:4173/ by default, this computer only

Every answer asks the browser to check the file again (Cache-Control: no-cache) : a page written again by build.py shows
at the next reload. A missing address answers 404.html with the status 404, as GitHub Pages does.
"""
import functools
import http.server
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def send_error(self, code, message=None, explain=None):
        path_404 = os.path.join(ROOT, "404.html")
        if code != 404 or not os.path.isfile(path_404):
            super().send_error(code, message, explain)
            return
        with open(path_404, "rb") as file:
            body = file.read()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)


def main():
    port   = int(sys.argv[1]) if len(sys.argv) > 1 else 4173
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=ROOT))
    print("Preview of the site : http://127.0.0.1:%d/  (Ctrl+C to stop)" % port, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
