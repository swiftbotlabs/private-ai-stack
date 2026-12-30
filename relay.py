# Tiny same-origin server: serves the chat page and proxies to the LiteLLM gateway (no CORS).
import json, urllib.request, http.server, socketserver, pathlib
GW="http://127.0.0.1:8082"; KEY="sk-demo-local"
PAGE=(pathlib.Path(__file__).parent/"repo/chat/index.html").read_text()
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _send(self,code,body,ct="application/json"):
        self.send_response(code); self.send_header("Content-Type",ct); self.end_headers()
        self.wfile.write(body if isinstance(body,bytes) else body.encode())
    def do_GET(self):
        if self.path=="/" : return self._send(200,PAGE,"text/html")
        if self.path=="/api/models":
            r=urllib.request.urlopen(urllib.request.Request(GW+"/v1/models",headers={"Authorization":"Bearer "+KEY}))
            return self._send(200,r.read())
        self._send(404,b"{}")
    def do_POST(self):
        n=int(self.headers.get("Content-Length",0)); body=self.rfile.read(n)
        req=urllib.request.Request(GW+"/v1/chat/completions",body,{"Content-Type":"application/json","Authorization":"Bearer "+KEY})
        try: self._send(200,urllib.request.urlopen(req,timeout=120).read())
        except Exception as e: self._send(500,json.dumps({"error":str(e)}))
socketserver.TCPServer(("127.0.0.1",8090),H).serve_forever()
