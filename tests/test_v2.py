import json
import io
import tempfile
import threading
import unittest
from pathlib import Path
from http.client import HTTPConnection
from aegis.server import Server, Handler
from aegis.studio import run
from aegis.storage import Store

class FakeClient:
    def models(self): return ["mock:local"]
    def stream(self,model,mode,history,cancel):
        yield "Synthetic "
        yield "test reply."

class ConsoleTests(unittest.TestCase):
    def test_basic(self):
        for code,expected in [
            ('print("Hello AEGIS!")','Hello AEGIS!\n'),
            ('x=7\nx+=3\nprint(x)','10\n'),
            ('score=12\nif score>=10:\n    print("Pass")','Pass\n'),
            ('colors=["mint","blue","gold"]\nprint(colors[1])','blue\n'),
            ('total=0\nfor n in range(5):\n    total+=n\nprint(total)','10\n'),
            ('event={"status":"review"}\nprint(event["status"])','review\n'),
            ('count=0\nfor x in ["review","ok","review"]:\n    if x=="review":\n        count+=1\nprint(count)','2\n')
        ]:
            with self.subTest(code=code):
                self.assertEqual(run(code),{"ok":True,"output":expected,"error":""})

    def test_rejects_unimplemented_or_dangerous_syntax(self):
        for code in ['import os','open("test.txt")','print((1).__class__)','eval("1+1")','while True:\n pass',
                     'print(3**1000)','print("x"*100000000)','for x in range(999999999):\n print(x)',
                     'print([[[["a"]*200]*200]*200]*200)','round(1,-999999999)']:
            with self.subTest(code=code):
                self.assertFalse(run(code)["ok"])
    def test_limits_and_errors(self):
        self.assertFalse(run("print(foo)")["ok"])
        self.assertFalse(run("print(1/0)")["ok"])
        self.assertFalse(run("print(")["ok"])
        self.assertFalse(run("x=1\n"*3500)["ok"])
        self.assertFalse(run("for x in range(200):\n for y in range(200):\n  print(y)")["ok"])

