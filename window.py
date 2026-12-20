"""Small Windows launcher. All Tk access stays on the UI thread."""
import os
import queue
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motionkit import VERSION, locate, process, check, PRESETS, TARGETS

BG, FG, MUTED, CARD, ACC = "#10171d", "#f1f6f6", "#a8bac5", "#202e38", "#5ce3c1"
LABELS = ("Ходьба", "Паркур", "Перекаты", "Без коррекции")
HELP = ("Ровный пол, стабилизация стоп. Кисти движутся свободно.",
        "Разные высоты опоры, мягкая фиксация стоп и ладоней.",
        "Опора на пол руками, ногами и корпусом.",
        "Без сглаживания и фиксации контактов. Для ручной правки.")


def window(initial=None):
    app = tk.Tk()
    app.title("MotionKit   /   " + VERSION)
    app.configure(bg=BG, padx=28, pady=21)
    app.columnconfigure(0, weight=1)
    app.option_add("*Font", "{Segoe UI} 10")
    style = ttk.Style(app)
    style.theme_use("clam")
    style.configure("TCombobox", padding=7, borderwidth=0, arrowsize=14,
                    foreground=FG, fieldbackground=CARD, background=CARD, arrowcolor=ACC)
    style.map("TCombobox", fieldbackground=[("readonly",CARD)],
              selectbackground=[("readonly",CARD)], selectforeground=[("readonly",FG)])
    style.configure("Horizontal.TProgressbar", background=ACC, troughcolor=CARD,
                    lightcolor=ACC, darkcolor=ACC, borderwidth=0)
    vals = {}
    def panel():
        pane=tk.Frame(app, bg=BG)
        pane.grid(sticky="ew")
        return pane
    def label(pane,text,fg=FG,font=("Segoe UI",10),**kw):
        return tk.Label(pane,text=text,fg=fg,bg=BG,font=font,anchor="w",**kw)
    def button(pane,name,action,accent=False):
        return tk.Button(pane,text=name,command=action,bd=0,relief="flat",cursor="hand2",
                         font=("Segoe UI Semibold",10),padx=16,pady=7,highlightthickness=0,
                         disabledforeground="#84949b",bg=ACC if accent else CARD,
                         activebackground="#86f5d7",activeforeground=BG,fg=BG if accent else FG)
    def entry(pane,variable,width=44):
        return tk.Entry(pane,textvariable=variable,relief="flat",fg=FG,bg=CARD,insertbackground=FG,
                        selectbackground="#316759",width=width,highlightthickness=0)
    top=panel()
    label(top,"MotionKit",ACC,("Segoe UI Semibold",20)).pack(side="left")
    label(top,"GEM-X   /   SOMA 77   /   30 FPS",MUTED,("Consolas",10)).pack(side="right")
    label(app,"Видео в анимацию",FG,("Segoe UI Semibold",15)).grid(sticky="w",pady=(10,0))
    label(app,"Один человек в кадре. Для лучшего результата закрепите камеру.",MUTED).grid(sticky="w",pady=(0,5))
    def path_row(key,title,value):
        var = vals[key] = tk.StringVar(value=str(value or ""))
        def pick():
            path = (filedialog.askopenfilename(title=title,filetypes=[("Видео","*.mp4 *.mov *.mkv *.avi *.webm"),("Все","*")])
                    if key=="video" else filedialog.askdirectory(title=title))
            if path: var.set(path)
        label(app,title).grid(sticky="w",pady=(9,3))
        row=panel()
        button(row,"Выбрать",pick).pack(side="right",padx=(8,0))
        entry(row,var,60).pack(side="left",ipady=7,fill="x",expand=True)
    path_row("video","Видео",initial)
    path_row("out","Куда сохранить",Path.home()/"Videos"/"MotionKit")
    path_row("home","Папка RGB MoCap",locate())
    row=panel()
    row.columnconfigure(3,weight=1)
    for col, text in enumerate(("Начало, с", "Конец, с", "Движение", "Экспорт")):
        label(row,text).grid(row=0,column=col,sticky="w",pady=(15,4))
    for idx,key in enumerate(("start","end")):
        vals[key] = tk.StringVar(value="0" if not idx else "")
        entry(row,vals[key],10).grid(row=1,column=idx,padx=(0,12),ipady=7)
    choices=ttk.Combobox(row,values=LABELS,width=18,state="readonly")
    choices.current(0)
    choices.grid(row=1,column=2,padx=(0,12),sticky="ew")
    targets=ttk.Combobox(row,values=("SOMA + Manny","SOMA + Quinn","Только SOMA"),width=18,state="readonly")
    targets.current(0)
    targets.grid(row=1,column=3,sticky="ew")
    info=label(app,HELP[0],ACC)
    info.grid(sticky="w",pady=(7,0))
    choices.bind("<<ComboboxSelected>>",lambda e: info.configure(text=HELP[choices.current()]))
    label(app,"Пустой конец — до конца ролика. Один фрагмент до 60 секунд.",MUTED).grid(sticky="w")
    mesh=tk.BooleanVar(value=False)
    toggle=tk.Checkbutton(app,text="Добавить меш манекена в FBX",variable=mesh,fg=FG,bg=BG,
                activebackground=BG,activeforeground=FG,highlightthickness=0,selectcolor=CARD)
    toggle.grid(sticky="w",pady=(6,4))
    def change_target(_):
        if targets.current()==2: mesh.set(False)
        toggle.configure(state="disabled" if targets.current()==2 else "normal")
    targets.bind("<<ComboboxSelected>>",change_target)
    status=label(app,"Готов к работе",MUTED)
    status.grid(sticky="w",pady=(10,5))
    bar=ttk.Progressbar(app,maximum=6,mode="determinate")
    bar.grid(sticky="ew",ipady=0)
    actions=panel()
    events=queue.Queue()
    running=False
    result=None
    steps=["Проверка GEM-X","Захват тела и рук","Подготовка движения",
           "Экспорт FBX и BVH","Сборка видео","Проверка файлов"]
    def start(test=False):
        nonlocal running
        if running: return
        try:
            home = locate(vals["home"].get().strip())
            if not test:
                fields={k:v.get().strip() for k,v in vals.items()}
                if not fields["video"] or not fields["out"]:
                    raise ValueError("Выберите видео и папку результата.")
                args = (fields["video"],fields["out"],home,tuple(PRESETS)[choices.current()],
                        TARGETS[targets.current()],float(fields["start"].replace(",",".") or 0),
                        float(fields["end"].replace(",",".")) if fields["end"] else None,mesh.get())
        except ValueError as exc:
            messagebox.showerror("MotionKit",str(exc))
            return
        running=True
        for control in (run,probe,show):control.configure(state="disabled")
        status.configure(text="Проверка установки…",fg=MUTED)
        bar.configure(value=0)
        def worker():
            try:
                if test:
                    check(home)
                    events.put(("ready",None))
                else:
                    folder=process(*args,progress=lambda msg:events.put(("progress",int(msg[0]))))
                    events.put(("done",folder))
            except Exception as exc:
                events.put(("error",str(exc)))
        threading.Thread(target=worker,daemon=False).start()
        app.after(100,poll)
    def poll():
        nonlocal running,result
        while not events.empty():
            event,val=events.get()
            if event=="progress":
                status.configure(text=f"{val}/6   {steps[val-1]}…")
                bar.configure(value=val-.75)
                continue
            running=False
            for control in (run,probe):control.configure(state="normal")
            if event=="error":
                status.configure(text="Обработка остановлена",fg="#fcac89")
                messagebox.showerror("MotionKit",val)
            else:
                bar.configure(value=6)
                if event=="ready":
                    status.configure(text="GEM-X готов к работе",fg=ACC)
                else:
                    result=val
                    status.configure(text="Готово. Сравнение с оригиналом в review.mp4",fg=ACC)
                    show.configure(state="normal")
        if running: app.after(150,poll)
    run=button(actions,"Обработать видео",start,True)
    probe=button(actions,"Проверить установку",lambda:start(True))
    show=button(actions,"Открыть результат",lambda:os.startfile(result))
    show.configure(state="disabled")
    run.pack(side="right",pady=(16,0))
    probe.pack(side="left",pady=(16,0))
    show.pack(side="left",padx=9,pady=(16,0))
    app.protocol("WM_DELETE_WINDOW",lambda:messagebox.showinfo("MotionKit","Идёт обработка. Дождитесь окончания текущего фрагмента.") if running else app.destroy())
    app.update_idletasks()
    app.minsize(app.winfo_reqwidth(),app.winfo_reqheight())
    return app


if __name__=="__main__":
    if sys.argv[1:] == ["--check"]:
        check(locate())
        ui = window()
        ui.withdraw()
        ui.destroy()
        print("MotionKit: GUI and GEM-X ready.")
    else:
        window(sys.argv[1] if len(sys.argv)>1 else None).mainloop()
