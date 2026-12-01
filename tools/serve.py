"""Local preview of the site, as GitHub Pages serves it.

    py -3 tools/serve.py [port] [folder]      # http://127.0.0.1:4173/ by default, this computer only
    py -3 tools/serve.py 4174 _site           # exactly what is published, once tools/publish.py has gathered it

Without a folder, the root of the repository : the pages build.py writes show at once, with the files publish.py leaves
out. Every answer asks the browser to check the file again (Cache-Control: no-cache) : a page written again by build.py
shows at the next reload. A missing address answers 404.html with the status 404, as GitHub Pages does.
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
        path_404 = os.path.join(self.directory, "404.html")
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
    folder = os.path.abspath(os.path.join(ROOT, sys.argv[2])) if len(sys.argv) > 2 else ROOT
    if not os.path.isfile(os.path.join(folder, "index.html")):
        sys.exit("No site in %s : run py -3 tools/publish.py first" % folder)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=folder))
    print("Preview of %s : http://127.0.0.1:%d/  (Ctrl+C to stop)" % (os.path.relpath(folder, ROOT), port), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
