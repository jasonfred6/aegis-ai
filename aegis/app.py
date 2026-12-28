"""AEGIS desktop. All Tk and SQLite updates run on the main thread."""
import queue
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from pathlib import Path

from .ollama import MODES, OllamaClient
from .storage import Store
from .practice import ITEMS, next_topic

BG, NAV, CARD, RAISED = "#0c121d", "#101a29", "#152234", "#20334a"
INK, DIM, MINT, BLUE, GOLD = "#f2f6fe", "#afc1d6", "#61e4c3", "#9abfff", "#ffcb85"


def frame(parent, bg=BG, **kw):
    return tk.Frame(parent, bg=bg, **kw)


def label(parent, text, size=10, color=INK, bold=False, **kw):
    return tk.Label(parent, text=text, bg=parent["bg"], fg=color, anchor="w",
                    font=("Segoe UI", size, "bold" if bold else "normal"), **kw)


def button(parent, text, action, accent=False, **kw):
    bg = MINT if accent else RAISED
    b = tk.Button(parent, text=text, command=action, bg=bg, fg=BG if accent else INK,
                  activebackground="#97f3da" if accent else "#354e70",
                  activeforeground=BG if accent else INK, disabledforeground="#7390a7",
                  relief="flat", bd=0, highlightthickness=1, highlightcolor=BLUE,
                  highlightbackground=bg, padx=10, pady=6, cursor="hand2",
                  font=("Segoe UI", 10, "bold"), **kw)
    b.bind("<Enter>", lambda _: b.configure(bg=b["activebackground"]) if b["state"] == "normal" else None)
    b.bind("<Leave>", lambda _: b.configure(bg=bg))
    return b


def prose(parent, text, color=INK, size=11, mono=False):
    w = label(parent, text, size, color, justify="left", wraplength=400, padx=0)
    if mono:
        w.configure(font=("Consolas", 10))
    w.pack(fill="x", pady=4)
    w.bind("<Configure>", lambda e: w.configure(wraplength=max(80, e.width - 6)))
    return w


