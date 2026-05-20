import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import re

BG        = "#0d1117"
PANEL     = "#161b22"
ACCENT    = "#00d4aa"
ACCENT2   = "#ff6b6b"
TEXT      = "#e6edf3"
MUTED     = "#7d8590"
BORDER    = "#30363d"

class NetcheckApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NetCheck — Moniteur de Port")
        self.root.geometry("600x520")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self._build_ui()

    def _build_ui(self):
        #titre
        title_frame=tk.Frame(self.root, bg=BG)
        title_frame.pack(fill="x", padx=30, pady=(30, 0))

        tk.Label(title_frame, text="NET", font=("Courier New", 28, "bold"),fg=ACCENT, bg=BG).pack(side="left")
        tk.Label(title_frame, text="CHECK", font=("Courier New", 28, "bold"),fg=TEXT, bg=BG).pack(side="left")
        tk.Label(title_frame, text="  //  Moniteur de port réseau",font=("Courier New", 11), fg=MUTED, bg=BG).pack(side="left", pady=6)

        #separateur
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x", padx=30, pady=15)

        #champ port
        input_frame=tk.Frame(self.root, bg=PANEL, bd=0, highlightthickness=1,highlightbackground=BORDER)
        input_frame.pack(fill="x", padx=30, pady=(0, 15))

        tk.Label(input_frame, text="PORT", font=("Courier New", 9, "bold"),fg=ACCENT, bg=PANEL).pack(anchor="w", padx=15, pady=(12, 2))

        self.port_var=tk.StringVar()
        entry=tk.Entry(input_frame, textvariable=self.port_var,font=("Courier New", 20, "bold"),fg=TEXT, bg=PANEL, insertbackground=ACCENT,bd=0, highlightthickness=0)
        entry.pack(fill="x", padx=15, pady=(0, 12))
        entry.bind("<Return>", lambda e: self._start_capture())

        #bouton
        self.btn = tk.Button(self.root, text="▶  ANALYSER  (3s)",font=("Courier New", 12, "bold"),fg=BG, bg=ACCENT, activebackground="#00b894",activeforeground=BG, bd=0, cursor="hand2",command=self._start_capture, pady=12)
        self.btn.pack(fill="x", padx=30, pady=(0, 20))

        #zone de statut
        status_frame=tk.Frame(self.root, bg=PANEL, bd=0,highlightthickness=1, highlightbackground=BORDER)
        status_frame.pack(fill="x", padx=30, pady=(0, 15))

        tk.Label(status_frame, text="STATUT DU PORT",font=("Courier New", 9, "bold"), fg=MUTED, bg=PANEL).pack(anchor="w", padx=15, pady=(12, 2))

        self.status_label=tk.Label(status_frame, text="—",font=("Courier New", 13),fg=MUTED, bg=PANEL)
        self.status_label.pack(anchor="w", padx=15, pady=(0, 12))

        #zone de resultat
        result_frame=tk.Frame(self.root, bg=PANEL, bd=0,highlightthickness=1, highlightbackground=BORDER)
        result_frame.pack(fill="x", padx=30, pady=(0, 15))

        tk.Label(result_frame, text="PAQUETS CAPTURÉS",font=("Courier New", 9, "bold"), fg=MUTED, bg=PANEL).pack(anchor="w", padx=15, pady=(12, 2))

        self.packet_label=tk.Label(result_frame, text="—",font=("Courier New", 36, "bold"),fg=ACCENT, bg=PANEL)
        self.packet_label.pack(anchor="w", padx=15, pady=(0, 12))

        #barre de progression
        self.progress=ttk.Progressbar(self.root, mode="indeterminate",style="green.Horizontal.TProgressbar")
        style=ttk.Style()
        style.theme_use("default")
        style.configure("green.Horizontal.TProgressbar",troughcolor=PANEL, background=ACCENT, thickness=4)

    def _start_capture(self):
        port=self.port_var.get().strip()
        if not port.isdigit() or not (1<=int(port)<=65535):
            messagebox.showerror("Erreur","Veuillez entrer un numéro de port valide (1–65535)")
            return

        self.btn.config(state="disabled", text="⏳  CAPTURE EN COURS...")
        self.status_label.config(text="Analyse...", fg=MUTED)
        self.packet_label.config(text="...", fg=MUTED)
        self.progress.pack(fill="x", padx=30, pady=(0, 10))
        self.progress.start(10)

        thread=threading.Thread(target=self._run_capture, args=(int(port),))
        thread.daemon=True
        thread.start()

    def _run_capture(self, port):
        #verification etat du port
        try:
            ss_result=subprocess.run(
                ["ss", "-tuln"], capture_output=True, text=True)
            is_active=f":{port} " in ss_result.stdout
        except Exception:
            is_active=False

        #capture tcpdump
        try:
            result=subprocess.run(["timeout", "3", "tcpdump", "-i", "any", f"port {port}"],capture_output=True, text=True)
            output=result.stdout+result.stderr
        except Exception as e:
            self.root.after(0, self._show_error, str(e))
            return

        #extraction paquets
        packets=0
        match=re.search(r"(\d+) packets captured", output)
        if match:
            packets=int(match.group(1))

        self.root.after(0, self._show_result, port, is_active, packets)

    def _show_result(self, port, is_active, packets):
        self.progress.stop()
        self.progress.pack_forget()
        self.btn.config(state="normal", text="▶  ANALYSER  (3s)")

        if not is_active:
            self.status_label.config(text=f"● Port {port} — INACTIF", fg=ACCENT2)
            self.packet_label.config(text=str(packets), fg=MUTED)
        elif packets == 0:
            self.status_label.config(text=f"● Port {port} — POSSIBLEMENT FILTRE", fg="#f39c12")
            self.packet_label.config(text="0", fg="#f39c12")
        else:
            self.status_label.config(text=f"● Port {port} — ACTIF", fg=ACCENT)
            self.packet_label.config(text=str(packets), fg=ACCENT)

    def _show_error(self, msg):
        self.progress.stop()
        self.progress.pack_forget()
        self.btn.config(state="normal", text="▶  ANALYSER  (3s)")
        messagebox.showerror("Erreur", msg)

if __name__=="__main__":
    root=tk.Tk()
    app=NetcheckApp(root)
    root.mainloop()