class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(dir=Path.cwd())
        self.path=Path(self.tmp.name)/"test.sqlite3"
        old=Store(self.path);old.record("academy:cy-start",True);old.put("note:academy:cy-start","My earlier note");old.close()
        self.server=Server(("127.0.0.1",0),self.path,FakeClient())
        
    def tearDown(self):
        self.server.server_close();self.tmp.cleanup()
    def req(self,path,data=None,auth=True,headers=None):
        # Drive the real BaseHTTPRequestHandler parser with an in-memory
        # socket. This checks paths, HTTP headers, auth, response framing,
        # payloads and persistence without needing sandbox network access.
        h={"Host":f"127.0.0.1:{self.server.server_port}"}
        if auth: h["X-Aegis-Token"]=self.server.token
        if headers: h.update(headers)
        body=b""
        if data is not None:
            h["Content-Type"]="application/json"
            body=json.dumps(data).encode()
            h["Content-Length"]=str(len(body))
        head=("POST" if data is not None else "GET")+" "+path+" HTTP/1.0\r\n"
        raw=head.encode()+b"".join(f"{k}: {v}\r\n".encode() for k,v in h.items())+b"\r\n"+body
        class MemorySocket:
            def __init__(self):
                self.read=io.BytesIO(raw)
                self.write=bytearray()
            def makefile(self,*args,**kwargs):
                return self.read
            def sendall(self,blob):
                self.write.extend(blob)
        sock=MemorySocket()
        Handler(sock,("127.0.0.1",12345),self.server)
        response=bytes(sock.write)
        header,body=response.split(b"\r\n\r\n",1)
        lines=header.decode("latin1").split("\r\n")
        status=int(lines[0].split()[1])
        ctype=next((x.split(": ",1)[1] for x in lines if x.lower().startswith("content-type:")),"")
        return status,ctype,body.decode("utf-8")
    def obj(self,path,data=None):
        status,_,body=self.req(path,data);self.assertEqual(status,200,body);return json.loads(body)

    def test_catalog_and_assets(self):
        status,ctype,html=self.req("/",auth=False)
        self.assertEqual(status,200);self.assertNotIn(self.server.token,html);self.assertNotIn(self.server.access.grant,html);self.assertIn("Learning Studio",html)
        self.assertEqual(self.req("/app.js",auth=False)[0],200)
        self.assertEqual(self.req("/styles.css",auth=False)[0],200)
        cat=self.obj("/api/catalog")
        self.assertEqual(len(cat["lessons"]),24)
        self.assertEqual(len(cat["cases"]),14)
        self.assertEqual(len(cat["studio"]),7)
        self.assertTrue(all("guide" in l and "correct" not in l for l in cat["lessons"]))

    def test_local_access(self):
        self.assertEqual(self.req("/api/state",auth=False)[0],403)
        self.assertEqual(self.req("/api/state",headers={"Origin":"https://example.invalid"})[0],403)
        self.assertEqual(self.req("/api/state",headers={"Host":"example.invalid"})[0],403)
        self.assertEqual(self.req("/../aegis/storage.py",auth=False)[0],404)

    def test_legacy_progress_and_notes(self):
        s=self.obj("/api/state")
        self.assertTrue(s["progress"]["academy:cy-start"]["passed"])
        self.assertEqual(s["resume"]["Cybersecurity"],"cy-cia")
        self.assertEqual(s["notes"][0]["text"],"My earlier note")
        s=self.obj("/api/preferences",{"path":"Python"})
        self.assertTrue(s["onboarded"])
        self.assertEqual(s["path"],"Python")
        s=self.obj("/api/resume",{"id":"py-loops"});self.assertEqual(s["resume"]["Python"],"py-loops")
        wrong=self.obj("/api/answer",{"kind":"lesson","id":"py-start","choice":1});self.assertFalse(wrong["correct"])
        good=self.obj("/api/answer",{"kind":"lesson","id":"py-start","choice":0});self.assertTrue(good["correct"])
        self.assertTrue(good["state"]["progress"]["academy:py-start"]["passed"])
        s=self.obj("/api/note",{"id":"personal","text":"kept"});self.assertIn({"id":"personal","text":"kept"},s["notes"])
        self.assertEqual(self.obj("/api/state")["notes"],s["notes"])

    def test_studio_and_lab(self):
        r=self.obj("/api/studio",{"id":"hello","code":'print("Hello AEGIS!")',"check":True})
        self.assertTrue(r["passed"]);self.assertTrue(r["state"]["progress"]["studio:hello"]["passed"])
        self.assertEqual(self.obj("/api/draft?id=hello")["code"],'print("Hello AEGIS!")')
        r=self.obj("/api/studio",{"id":"hello","code":"import os","check":True});self.assertFalse(r["ok"]);self.assertFalse(r["passed"])
        self.assertTrue(self.obj("/api/lab",{"id":"network-journey","completed":True})["progress"]["lab:network-journey"]["passed"])
        self.assertEqual(self.req("/api/studio",{"id":"bad","code":"print(1)","check":True})[0],400)

    def test_curated_chat_and_mock_stream(self):
        status,ctype,text=self.req("/api/chat",{"id":None,"text":"Phishing vs clickjacking","model":"","mode":"Security coach"})
        self.assertEqual(status,200);self.assertIn("ndjson",ctype)
        events=[json.loads(l) for l in text.splitlines()];cid=events[0]["id"]
        self.assertTrue(events[0]["curated"]);self.assertIn("deceptive communication versus deceptive interaction",events[1]["text"])
        self.assertEqual(events[-1]["type"],"done")
        rows=self.obj("/api/messages?id="+str(cid))["messages"];self.assertEqual(len(rows),2)
        status,_,text=self.req("/api/chat",{"id":cid,"text":"Explain variables in simple terms","model":"mock:local","mode":"Python tutor"})
        self.assertEqual(status,200)
        events=[json.loads(l) for l in text.splitlines()];self.assertFalse(events[0]["curated"]);self.assertEqual(events[-1]["type"],"done")
        self.assertEqual(len(self.obj("/api/messages?id="+str(cid))["messages"]),4)
        self.assertEqual(self.req("/api/chat",{"id":None,"text":"Explain variables","model":"not-installed","mode":"Python tutor"})[0],400)


    def test_setup_feedback_and_backup(self):
        self.assertEqual(self.obj("/api/models")["models"],["mock:local"])
        self.assertTrue(self.obj("/api/model",{"model":"mock:local"})["ok"])
        self.assertEqual(self.obj("/api/state")["model"],"mock:local")
        self.assertEqual(self.req("/api/model",{"model":"missing"})[0],400)
        _,_,body=self.req("/api/chat",{"id":None,"text":"Phishing vs clickjacking","model":"","mode":"Security coach"})
        events=[json.loads(x) for x in body.splitlines()]
        cid=events[0]["id"];mid=events[-1]["message_id"]
        self.assertEqual(self.req("/api/feedback",{"id":cid,"message_id":mid+1000,"category":"Other","comment":"bad"})[0],400)
        report={"id":cid,"message_id":mid,"category":"Unclear explanation","comment":"Need a simpler example."}
        self.assertEqual(self.req("/api/feedback",report,auth=False)[0],403)
        r=self.obj("/api/feedback",report);self.assertEqual(len(r["reports"]),1)
        report["comment"]="Updated feedback"
        self.assertEqual(self.obj("/api/feedback",report)["reports"][0]["comment"],"Updated feedback")
        snap=Path(self.obj("/api/backup",{})["path"])
        self.assertTrue(snap.is_file())
        self.assertNotEqual(snap,Path(self.obj("/api/backup",{})["path"]))
        old=Store(snap)
        try:
            self.assertEqual(old.reports()[0]["comment"],"Updated feedback")
            self.assertEqual(old.get("v2:model"),"mock:local")
        finally:old.close()
        self.obj("/api/chat/delete",{"id":cid})
        self.assertEqual(self.obj("/api/state")["reports"],[])

if __name__=="__main__":unittest.main()
