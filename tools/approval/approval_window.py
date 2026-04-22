import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from config.settings import settings
from utils.logger import get_logger
from utils.file_handler import read_json, write_json
from tools.outreach.gmail_sender import send_single_email

logger = get_logger(__name__)


def _load_pending_drafts() -> tuple[list[dict], list[int]]:
    data = read_json(settings.OUTREACH_FILE)
    all_drafts = data.get("drafts", [])
    pending = [(i, d) for i, d in enumerate(all_drafts) if not d.get("status")]
    indices = [i for i, _ in pending]
    drafts = [d for _, d in pending]
    return drafts, indices


def _save_draft_status(file_index: int, status: str, body: str = None):
    data = read_json(settings.OUTREACH_FILE)
    drafts = data.get("drafts", [])
    if file_index < len(drafts):
        drafts[file_index]["status"] = status
        if body:
            drafts[file_index]["body"] = body
    write_json(settings.OUTREACH_FILE, data)


class ApprovalWindow:
    def __init__(self):
        self.drafts, self.file_indices = _load_pending_drafts()
        self.current_index = 0

        if not self.drafts:
            self._show_no_drafts()
            return

        self._build_window()
        self._load_draft(0)

    def _show_no_drafts(self):
        root = tk.Tk()
        root.title("A2R Email Approval")
        root.geometry("400x200")
        root.configure(bg="#1a1a2e")
        tk.Label(
            root,
            text="No pending email drafts found.\nRun the pipeline first.",
            bg="#1a1a2e", fg="white",
            font=("Segoe UI", 12), justify="center"
        ).pack(expand=True)
        tk.Button(
            root, text="Close", command=root.destroy,
            bg="#e74c3c", fg="white",
            font=("Segoe UI", 10),
            relief="flat", padx=20, pady=8
        ).pack(pady=20)
        root.mainloop()

    def _build_window(self):
        self.root = tk.Tk()
        self.root.title("A2R Email Approval")
        self.root.geometry("620x700")
        self.root.configure(bg="#1a1a2e")
        self.root.resizable(False, False)

        # ── Header ──
        header = tk.Frame(self.root, bg="#1a1a2e", pady=16)
        header.pack(fill="x", padx=24)

        tk.Label(
            header, text="🚀 A2R Email Approval",
            bg="#1a1a2e", fg="white",
            font=("Segoe UI", 16, "bold")
        ).pack(side="left")

        self.counter_label = tk.Label(
            header, text="",
            bg="#1a1a2e", fg="#aaaaaa",
            font=("Segoe UI", 11)
        )
        self.counter_label.pack(side="right")

        # ── Card ──
        card = tk.Frame(self.root, bg="white", bd=0)
        card.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        info_frame = tk.Frame(card, bg="white", pady=16, padx=20)
        info_frame.pack(fill="x")

        self.company_label = tk.Label(
            info_frame, text="",
            bg="white", fg="#1a1a2e",
            font=("Segoe UI", 18, "bold"), anchor="w"
        )
        self.company_label.pack(fill="x")

        self.buyer_label = tk.Label(
            info_frame, text="",
            bg="white", fg="#555555",
            font=("Segoe UI", 11), anchor="w"
        )
        self.buyer_label.pack(fill="x")

        self.email_label = tk.Label(
            info_frame, text="",
            bg="white", fg="#0066cc",
            font=("Segoe UI", 10), anchor="w"
        )
        self.email_label.pack(fill="x")

        ttk.Separator(card, orient="horizontal").pack(fill="x", padx=20)

        subject_frame = tk.Frame(card, bg="white", padx=20, pady=12)
        subject_frame.pack(fill="x")

        tk.Label(
            subject_frame, text="SUBJECT",
            bg="white", fg="#999999",
            font=("Segoe UI", 8, "bold"), anchor="w"
        ).pack(fill="x")

        self.subject_label = tk.Label(
            subject_frame, text="",
            bg="white", fg="#1a1a2e",
            font=("Segoe UI", 11, "bold"),
            anchor="w", wraplength=560
        )
        self.subject_label.pack(fill="x")

        body_frame = tk.Frame(card, bg="white", padx=20, pady=4)
        body_frame.pack(fill="both", expand=True)

        tk.Label(
            body_frame, text="EMAIL BODY",
            bg="white", fg="#999999",
            font=("Segoe UI", 8, "bold"), anchor="w"
        ).pack(fill="x")

        self.body_text = scrolledtext.ScrolledText(
            body_frame,
            font=("Segoe UI", 11),
            wrap=tk.WORD, relief="flat",
            bg="#f8f9fa", fg="#1a1a2e",
            padx=12, pady=12, height=10
        )
        self.body_text.pack(fill="both", expand=True, pady=(4, 12))

        # ── Buttons ──
        btn_frame = tk.Frame(self.root, bg="#1a1a2e", pady=16)
        btn_frame.pack(fill="x", padx=24)

        self.reject_btn = tk.Button(
            btn_frame, text="❌  Reject",
            command=self._reject,
            bg="#e74c3c", fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat", padx=24, pady=12,
            cursor="hand2"
        )
        self.reject_btn.pack(side="left", padx=(0, 8))

        self.prev_btn = tk.Button(
            btn_frame, text="⬅  Previous",
            command=self._previous,
            bg="#2c3e50", fg="white",
            font=("Segoe UI", 11),
            relief="flat", padx=24, pady=12,
            cursor="hand2"
        )
        self.prev_btn.pack(side="left", padx=8)

        self.skip_btn = tk.Button(
            btn_frame, text="Skip",
            command=self._skip,
            bg="#2c3e50", fg="white",
            font=("Segoe UI", 11),
            relief="flat", padx=24, pady=12,
            cursor="hand2"
        )
        self.skip_btn.pack(side="right", padx=8)

        self.approve_btn = tk.Button(
            btn_frame, text="✅  Approve & Send",
            command=self._approve,
            bg="#27ae60", fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat", padx=24, pady=12,
            cursor="hand2"
        )
        self.approve_btn.pack(side="right")

    def _load_draft(self, index: int):
        if index >= len(self.drafts):
            self._show_complete()
            return

        self.current_index = index
        draft = self.drafts[index]

        self.counter_label.config(text=f"Email {index + 1} of {len(self.drafts)}")
        self.prev_btn.config(state="normal" if index > 0 else "disabled")
        self.approve_btn.config(text="✅  Approve & Send", state="normal")

        self.company_label.config(text=draft.get("company_name", ""))
        self.buyer_label.config(
            text=f"{draft.get('buyer_name', '')} — {draft.get('buyer_title', 'Decision Maker')}"
        )

        email = draft.get("buyer_email")
        if email:
            self.email_label.config(text=f"📧 {email}", fg="#0066cc")
        else:
            self.email_label.config(text="⚠️ No email address found", fg="#e74c3c")
            self.approve_btn.config(state="disabled")

        self.subject_label.config(text=draft.get("subject", ""))
        self.body_text.config(state="normal")
        self.body_text.delete("1.0", tk.END)
        self.body_text.insert("1.0", draft.get("body", ""))

    def _approve(self):
        draft = self.drafts[self.current_index]
        body = self.body_text.get("1.0", tk.END).strip()

        self.approve_btn.config(text="Sending...", state="disabled")
        self.root.update()

        success = send_single_email(
            to_email=draft["buyer_email"],
            to_name=draft["buyer_name"],
            subject=draft["subject"],
            body=body,
        )

        if success:
            _save_draft_status(self.file_indices[self.current_index], "approved", body)
            messagebox.showinfo(
                "✅ Sent",
                f"Email sent to {draft['buyer_name']} at {draft['company_name']}!"
            )
            self._next()
        else:
            messagebox.showerror("❌ Failed", "Could not send email. Check logs.")
            self.approve_btn.config(text="✅  Approve & Send", state="normal")

    def _reject(self):
        draft = self.drafts[self.current_index]
        if messagebox.askyesno(
            "Reject Email",
            f"Reject email to {draft['buyer_name']} at {draft['company_name']}?"
        ):
            _save_draft_status(self.file_indices[self.current_index], "rejected")
            self._next()

    def _skip(self):
        self._next()

    def _previous(self):
        if self.current_index > 0:
            self._load_draft(self.current_index - 1)

    def _next(self):
        self._load_draft(self.current_index + 1)

    def _show_complete(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.configure(bg="#1a1a2e")
        tk.Label(self.root, text="🎉", bg="#1a1a2e", fg="white",
                 font=("Segoe UI", 48)).pack(expand=True)
        tk.Label(self.root, text="All emails reviewed!",
                 bg="#1a1a2e", fg="white",
                 font=("Segoe UI", 18, "bold")).pack()
        tk.Label(self.root,
                 text="Check output/outreach_drafts.json for results.",
                 bg="#1a1a2e", fg="#aaaaaa",
                 font=("Segoe UI", 10)).pack(pady=8)
        tk.Button(self.root, text="Close",
                  command=self.root.destroy,
                  bg="#27ae60", fg="white",
                  font=("Segoe UI", 11, "bold"),
                  relief="flat", padx=24, pady=10).pack(pady=20)

    def run(self):
        if hasattr(self, "root"):
            self.root.mainloop()


if __name__ == "__main__":
    app = ApprovalWindow()
    app.run()