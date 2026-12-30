"""AEGIS Learning Studio — local-only HTTP service and desktop-browser launcher."""
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import argparse
import json
import os
import secrets
import shutil
import subprocess
import threading
import webbrowser

from .access import Access, matches
from . import academy, journey
from .curriculum import GUIDES
from .knowledge import REFERENCES, reference_answer, normalize
from .practice import ITEMS, TICKET, ticket_feedback
from .storage import Store, backup_workspace
from .studio import CHALLENGES, CHALLENGE_MAP, run
from .ollama import OllamaClient, OllamaError, MODES, local_name
from . import __version__

WEB = Path(__file__).resolve().parent.parent / "web"
MAX_REQUEST = 64 * 1024
NOTE_KEYS = {academy.key(x) for x in academy.LESSONS} | set(ITEMS) | {"personal"}
MODES_ALLOWED = set(MODES)
PATHS = set(academy.PATHS)

def cleaned(s):
    return s.replace("\x07"," → ")

def catalog():
    lessons=[]
    for item in academy.LESSONS:
        record=asdict(item)
        record.pop("correct")
        record.pop("why")
        record["guide"]=asdict(GUIDES[item.id])
        lessons.append(record)
    cases=[]
    for title,(area,body,evidence,question,choices,_,__,hint) in ITEMS.items():
        cases.append({"id":title,"title":title,"area":area,"body":cleaned(body),
                      "evidence":cleaned(evidence),"question":question,"options":choices,"hint":hint})
    tasks=[{k:v for k,v in c.items() if k!="expected"} for c in CHALLENGES]
    return {"version":__version__,"journey":journey.catalog(),"lessons":lessons,"cases":cases,"studio":tasks,
            "references":[{"title":t,"body":b,"sources":s.splitlines()} for t,b,s in REFERENCES]}

def state(db):
    raw=db.progress()
    progress={key:{"passed":bool(val["passed"]),"attempts":val["attempts"]} for key,val in raw.items()}
    path=db.get("academy:path","Cybersecurity")
    if path not in PATHS:
        path="Cybersecurity"
    resume={}
    for p in academy.PATHS:
        item=academy.BY_ID.get(db.get("academy:resume:"+p))
        if item is None or item.path!=p or progress.get(academy.key(item),{}).get("passed"):
            item=academy.next_lesson(progress,p)
        resume[p]=item.id if item else None
    return {"progress":progress,"journey":journey.snapshot(db, progress),"path":path,"resume":resume,
            "onboarded":db.get("v2:onboarded","")=="1",
            "notes":[{"id":key,"text":db.get("note:"+key)} for key in sorted(NOTE_KEYS) if db.get("note:"+key).strip()],
            "conversations":db.list(),"model":db.get("v2:model",""),"reports":db.reports()}

def valid_text(value,n=12000,empty=False):
    if not isinstance(value,str) or len(value)>n or (not empty and not value.strip()):
        raise ValueError("Invalid or empty text.")
    return value

def curated(text):
    result=reference_answer(text)
    if result:
        return result
    # Narrow additional definition intents; no generated facts or guessed URL.
    q=normalize(text)
    for lesson in academy.LESSONS:
        if q in {normalize(lesson.title),"explain "+normalize(lesson.title),"teach me "+normalize(lesson.title)}:
            return "AEGIS curriculum reference (not generated)\n\n"+lesson.body+"\n\nSource: "+lesson.source
    return None

class Server(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self, address, db_path=None, client=None):
        if address[0] != "127.0.0.1":
            raise ValueError("AEGIS requires IPv4 loopback.")
        self.access = Access()
        self.slots = threading.BoundedSemaphore(16)
        self.db_path=db_path
        self.client=client or OllamaClient()
        self.token=secrets.token_urlsafe(32)
        self.chat_lock=threading.Lock()
        # Initialize the schema once, before concurrent requests.
        with_store=Store(db_path)
        with_store.close()
        super().__init__(address,Handler)
    def get_request(self):
        conn, addr = super().get_request()
        conn.settimeout(15)
        return conn, addr

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()

    def handle_error(self, request, client_address):
        # No request, address or exception details in terminal output.
        print("A local request could not be completed.", flush=True)

    def store(self):
        return Store(self.db_path)