class App:
    def __init__(self, root, store=None, client=None, refresh=True):
        self.root = root
        self.store = store or Store()
        self.client = client or OllamaClient()
        self.events = queue.Queue()
        self.current = None
        self.busy = self.refreshing = False
        self.job = 0
        self.cancel = threading.Event()
        self.rows = []
        self.partial = ""
        self.note = self.topic = None
        self.filter = "All"
        self.page = "Tutor"
        self.compact = None
        self.status = tk.StringVar(value="Checking Ollama…" if refresh else "Offline practice available")
        self.mode = tk.StringVar(value="Security coach")
        self.model = tk.StringVar()
        self.search = tk.StringVar()
        root.title("AEGIS AI   /   Security learning studio")
        root.configure(bg=BG)
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        root.minsize(min(700, sw-30), min(480, sh-90))
        root.geometry(f"{min(1180, sw-40)}x{min(800, sh-100)}")
        root.protocol("WM_DELETE_WINDOW", self.close)
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TCombobox", padding=4, arrowcolor=INK, background=RAISED,
                        bordercolor=RAISED, fieldbackground=CARD, foreground=INK)
        style.map("TCombobox", fieldbackground=[("readonly", CARD)], foreground=[("readonly", INK)])
        style.configure("Vertical.TScrollbar", background=RAISED, troughcolor=NAV,
                        bordercolor=NAV, arrowcolor=DIM, arrowsize=12)
        root.option_add("*TCombobox*Listbox.background", CARD)
        root.option_add("*TCombobox*Listbox.foreground", INK)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)
        bar = frame(root, NAV, padx=14, pady=9)
        bar.grid(row=0, column=0, sticky="ew")
        logo = tk.Canvas(bar, width=32, height=34, bg=NAV, highlightthickness=0)
        logo.pack(side="left", padx=(0, 6))
        logo.create_polygon(16,2,29,7,27,22,16,32,5,22,3,7, fill="#163c40", outline=MINT, width=2)
        logo.create_line(9,21,16,10,23,21,fill=MINT,width=3)
        logo.create_line(13,19,19,19,fill=MINT,width=2)
        label(bar, "AEGIS", 14, INK, True).pack(side="left", padx=(0,15))
        self.tabs = {}
        for name in ("Tutor", "Practice", "Review"):
            b = button(bar, name, lambda n=name: self.show(n))
            b.unbind("<Leave>")
            b.unbind("<Enter>")
            b.pack(side="left", padx=2)
            self.tabs[name] = b
        self.version = label(bar, "LOCAL   /   0.2", 9, DIM, True)
        self.version.pack(side="right")
        self.chat = frame(root)
        self.chat.grid(row=1,column=0,sticky="nsew")
        self.chat.columnconfigure(1,weight=1)
        self.chat.rowconfigure(0,weight=1)
        self.build_chat()
        self.study = frame(root)
        self.canvas = tk.Canvas(self.study, bg=BG, highlightthickness=0, width=1, height=1)
        scroll = ttk.Scrollbar(self.study, command=self.canvas.yview)
        scroll.pack(side="right",fill="y")
        self.canvas.pack(fill="both",expand=True)
        self.canvas.configure(yscrollcommand=scroll.set)
        self.content = frame(self.canvas, padx=20, pady=16)
        self.window = self.canvas.create_window(0,0,anchor="nw",window=self.content)
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.window,width=e.width))
        self.content.bind("<Configure>", lambda _: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        root.bind("<MouseWheel>", self.wheel)
        self.footer = label(root, "", 9, DIM, textvariable=self.status, padx=12, pady=5, justify="left")
        self.footer.grid(row=2,column=0,sticky="ew")
        root.bind("<Configure>", self.resize)
        root.bind("<Control-n>", lambda _: self.new_chat())
        root.bind("<Escape>", lambda _: self.stop() if self.busy else None)
        self.refresh_history()
        self.render_chat()
        self.show("Tutor")
        self.sync()
        self.poll_id = root.after(50, self.poll)
        if refresh:
            self.refresh_models()

    def resize(self, event):
        if event.widget is not self.root:
            return
        self.footer.configure(wraplength=max(200,event.width-32))
        compact = event.width < max(870, int(float(self.root.tk.call("tk", "scaling"))*560))
        if compact == self.compact:
            return
        self.compact = compact
        self.sidebar.place_forget()
        if compact:
            self.sidebar.grid_remove()
            self.version.pack_forget()
            self.history_btn.grid(row=0,column=0,padx=(0,6))
        else:
            self.sidebar.grid()
            self.history_btn.grid_remove()
            self.version.pack(side="right")

    def build_chat(self):
        side = self.sidebar = frame(self.chat,NAV,padx=12,pady=12)
        side.grid(row=0,column=0,sticky="ns")
        side.columnconfigure(0,weight=1)
        side.rowconfigure(3,weight=1)
        self.back=button(side,"Back to chat",self.toggle_sidebar)
        self.new_button = button(side,"+  New chat",self.new_chat,True)
        self.new_button.grid(row=0,column=0,sticky="ew")
        label(side,"SEARCH HISTORY",9,DIM,True).grid(row=1,column=0,sticky="w",pady=(18,5))
        search = tk.Entry(side, textvariable=self.search, width=15, bg=CARD,fg=INK,
                          insertbackground=MINT, relief="flat", font=("Segoe UI",10))
        search.grid(row=2,column=0,sticky="ew",ipady=6)
        self.search_entry=search
        self.search.trace_add("write",lambda *_: self.refresh_history())
        self.history = tk.Listbox(side,width=21,height=1,bg=NAV,fg=DIM,selectbackground=RAISED,
                                  selectforeground=INK,bd=0,highlightthickness=0,font=("Segoe UI",10),
                                  activestyle="none",exportselection=False)
        self.history.grid(row=3,column=0,sticky="nsew",pady=10)
        self.history.bind("<<ListboxSelect>>", self.open_history)
        actions=frame(side,NAV)
        actions.grid(row=4,column=0,sticky="ew")
        self.rename_btn=button(actions,"Rename",self.rename)
        self.rename_btn.pack(side="left",fill="x",expand=True)
        self.delete_button=button(actions,"Delete",self.delete_chat)
        self.delete_button.pack(side="left",padx=(4,0),fill="x",expand=True)
        main=frame(self.chat,padx=14,pady=10)
        main.grid(row=0,column=1,sticky="nsew")
        main.columnconfigure(0,weight=1)
        main.rowconfigure(1,weight=1)
        controls=frame(main)
        controls.grid(row=0,column=0,sticky="ew",pady=(0,10))
        controls.columnconfigure(2,weight=1)
        self.history_btn=button(controls,"Chats",self.toggle_sidebar)
        self.mode_box=ttk.Combobox(controls,textvariable=self.mode,values=list(MODES),width=14,state="readonly")
        self.mode_box.grid(row=0,column=1,sticky="ew",padx=(0,6))
        self.mode_box.bind("<<ComboboxSelected>>",lambda _: self.render_chat())
        self.model_box=ttk.Combobox(controls,textvariable=self.model,width=3,state="readonly")
        self.model_box.grid(row=0,column=2,sticky="ew")
        self.model_box.bind("<<ComboboxSelected>>",lambda _: self.store.put("model",self.model.get()))
        self.refresh_button=button(controls,"Refresh",self.refresh_models)
        self.refresh_button.grid(row=0,column=3,padx=(6,0))
        panel=frame(main,CARD)
        panel.grid(row=1,column=0,sticky="nsew")
        self.transcript=tk.Text(panel,width=1,height=1,wrap="word",bg=CARD,fg=INK,bd=0,
                        padx=16,pady=12,highlightthickness=0,font=("Segoe UI",11),spacing2=3,
                        selectbackground="#335875",cursor="arrow")
        scroll=ttk.Scrollbar(panel,command=self.transcript.yview)
        scroll.pack(side="right",fill="y")
        self.transcript.configure(yscrollcommand=scroll.set)
        self.transcript.pack(fill="both",expand=True)
        for name,color,size in [("user",BLUE,10),("assistant",MINT,10),("title",INK,17),("prompt",MINT,11)]:
            self.transcript.tag_configure(name,foreground=color,font=("Segoe UI",size,"bold"),spacing1=10,spacing3=5)
        self.transcript.tag_configure("muted",foreground=DIM,spacing3=8)
        self.transcript.tag_configure("code",foreground="#c6e3ff",background="#0a1523",font=("Consolas",10),lmargin1=10,lmargin2=10)
        tools=frame(main)
        tools.grid(row=2,column=0,sticky="ew",pady=6)
        self.fresh=button(tools,"New",self.new_chat)
        self.fresh.pack(side="left")
        self.copy_btn=button(tools,"Copy reply",self.copy_reply)
        self.copy_btn.pack(side="left",padx=5)
        self.retry_btn=button(tools,"Retry",lambda: self.send(retry=True))
        self.retry_btn.pack(side="left")
        self.hint=label(tools,"Ctrl + Enter to send",9,DIM)
        self.hint.pack(side="right")
        compose=frame(main,RAISED,padx=2,pady=2)
        compose.grid(row=3,column=0,sticky="ew")
        compose.columnconfigure(0,weight=1)
        self.input=tk.Text(compose,width=1,height=2,wrap="word",bg=NAV,fg=INK,insertbackground=MINT,
                     font=("Segoe UI",11),relief="flat",highlightthickness=1,highlightbackground=NAV,
                     highlightcolor=MINT,padx=10,pady=8,undo=True)
        self.input.grid(row=0,column=0,sticky="ew")
        self.input.bind("<Control-Return>",self.send_shortcut)
        self.send_button=button(compose,"Send",self.send,True)
        self.send_button.grid(row=0,column=1,sticky="ns",padx=(2,0))

    def toggle_sidebar(self):
        if self.sidebar.winfo_ismapped():
            self.sidebar.place_forget()
        else:
            self.back.grid(row=5,column=0,sticky="ew",pady=(5,0))
            self.sidebar.place(x=0,y=0,relheight=1)
            self.sidebar.lift()

    def show(self, page):
        self.save_note()
        self.page=page
        if self.compact:
            self.sidebar.place_forget()
        for name,b in self.tabs.items():
            b.configure(bg="#19403f" if name==page else NAV, fg=MINT if name==page else DIM)
        if page=="Tutor":
            self.study.grid_remove()
            self.chat.grid()
            self.input.focus_set()
        else:
            self.chat.grid_remove()
            self.study.grid(row=1,column=0,sticky="nsew")
            self.catalog() if page=="Practice" else self.review()

    def refresh_history(self):
        term=self.search.get().casefold().strip()
        self.rows=[r for r in self.store.list() if term in r["title"].casefold()]
        self.history.delete(0,"end")
        for i,row in enumerate(self.rows):
            self.history.insert("end",row["title"])
            if row["id"]==self.current:
                self.history.selection_set(i)
                self.history.see(i)

    def open_history(self,_=None):
        selection=self.history.curselection()
        if self.busy or not selection:
            return
        row=self.rows[selection[0]]
        if row["id"]!=self.current:
            if not self.discard_draft():
                self.refresh_history()
                return
            self.current=row["id"]
            self.mode.set(row["mode"])
            self.render_chat()
            self.sync()
        if self.compact:
            self.sidebar.place_forget()

    def discard_draft(self):
        if self.input.get("1.0","end-1c").strip() and not messagebox.askyesno("Unsaved message","Discard your unsent message?"):
            return False
        self.input.delete("1.0","end")
        self.input.edit_reset()
        return True

    def new_chat(self, prompt=""):
        if self.busy or not self.discard_draft():
            return
        self.current=None
        self.search.set("")
        self.history.selection_clear(0,"end")
        if self.compact:
            self.sidebar.place_forget()
        if prompt:
            self.mode.set("Security coach")
            self.input.insert("1.0",prompt)
        self.show("Tutor")
        self.render_chat()
        self.sync()

    def rename(self):
        if self.current and not self.busy:
            value=simpledialog.askstring("Rename chat","Chat title",parent=self.root)
            if value and value.strip():
                self.store.rename(self.current,value)
                self.search.set("")

    def delete_chat(self):
        if self.current and not self.busy and messagebox.askyesno("Delete chat","Remove this conversation from local history?"):
            self.store.delete(self.current)
            self.current=None
            self.refresh_history()
            self.render_chat()
            self.sync()

    def copy_reply(self):
        for row in reversed(self.store.messages(self.current)):
            if row["role"]=="assistant":
                self.root.clipboard_clear()
                self.root.clipboard_append(row["content"])
                self.status.set("Last complete reply copied.")
                break

    def prompt(self,text):
        if not self.busy and self.discard_draft():
            self.input.insert("1.0",text)
            self.input.focus_set()

    def render_chat(self):
        t=self.transcript
        t.configure(state="normal")
        t.delete("1.0","end")
        rows=self.store.messages(self.current) if self.current else []
        if not rows:
            t.insert("end",self.mode.get().upper()+"\n","assistant")
            t.insert("end","What would you like to learn?\n","title")
            t.insert("end","Pick a starter or type below. Practice works even when Ollama is offline.\n","muted")
            topics={
                "Security coach":["How do I read a sign-in alert?","Teach me to spot misleading emails.","Give me a short backup recovery quiz."],
                "Python tutor":["Explain a for loop with a list of colors.","Help me understand dictionaries.","Give me a beginner exercise on functions."],
                "Learning":["Explain DNS in everyday language.","Help me plan a study session.","Quiz me on computer memory."]}
            for i,text in enumerate(topics.get(self.mode.get(),[])):
                tag=f"starter{i}"
                t.insert("end","›  "+text+"\n",("prompt",tag))
                t.tag_bind(tag,"<Button-1>",lambda _,s=text:self.prompt(s))
                t.tag_bind(tag,"<Enter>",lambda _:t.configure(cursor="hand2"))
                t.tag_bind(tag,"<Leave>",lambda _:t.configure(cursor="arrow"))
            t.insert("end","\nChats are stored on this device without encryption. Leave out secrets and verify AI answers.","muted")
            t.yview_moveto(0)
        for row in rows:
            role=row["role"]
            t.insert("end",("YOU" if role=="user" else "AEGIS")+"\n",role)
            code=False
            for line in row["content"].splitlines():
                if role=="assistant" and line.strip().startswith(chr(96)*3):
                    code=not code
                else:
                    t.insert("end",line+"\n","code" if code else "body")
            t.insert("end","\n")
        if rows:
            t.see("end")
        t.configure(state="disabled")


    def sync(self):
        idle=not self.busy and not self.refreshing
        for b in (self.new_button,self.fresh):
            b.configure(state="disabled" if self.busy else "normal")
        for b in (self.rename_btn,self.delete_button):
            b.configure(state="normal" if self.current and not self.busy else "disabled")
        self.mode_box.configure(state="disabled" if self.current or self.busy else "readonly")
        self.refresh_button.configure(state="normal" if idle else "disabled")
        self.model_box.configure(state="readonly" if idle else "disabled")
        self.input.configure(state="disabled" if self.busy else "normal")
        self.search_entry.configure(state="disabled" if self.busy else "normal")
        self.history.configure(state="disabled" if self.busy else "normal")
        self.send_button.configure(text="Stop" if self.busy else "Send",
            command=self.stop if self.busy else self.send,
            state="normal" if self.busy or (idle and self.model.get()) else "disabled")
        rows=self.store.messages(self.current) if self.current else []
        self.retry_btn.configure(state="normal" if rows and rows[-1]["role"]=="user" and idle and self.model.get() else "disabled")
        self.copy_btn.configure(state="normal" if any(r["role"]=="assistant" for r in rows) else "disabled")

    def refresh_models(self):
        if self.busy or self.refreshing:
            return
        self.refreshing=True
        self.status.set("Checking Ollama on this computer…")
        self.sync()
        def worker():
            try:
                self.events.put((None,"models",self.client.models()))
            except Exception as exc:
                self.events.put((None,"offline",str(exc)))
        threading.Thread(target=worker,daemon=True).start()

    def send_shortcut(self,_):
        self.send()
        return "break"

    def send(self,retry=False):
        if self.busy or self.refreshing or not self.model.get():
            return
        if not retry:
            text=self.input.get("1.0","end-1c").strip()
            if not text or len(text)>12000:
                self.status.set("Enter a message of 1 to 12,000 characters.")
                return
            if not self.current:
                self.current=self.store.create(self.mode.get())
            self.store.add(self.current,"user",text)
            self.input.delete("1.0","end")
            self.input.edit_reset()
            self.search.set("")
        history=self.store.messages(self.current)
        if not history or history[-1]["role"]!="user":
            return
        self.busy=True
        self.job+=1
        self.partial=""
        self.started=time.monotonic()
        self.cancel=threading.Event()
        job,cancel,model,mode=self.job,self.cancel,self.model.get(),self.mode.get()
        self.render_chat()
        self.sync()
        self.status.set("Waiting for the local model…")
        def worker():
            try:
                if hasattr(self.client,"stream"):
                    parts=self.client.stream(model,mode,history,cancel)
                else:
                    parts=[self.client.chat(model,mode,history)]
                for part in parts:
                    if cancel.is_set():
                        return
                    self.events.put((job,"part",part))
                self.events.put((job,"done",""))
            except Exception as exc:
                self.events.put((job,"error",str(exc)))
        threading.Thread(target=worker,daemon=True).start()

    def stop(self):
        if self.busy:
            self.cancel.set()
            self.job+=1
            self.finish("Stopped. Your question is saved. Retry to request another answer.")

    def finish(self, error=""):
        self.busy=False
        if not error and self.partial.strip():
            self.store.add(self.current,"assistant",self.partial.strip())
            self.status.set(f"Reply saved on this device   /   {time.monotonic()-self.started:.1f} s")
        else:
            self.status.set((error or "Empty reply. Try another model.")[:170])
        self.render_chat()
        self.sync()
        self.refresh_history()
        if self.page=="Tutor":
            self.input.focus_set()

    def poll(self):
        try:
            for _ in range(150):
                job,kind,data=self.events.get_nowait()
                if job is not None and (job!=self.job or not self.busy):
                    continue
                if kind in ("models","offline"):
                    self.refreshing=False
                    names=data if kind=="models" else []
                    self.model_box.configure(values=names)
                    chosen=self.model.get() or self.store.get("model")
                    self.model.set(chosen if chosen in names else (names[0] if names else ""))
                    self.status.set("Ollama connected  /  Choose a downloaded model" if names else
                        ("No downloaded chat models found. Practice is available offline." if kind=="models" else data[:160]))
                    self.sync()
                elif kind=="part" and data:
                    t=self.transcript
                    follow=t.yview()[1]>.97
                    t.configure(state="normal")
                    if not self.partial:
                        t.insert("end","AEGIS\n","assistant")
                    self.partial+=data
                    t.insert("end",data)
                    if follow:
                        t.see("end")
                    t.configure(state="disabled")
                elif kind in ("done","error"):
                    self.finish(data)
        except queue.Empty:
            pass
        finally:
            if self.busy:
                progress="Receiving reply" if self.partial else "Waiting for first words"
                self.status.set(f"{progress}   /   {int(time.monotonic()-self.started)} s   /   Esc to stop")
            self.poll_id=self.root.after(60,self.poll)

    def wheel(self,event):
        if self.page!="Tutor" and event.widget is not self.note:
            self.canvas.yview_scroll(-1 if event.delta>0 else 1,"units")

    def save_note(self):
        if self.note is not None and self.note.winfo_exists():
            self.store.put("note:"+self.topic,self.note.get("1.0","end-1c"))

    def clear(self):
        self.save_note()
        self.note=self.topic=None
        for w in self.content.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)

    def block(self,color=CARD):
        box=frame(self.content,color,padx=16,pady=12)
        box.pack(fill="x",pady=(0,10))
        return box

    def catalog(self, selected=None):
        self.clear()
        if selected:
            self.filter=selected
        progress=self.store.progress()
        count=sum(bool(progress.get(k,{}).get("passed")) for k in ITEMS)
        hero=self.block("#153235")
        ring=tk.Canvas(hero,width=112,height=112,bg=hero["bg"],highlightthickness=0)
        ring.pack(side="right",padx=8)
        ring.create_oval(9,9,103,103,outline="#295053",width=8)
        if count:
            ring.create_arc(9,9,103,103,start=90,extent=-359.99*count/len(ITEMS),style="arc",outline=MINT,width=8)
        ring.create_text(56,56,text=f"{count}/{len(ITEMS)}",fill=INK,font=("Segoe UI",13,"bold"))
        label(hero,"DEFENSIVE SECURITY",9,MINT,True).pack(anchor="w")
        prose(hero,"Practice studio",INK,17)
        topic=next_topic(progress)
        prose(hero,("Up next  /  "+topic) if topic else "All exercises passed. Revisit your notes in Review.",DIM,10)
        button(hero,"Continue" if topic else "Review notes",lambda:self.exercise(topic) if topic else self.show("Review"),True).pack(anchor="w",pady=(4,0))
        filters=frame(self.content)
        filters.pack(fill="x",pady=(2,12))
        for name in ("All","Lessons","Cases","Unfinished"):
            button(filters,name,lambda n=name:self.catalog(n),name==self.filter).pack(side="left",padx=(0,5))
        visible=0
        for name,(area,_,ev,*_) in ITEMS.items():
            state=progress.get(name,{})
            if ((self.filter=="Lessons" and ev) or (self.filter=="Cases" and not ev)
                    or (self.filter=="Unfinished" and state.get("passed"))):
                continue
            visible+=1
            card=self.block()
            button(card,"Review" if state.get("passed") else "Open",lambda k=name:self.exercise(k)).pack(side="right")
            tag=("CASE   /   "+area.upper()) if ev else "LESSON"
            label(card,tag+("   •   PASSED" if state.get("passed") else ""),9,MINT if state.get("passed") else BLUE,True).pack(anchor="w")
            prose(card,name,INK,12)
        if not visible:
            prose(self.content,"You have passed every exercise. Select All to practice again.")

    def exercise(self,name):
        self.clear()
        self.topic=name
        area,body,evidence,question,choices,correct,why,hint=ITEMS[name]
        top=frame(self.content)
        top.pack(fill="x",pady=(0,10))
        button(top,"‹  Practice",self.catalog).pack(side="left")
        label(top,"FICTIONAL CASE" if evidence else "LESSON",9,BLUE,True).pack(side="right")
        prose(self.content,name,INK,17)
        prose(self.content,body,DIM)
        if evidence:
            box=self.block(NAV)
            label(box,"EVIDENCE",9,MINT,True).pack(anchor="w")
            prose(box,evidence,INK,10,True)
        box=self.block()
        prose(box,question)
        self.hint_btn=None
        self.answers=[]
        for i,option in enumerate(choices):
            b=button(box,chr(65+i)+"   "+option,lambda j=i:self.check(j),anchor="w",justify="left",wraplength=400)
            b.pack(fill="x",pady=3)
            b.bind("<Configure>",lambda e,w=b:w.configure(wraplength=max(70,e.width-34)))
            self.answers.append(b)
        self.feedback=prose(box,"Choose an answer to see feedback.",DIM,10)
        if hint:
            self.hint_btn=button(box,"Show hint",lambda:self.feedback.configure(text=hint,fg=BLUE))
            self.hint_btn.pack(anchor="w")
        self.next_btn=button(box,"Next exercise  ›",self.advance,True)
        notes=self.block()
        label(notes,"FIELD NOTES   /   SAVED LOCALLY ON LEAVING",9,MINT,True).pack(anchor="w")
        prose(notes,"What did you observe? What is still uncertain? What would you do next?",DIM,10)
        self.note=tk.Text(notes,height=4,width=1,wrap="word",bg=BG,fg=INK,insertbackground=MINT,
                          relief="flat",padx=9,pady=8,font=("Segoe UI",10),undo=True)
        self.note.pack(fill="x",pady=5)
        self.note.insert("1.0",self.store.get("note:"+name))
        self.note.edit_reset()
        actions=frame(notes,CARD)
        actions.pack(fill="x")
        button(actions,"Save notes",self.save_action).pack(side="left")
        button(actions,"Ask coach",lambda:self.ask(name)).pack(side="left",padx=6)

    def save_action(self):
        self.save_note()
        self.status.set("Notes saved on this device.")

    def ask(self,name):
        if self.busy:
            messagebox.showinfo("Tutor busy","Finish or stop the current reply first.")
            return
        area,body,evidence,question,*_=ITEMS[name]
        self.new_chat(f"Coach me through this {area} exercise. Give one hint and ask me to reason it out.\n{body}\n{evidence}\n{question}")

    def check(self,index):
        _,_,_,_,choices,correct,why,hint=ITEMS[self.topic]
        passed=index==correct
        self.store.record(self.topic,passed)
        if passed:
            if self.hint_btn:
                self.hint_btn.pack_forget()
            self.feedback.configure(text="Correct. "+why,fg=MINT)
            for b in self.answers:
                b.configure(state="disabled")
            self.answers[index].configure(disabledforeground=MINT)
            self.next_btn.pack(anchor="w",pady=5)
        else:
            self.feedback.configure(text="Try again. "+(hint or "Reread the lesson and choose the safest response."),fg=GOLD)
            self.answers[index].configure(state="disabled")
        self.content.update_idletasks()
        height=self.content.winfo_height()
        bottom=self.feedback.winfo_rooty()-self.canvas.winfo_rooty()+self.feedback.winfo_height()
        if bottom>self.canvas.winfo_height():
            self.canvas.yview_moveto(self.canvas.yview()[0]+(bottom-self.canvas.winfo_height()+60)/height)

    def advance(self):
        keys=list(ITEMS)
        i=keys.index(self.topic)+1
        if i<len(keys):
            self.exercise(keys[i])
        else:
            self.catalog("All")

    def review(self):
        self.clear()
        progress=self.store.progress()
        prose(self.content,"Review notebook",INK,18)
        prose(self.content,"Return to missed questions and revisit your saved observations.",DIM,10)
        button(self.content,"Export notes…",self.export).pack(anchor="w",pady=(5,12))
        found=False
        for name in sorted(ITEMS,key=lambda k:progress.get(k,{}).get("passed",0)):
            record=progress.get(name,{})
            note=self.store.get("note:"+name)
            if not record and not note.strip():
                continue
            found=True
            box=self.block()
            button(box,"Reopen",lambda k=name:self.exercise(k)).pack(side="right")
            state="Passed" if record.get("passed") else ("Try again" if record else "In progress")
            label(box,f"{state}   /   {record.get('attempts',0)} answers",9,MINT if record.get("passed") else GOLD,True).pack(anchor="w")
            prose(box,name,INK,12)
            if note.strip():
                prose(box,note,DIM,10)
        if not found:
            prose(self.content,"Your first answer or saved note will appear here.")
            button(self.content,"Open practice",lambda:self.show("Practice"),True).pack(anchor="w")

    def export(self):
        lines=[f"{name}\n{self.store.get('note:'+name)}" for name in ITEMS if self.store.get("note:"+name).strip()]
        if not lines:
            messagebox.showinfo("Notes","Save a note in Practice before exporting.")
            return
        path=filedialog.asksaveasfilename(defaultextension=".txt",initialfile="AEGIS-notes.txt",
                                          filetypes=[("Plain text","*.txt")])
        if path:
            try:
                Path(path).write_text("\n\n".join(lines),encoding="utf-8")
                self.status.set("Notes exported as plain text.")
            except OSError as exc:
                messagebox.showerror("Could not export",str(exc))

    def close(self):
        if self.busy and not messagebox.askyesno("Close AEGIS","Stop the pending reply and close?"):
            return
        self.save_note()
        self.cancel.set()
        self.root.after_cancel(self.poll_id)
        self.store.close()
        self.root.destroy()


def main():
    if sys.platform=="win32":
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError,OSError):
            pass
    root=tk.Tk()
    App(root)
    root.mainloop()


if __name__=="__main__":
    main()

