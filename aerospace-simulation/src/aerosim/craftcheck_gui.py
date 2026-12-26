"""Small desktop interface for the read-only craft inspector."""
from __future__ import annotations

from pathlib import Path
from queue import Empty, Queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from aerosim.craftcheck import DEFAULT_KSP, error_message, inspect_file, inspect_live, render


def main() -> None:
    window = tk.Tk()
    window.title("KSP 기체 점검")
    window.geometry("850x650")
    craft = tk.StringVar()
    ksp = tk.StringVar(value=str(DEFAULT_KSP))
    live = tk.BooleanVar(value=False)
    results: Queue = Queue()

    frame = ttk.Frame(window, padding=12)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(1, weight=1)
    ttk.Label(frame, text="기체 파일").grid(row=0, column=0, sticky="w", pady=4)
    ttk.Entry(frame, textvariable=craft).grid(row=0, column=1, sticky="ew", padx=6)

    def choose_craft() -> None:
        path = filedialog.askopenfilename(title="기체 파일 선택", filetypes=[("KSP craft", "*.craft"), ("모든 파일", "*")])
        if path:
            craft.set(path)

    def choose_ksp() -> None:
        path = filedialog.askdirectory(title="KSP 설치 폴더 선택")
        if path:
            ksp.set(path)

    ttk.Button(frame, text="파일 선택", command=choose_craft).grid(row=0, column=2)
    ttk.Label(frame, text="KSP 설치 폴더").grid(row=1, column=0, sticky="w", pady=4)
    ttk.Entry(frame, textvariable=ksp).grid(row=1, column=1, sticky="ew", padx=6)
    ttk.Button(frame, text="폴더 선택", command=choose_ksp).grid(row=1, column=2)
    ttk.Checkbutton(frame, text="현재 게임의 활성 기체도 kRPC로 점검 (게임과 서버가 켜져 있어야 함)", variable=live).grid(row=2, column=0, columnspan=3, sticky="w", pady=8)
    output = scrolledtext.ScrolledText(frame, wrap="word", font=("Menlo", 11))
    output.grid(row=4, column=0, columnspan=3, sticky="nsew", pady=(10, 0))
    frame.rowconfigure(4, weight=1)

    def update_output(text: str) -> None:
        output.delete("1.0", tk.END)
        output.insert(tk.END, text)

    def poll() -> None:
        try:
            text = results.get_nowait()
        except Empty:
            window.after(100, poll)
            return
        update_output(text)
        run_button.config(state="normal")

    def run() -> None:
        if not craft.get().strip():
            messagebox.showinfo("파일 선택", "먼저 점검할 .craft 파일을 선택해 주세요.")
            return
        craft_path, ksp_path, include_live = Path(craft.get()), Path(ksp.get()), live.get()
        run_button.config(state="disabled")
        update_output("점검 중입니다…")

        def worker() -> None:
            try:
                report = inspect_file(craft_path, ksp_path / "GameData/ModuleManager.ConfigCache")
                if include_live:
                    try:
                        report["live"] = inspect_live("127.0.0.1", 50000, 50001)
                    except Exception as error:
                        report["live_error"] = f"{type(error).__name__}: {error_message(error)}"
                results.put(render(report))
            except Exception as error:
                results.put(f"점검 실패: {type(error).__name__}: {error}")

        threading.Thread(target=worker, daemon=True).start()
        window.after(100, poll)

    run_button = ttk.Button(frame, text="점검 시작", command=run)
    run_button.grid(row=3, column=0, columnspan=3, sticky="w")
    window.mainloop()


if __name__ == "__main__":
    main()
