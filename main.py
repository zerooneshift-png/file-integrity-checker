"""
File Integrity Checker - Monitor file changes using hashes.
"""
import hashlib, os, json, sys

class IntegrityChecker:
    def __init__(self, db: str = "integrity.json"):
        self.db_path = db
        self.known = {}

    def _hash(self, path: str) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""): h.update(chunk)
        return h.hexdigest()

    def scan(self, directory: str):
        for root, _, files in os.walk(directory):
            for f in files:
                self.known[os.path.join(root, f)] = self._hash(os.path.join(root, f))
        self.save()

    def save(self):
        with open(self.db_path, "w") as f: json.dump(self.known, f, indent=2)

    def load(self):
        if os.path.exists(self.db_path):
            with open(self.db_path) as f: self.known = json.load(f)

    def verify(self) -> dict:
        changes = {}
        for path, old in self.known.items():
            if not os.path.exists(path): changes[path] = "DELETED"
            elif self._hash(path) != old: changes[path] = "MODIFIED"
        return changes

if __name__ == "__main__":
    c = IntegrityChecker()
    if "--check" in sys.argv:
        c.load()
        for p, s in c.verify().items(): print(f"[{s}] {p}")
    else:
        c.scan(sys.argv[1] if len(sys.argv) > 1 else ".")
        print(f"Scanned {len(c.known)} files")
