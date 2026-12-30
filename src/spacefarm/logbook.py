"""LogBook: appends dated entries to LOG.md (rule: log every step)."""
import sys
from datetime import datetime
from pathlib import Path


class LogBook:
    def __init__(self, path=None):
        self.path = Path(path or Path(__file__).resolve().parents[2] / "LOG.md")

    def add(self, action, result="OK", when=None):
        when = when or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        clean = lambda s: str(s).replace("|", "/").replace("\n", " ")
        with self.path.open("a", encoding="utf-8") as f:
            f.write(f"| {when} | {clean(action)} | {clean(result)} |\n")


if __name__ == "__main__":  # python logbook.py "what I did" "result"
    LogBook().add(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "OK")
