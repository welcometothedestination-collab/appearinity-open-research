"""Serve the static journal on loopback with extensionless article paths."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit
import os

class Journal(SimpleHTTPRequestHandler):
    def send_head(self):
        path=urlsplit(self.path).path
        if Path(self.translate_path(path+'.html')).is_file():
            self.path=path+'.html'
        return super().send_head()

if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent/'public')
    print('Preview at http://127.0.0.1:8000/')
    ThreadingHTTPServer(('127.0.0.1',8000),Journal).serve_forever()
