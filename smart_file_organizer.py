"""
Smart File Organizer System
----------------------------
Aim: To automatically organize files into folders based on type and content.

Author: Brainovison Solutions India Pvt Ltd - Automation Project
Tech stack: Python 3, Tkinter (GUI), os/shutil (file operations), json (undo log)

How it works:
1. User selects a target folder (e.g. Downloads).
2. The app scans every file in that folder (not sub-folders).
3. Each file is matched against a category map based on its extension.
4. Matching files are moved into neatly named sub-folders
   (Images, Documents, Videos, Audio, Archives, Code, Installers, Others).
5. Every move is recorded in a JSON log so the whole operation can be
   undone with a single click if something goes wrong.
"""

import threading

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from organizer_core import organize_folder, undo_last_organize

# ---------------------------------------------------------------------------
# GUI (Tkinter)
# ---------------------------------------------------------------------------
class FileOrganizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart File Organizer System")
        self.root.geometry("560x460")
        self.root.resizable(False, False)

        self.target_folder = tk.StringVar()

        self._build_widgets()

    def _build_widgets(self):
        pad = {"padx": 12, "pady": 6}

        title = tk.Label(self.root, text="📁 Smart File Organizer System",
                          font=("Segoe UI", 16, "bold"))
        title.pack(pady=(16, 4))

        subtitle = tk.Label(self.root,
                             text="Automatically sort files into folders by type",
                             font=("Segoe UI", 10))
        subtitle.pack(pady=(0, 12))

        # Folder selection row
        frame = tk.Frame(self.root)
        frame.pack(fill="x", **pad)
        tk.Entry(frame, textvariable=self.target_folder, width=48).pack(side="left", padx=(0, 8))
        tk.Button(frame, text="Browse...", command=self.browse_folder).pack(side="left")

        # Buttons row
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(fill="x", **pad)
        self.organize_btn = tk.Button(btn_frame, text="Organize Files", bg="#4CAF50", fg="white",
                                       font=("Segoe UI", 11, "bold"), command=self.start_organize)
        self.organize_btn.pack(side="left", padx=(0, 8))
        self.undo_btn = tk.Button(btn_frame, text="Undo Last Action", command=self.undo_action)
        self.undo_btn.pack(side="left")

        # Progress bar
        self.progress = ttk.Progressbar(self.root, orient="horizontal", length=520, mode="determinate")
        self.progress.pack(pady=(10, 4))
        self.progress_label = tk.Label(self.root, text="", font=("Segoe UI", 9))
        self.progress_label.pack()

        # Log / summary box
        log_frame = tk.Frame(self.root)
        log_frame.pack(fill="both", expand=True, **pad)
        self.log_box = tk.Text(log_frame, height=14, width=64, state="disabled",
                                bg="#f7f7f7", font=("Consolas", 9))
        self.log_box.pack()

    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.target_folder.set(folder)

    def log(self, message):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def start_organize(self):
        folder = self.target_folder.get().strip()
        if not folder:
            messagebox.showwarning("No folder selected", "Please choose a folder first.")
            return

        self.organize_btn.config(state="disabled")
        self.undo_btn.config(state="disabled")
        self.progress["value"] = 0
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

        thread = threading.Thread(target=self._run_organize, args=(folder,), daemon=True)
        thread.start()

    def _run_organize(self, folder):
        try:
            def progress_cb(idx, total, filename):
                self.progress["maximum"] = total
                self.progress["value"] = idx
                self.progress_label.config(text=f"Processing {idx}/{total}: {filename}")
                self.log(f"Moved: {filename}")

            summary, total = organize_folder(folder, progress_callback=progress_cb)

            if total == 0:
                self.log("No files found to organize (folder may already be sorted).")
            else:
                self.log("\n--- Summary ---")
                for category, count in summary.items():
                    if count > 0:
                        self.log(f"{category}: {count} file(s)")
                self.log(f"\nTotal files organized: {total}")
                messagebox.showinfo("Done", f"Organized {total} files successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            self.organize_btn.config(state="normal")
            self.undo_btn.config(state="normal")
            self.progress_label.config(text="")

    def undo_action(self):
        folder = self.target_folder.get().strip()
        if not folder:
            messagebox.showwarning("No folder selected", "Please choose a folder first.")
            return
        try:
            restored = undo_last_organize(folder)
            self.log(f"\nUndo complete: {restored} file(s) restored to original location.")
            messagebox.showinfo("Undo Complete", f"Restored {restored} file(s).")
        except FileNotFoundError as e:
            messagebox.showinfo("Nothing to undo", str(e))
        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = FileOrganizerApp(root)
    root.mainloop()