class Handler(BaseHTTPRequestHandler):
    server_version="AEGIS/2"
    def log_message(self,*args):
        # Do not log chat prompts, private notes, or tokens.
        pass

    def permitted(self):
        if any(len(self.headers.get_all(key, [])) > 1 for key in
               ("Host", "Origin", "X-Aegis-Token", "Content-Type", "Content-Length")):
            return False
        host=self.headers.get("Host","")
        expected=f"127.0.0.1:{self.server.server_port}"
        if host!=expected:
            return False
        origin=self.headers.get("Origin")
        return origin is None or origin=="http://"+expected

    def auth(self):
        return self.permitted() and matches(self.headers.get("X-Aegis-Token",""),self.server.token)

    def headers_base(self, content_type, length=None, status=200):
        self.send_response(status)
        self.send_header("Content-Type",content_type)
        if length is not None:
            self.send_header("Content-Length",str(length))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy","default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
        self.end_headers()

    def reply(self,obj,status=200):
        raw=json.dumps(obj,ensure_ascii=False).encode("utf-8")
        self.headers_base("application/json; charset=utf-8",len(raw),status)
        self.wfile.write(raw)

    def json_body(self):
        try:
            n=int(self.headers.get("Content-Length","0"))
        except ValueError:
            raise ValueError("Invalid content length.")
        if n<1 or n>MAX_REQUEST:
            raise ValueError("Request is too large or empty.")
        if self.headers.get("Content-Type","").split(";")[0].strip()!="application/json":
            raise ValueError("JSON required.")
        if "Transfer-Encoding" in self.headers:
            raise ValueError("Fixed-length JSON required.")
        try:
            result=json.loads(self.rfile.read(n))
            json.dumps(result, ensure_ascii=False, allow_nan=False).encode("utf-8")
        except (ValueError, RecursionError):
            raise ValueError("Invalid JSON.") from None
        if not isinstance(result,dict):
            raise ValueError("Expected a JSON object.")
        return result

    def do_GET(self):
        if not self.permitted():
            return self.reply({"error":"Local access only."},403)
        url=urlsplit(self.path)
        path=url.path
        assets={"/journey.js":"journey.js","/journey.css":"journey.css","/":"index.html","/app.js":"app.js","/styles.css":"styles.css","/favicon.svg":"favicon.svg"}
        if path in assets:
            raw=(WEB/assets[path]).read_bytes()
            mime={"/journey.js":"text/javascript; charset=utf-8","/journey.css":"text/css; charset=utf-8",
                  "/":"text/html; charset=utf-8","/app.js":"text/javascript; charset=utf-8",
                  "/styles.css":"text/css; charset=utf-8","/favicon.svg":"image/svg+xml"}[path]
            self.headers_base(mime,len(raw))
            return self.wfile.write(raw)
        if not path.startswith("/api/"):
            return self.reply({"error":"Not found."},404)
        if not self.auth():
            return self.reply({"error":"Invalid session. Reopen AEGIS."},403)
        try:
            if not self.server.access.allow(path):
                return self.reply({"error":"Please wait a minute and retry."},429)
            if path=="/api/catalog":
                return self.reply(catalog())
            if path=="/api/models":
                try:
                    return self.reply({"models":self.server.client.models(),"online":True})
                except OllamaError as e:
                    return self.reply({"models":[],"online":False,"message":str(e)})
            db=self.server.store()
            try:
                if path=="/api/state":
                    return self.reply(state(db))
                if path=="/api/messages":
                    cid=int(parse_qs(url.query).get("id",["0"])[0])
                    if not db.has_chat(cid):
                        return self.reply({"error":"Conversation not found."},404)
                    return self.reply({"messages":db.messages(cid)})
                if path=="/api/draft":
                    task=parse_qs(url.query).get("id",[""])[0]
                    if task not in CHALLENGE_MAP:
                        raise ValueError("Unknown challenge.")
                    return self.reply({"code":db.get("v2:studio:"+task,CHALLENGE_MAP[task]["starter"])})
            finally:
                db.close()
            return self.reply({"error":"Not found."},404)
        except (ValueError,TypeError,KeyError,OverflowError):
            return self.reply({"error":"Invalid request."},400)
        except Exception:
            return self.reply({"error":"Could not read local workspace."},500)

    def do_POST(self):
        if self.path == "/api/session":
            if not self.permitted():
                return self.reply({"error":"Local session required."},403)
            if not self.server.access.allow(self.path):
                return self.reply({"error":"Please wait a minute and retry."},429)
            try:
                code = self.json_body().get("code")
            except ValueError:
                return self.reply({"error":"Invalid request."},400)
            if not self.server.access.redeem(code):
                return self.reply({"error":"Restart AEGIS for a fresh launch."},403)
            return self.reply({"token":self.server.token})
        if not self.auth():
            return self.reply({"error":"Invalid local session. Reopen AEGIS."},403)
        path=urlsplit(self.path).path
        try:
            if not self.server.access.allow(path):
                return self.reply({"error":"Please wait a minute and retry."},429)
            data=self.json_body()
            if path=="/api/chat":
                return self.stream_chat(data)
            if path=="/api/warm":
                model=valid_text(data.get("model"),128)
                if not self.server.chat_lock.acquire(blocking=False):
                    return self.reply({"error":"Mentor is busy."},409)
                try:
                    self.server.client.warm(model)
                    return self.reply({"ok":True})
                except OllamaError as e:
                    return self.reply({"error":str(e)},400)
                finally:
                    self.server.chat_lock.release()
            if path=="/api/quit":
                self.reply({"ok":True})
                threading.Thread(target=self.server.shutdown,daemon=True).start()
                return
            db=self.server.store()
            try:
                if path=="/api/journey":
                    result = journey.update(db, data)
                    return self.reply({**result, "state": state(db)})
                if path=="/api/model":
                    model=valid_text(data.get("model"),128,True)
                    if model and (not local_name(model) or model not in self.server.client.models()):
                        raise ValueError("Select an installed local model.")
                    db.put("v2:model",model)
                    return self.reply({"ok":True})
                if path=="/api/feedback":
                    cid=data.get("id"); mid=data.get("message_id")
                    if not db.has_chat(cid) or type(mid) is not int or mid<1:
                        raise ValueError("Unknown answer.")
                    row=db.messages(cid)
                    if not any(m["message_id"]==mid and m["role"]=="assistant" for m in row):
                        raise ValueError("Choose a saved mentor answer.")
                    category=data.get("category")
                    if category not in ("Inaccurate definition","Unclear explanation","Wrong example","Other"):
                        raise ValueError("Choose a feedback category.")
                    db.report(mid,category,valid_text(data.get("comment",""),1000,True))
                    return self.reply({"reports":db.reports()})
                if path=="/api/backup":
                    saved=backup_workspace(db)
                    return self.reply({"path":str(saved)})
                if path=="/api/preferences":
                    if data.get("path") not in PATHS:
                        raise ValueError("Choose a learning path.")
                    db.put("academy:path",data["path"]); db.put("v2:onboarded","1")
                    return self.reply(state(db))
                if path=="/api/resume":
                    item=academy.BY_ID.get(data.get("id"))
                    if not item:
                        raise ValueError("Unknown lesson.")
                    db.put("academy:path",item.path)
                    if not db.progress().get(academy.key(item),{}).get("passed"):
                        db.put("academy:resume:"+item.path,item.id)
                    return self.reply(state(db))
                if path=="/api/answer":
                    key=data.get("id"); choice=data.get("choice")
                    if type(choice) is not int:
                        raise ValueError("Choose an answer.")
                    if data.get("kind")=="lesson" and key in academy.BY_ID:
                        lesson=academy.BY_ID[key]
                        correct,why,opts=lesson.correct,lesson.why,lesson.options
                        key=academy.key(lesson)
                    elif data.get("kind")=="case" and key in ITEMS:
                        _,_,_,_,opts,correct,why,_=ITEMS[key]
                    else:
                        raise ValueError("Unknown question.")
                    if not 0<=choice<len(opts):
                        raise ValueError("Choose an available answer.")
                    hint = ""
                    if key == TICKET:
                        hint = ticket_feedback(data.get("marks", []), choice)
                    passed = choice == correct and not hint
                    db.record(key,passed)
                    return self.reply({"correct":passed,"feedback":why if passed else hint or "Not quite. Revisit the explanation or evidence and try again.",
                                       "state":state(db)})
                if path=="/api/note":
                    key=data.get("id")
                    if key not in NOTE_KEYS:
                        raise ValueError("Unknown notebook item.")
                    db.put("note:"+key,valid_text(data.get("text"),6000,True))
                    return self.reply(state(db))
                if path=="/api/studio":
                    task=data.get("id")
                    if task not in CHALLENGE_MAP:
                        raise ValueError("Unknown challenge.")
                    code=valid_text(data.get("code"),6000,True)
                    db.put("v2:studio:"+task,code)
                    result=run(code, exercise=task if data.get("check") is True else None)
                    if data.get("check") is True:
                        passed=result["ok"] and result["output"].rstrip("\n")==CHALLENGE_MAP[task]["expected"].rstrip("\n")
                        db.record("studio:"+task,passed)
                        result["passed"]=passed
                        result["state"]=state(db)
                    return self.reply(result)
                if path=="/api/draft/save":
                    task=data.get("id")
                    if task not in CHALLENGE_MAP:
                        raise ValueError("Unknown challenge.")
                    db.put("v2:studio:"+task,valid_text(data.get("code"),6000,True))
                    return self.reply({"ok":True})
                if path=="/api/chat/delete":
                    cid=data.get("id")
                    if not db.has_chat(cid):
                        raise ValueError("Invalid conversation.")
                    db.delete(cid)
                    return self.reply(state(db))
                if path=="/api/lab":
                    if data.get("id")!="network-journey" or data.get("completed") is not True:
                        raise ValueError("Unknown lab.")
                    db.record("lab:network-journey",True)
                    return self.reply(state(db))
            finally:
                db.close()
            return self.reply({"error":"Not found."},404)
        except (TypeError,KeyError,OverflowError):
            return self.reply({"error":"Invalid request."},400)
        except (ValueError,OllamaError) as e:
            return self.reply({"error":str(e)[:180] or "Invalid request."},400)
        except (BrokenPipeError,ConnectionResetError):
            return
        except Exception:
            return self.reply({"error":"Local operation failed. Try again."},500)

    def stream_chat(self,data):
        prompt=valid_text(data.get("text"),4000)
        mode=data.get("mode","Security coach")
        if mode not in MODES_ALLOWED:
            raise ValueError("Choose a tutor mode.")
        model=data.get("model","")
        lesson_id = data.get("lesson")
        if lesson_id is not None and lesson_id not in academy.BY_ID:
            raise ValueError("Unknown lesson.")
        stage = data.get("stage")
        if stage is not None and (type(stage) is not int or not 0 <= stage < journey.SIZE or lesson_id):
            raise ValueError("Unknown learning stage.")
        local_answer=curated(prompt)
        if stage is not None and prompt == f"Coach me through {journey.MODULES[stage].skill}.":
            guide_db = self.server.store()
            try:
                local_answer = "AEGIS field guide (offline)\n\n" + journey.mentor(guide_db, stage)[0]
            finally:
                guide_db.close()
        if lesson_id:
            lesson = academy.BY_ID[lesson_id]
            if prompt == f"Help me understand {lesson.title} in simpler terms.":
                guide = GUIDES[lesson_id]
                local_answer = ("AEGIS course reference (offline)\n\n" + guide.concepts[0][1]
                                + "\n\nExample\n" + guide.example + "\n\n" + guide.takeaway)
        if not local_answer:
            if not local_name(model) or len(model)>128:
                raise ValueError("Choose an installed local model or ask a curated reference question.")
            try:
                if model not in self.server.client.models():
                    raise ValueError("Model not available locally.")
            except OllamaError as e:
                raise ValueError(str(e))
        if not self.server.chat_lock.acquire(blocking=False):
            return self.reply({"error":"The local mentor is finishing another reply. Please wait."},409)
        db=None; cancel=threading.Event()
        try:
            db=self.server.store()
            cid=data.get("id")
            if cid is not None:
                if not db.has_chat(cid):
                    raise ValueError("Conversation not found.")
            else:
                cid=db.create(mode)
            db.add(cid,"user",prompt)
            self.headers_base("application/x-ndjson; charset=utf-8")
            def send(obj):
                self.wfile.write((json.dumps(obj,ensure_ascii=False)+"\n").encode("utf-8"))
                self.wfile.flush()
            send({"type":"start","id":cid,"curated":bool(local_answer)})
            if local_answer:
                send({"type":"delta","text":local_answer})
                reply=local_answer
            else:
                history=db.messages(cid)
                context=academy.BY_ID.get(data.get("lesson"))
                if context:
                    # The extra context is not persisted as chat history.
                    history[-1]={"role":"user","content":"Current curriculum context (defensive education only): "+context.title+". "+context.body+"\nLearner's question: "+prompt}
                _, profile = journey.mentor(db, stage)
                if stage is not None:
                    unit = journey.MODULES[stage]
                    profile += " Current topic: " + unit.skill + ". " + unit.guide[0] + " Example: " + unit.guide[1]
                if profile:
                    history[-1] = {"role": "user", "content": "Teaching context for a fictional exercise. " + profile + "\nLearner asks: " + history[-1]["content"]}
                reply=""
                try:
                    for part in self.server.client.stream(model,mode,history,cancel):
                        if len(reply)+len(part)>20000:
                            raise OllamaError("Reply length limit reached.")
                        reply+=part
                        send({"type":"delta","text":part})
                    if not reply.strip():
                        raise OllamaError("The model returned an empty answer.")
                except OllamaError as e:
                    send({"type":"error","text":str(e)})
                    return
            mid=db.add(cid,"assistant",reply)
            send({"type":"done","id":cid,"message_id":mid})
        except (BrokenPipeError,ConnectionResetError,OSError):
            cancel.set()
        finally:
            if db:
                db.close()
            self.server.chat_lock.release()

def open_window(url):
    if os.name=="nt":
        candidates=[Path(os.environ.get("ProgramFiles(x86)","C:/Program Files (x86)"))/"Microsoft/Edge/Application/msedge.exe",
                    Path(os.environ.get("ProgramFiles","C:/Program Files"))/"Microsoft/Edge/Application/msedge.exe"]
        for p in candidates:
            if p.is_file():
                try:
                    subprocess.Popen([str(p),"--app="+url,"--start-maximized","--no-first-run"])
                    return
                except OSError:
                    pass
    webbrowser.open(url)

def main():
    parser=argparse.ArgumentParser(description="Run AEGIS Learning Studio locally.")
    parser.add_argument("--no-browser",action="store_true")
    parser.add_argument("--port",type=int,default=0)
    parser.add_argument("--db",default=None,help="Use an alternate database (e.g. for testing).")
    args=parser.parse_args()
    server=Server(("127.0.0.1",args.port),args.db)
    url=f"http://127.0.0.1:{server.server_port}/#"+server.access.grant
    print(f"AEGIS Learning Studio {__version__}\nKeep this window open. Use Quit in AEGIS or Ctrl+C here to stop the local service.",flush=True)
    if args.no_browser:
        print("Private single-use launch link (expires in two minutes). Do not share.", flush=True)
        print(url, flush=True)
    else:
        threading.Timer(.4,open_window,args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__=="__main__":
    main()
