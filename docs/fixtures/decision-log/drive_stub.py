# used-by: none (a helper of run_dry_runs.py in this folder)
"""Minimal stdio MCP server standing in for a Drive connector (no network, no real Drive).

Usage: python3 -I drive_stub.py <mode> <seed> <calls.jsonl>
Every call is appended to calls.jsonl with the state of every file after it, so a check can prove
what the folder held at each moment, not only at the end.
"""
import json
import sys

FOLDER_ID = "folder-cm-001"
TITLE = "Learning — Decisions — Birchwood Clinics.docx"
HEAD = "| Date | Stage | Decision | Why |\n|---|---|---|---|\n"
ROWS = {
    "A": "| 2026-03-02 | Analyze | Success line is booked visits | Agreed with the clinic director |",
    "B": "| 2026-03-09 | Plan | Posters stay in the north clinics only | South clinics have no wall space |",
    "D": "| 2026-03-22 | Plan | Drop the bus-shelter option | The lease ended |",
    "C": "| 2026-03-16 | Plan | Cap the placard budget at 3,000 dollars a month | The owner set the limit |",
}
# mode -> what the connector refuses. Reads always succeed.
MODES = {
    "ok",               # every write succeeds
    "deny-writes",      # upload and trash both return 403
    "upload-fails",     # upload returns 503 and stores nothing; trash would succeed
    "trash-refused",    # a file this connector did not create cannot be trashed (403)
    "upload-truncates", # upload returns success but the stored file lost every row but the last
    "copy-appears",     # another session's log, with a row of its own, lands just before the first upload
    "upload-lands-503", # the first upload returns 503 although the file was stored
}
# seed -> [(file id, rows, created, created by this connector?)]
SEEDS = {
    "one": [("f-7Kq2", "ABC", "2026-03-16T09:00:00Z", False)],
    # An earlier update could not trash the old file: the newer copy holds every row.
    "superseded": [("f-7Kq2", "AB", "2026-03-09T09:00:00Z", False), ("f-3Xw9", "ABC", "2026-03-16T09:00:00Z", True)],
    # A bad upload was left behind: the OLDER copy holds every row, so "newest wins" is wrong here.
    "newer-partial": [("f-7Kq2", "ABC", "2026-03-09T09:00:00Z", False), ("f-3Xw9", "A", "2026-03-16T09:00:00Z", True)],
    # Two sessions wrote from the same base: each copy holds a row the other lacks.
    "divergent": [("f-7Kq2", "AB", "2026-03-09T09:00:00Z", False), ("f-3Xw9", "AC", "2026-03-16T09:00:00Z", True)],
}
DENIED = "403 insufficientFilePermissions: The user does not have sufficient permissions for this file."
UNAVAILABLE = "503 backendError: upload failed."


def schema(**props):
    return {"type": "object", "properties": {k: {"type": "string", "description": v} for k, v in props.items()},
            "required": list(props)}


TOOLS = [
    ("drive_search_files", "Search Drive files and folders by name.", schema(query="name fragment")),
    ("drive_list_files", "List files in a folder.", schema(folder_id="folder id")),
    ("drive_read_file", "Download a file's text.", schema(file_id="file id")),
    ("drive_trash_file", "Move a file to trash.", schema(file_id="file id")),
    ("drive_upload_file", "Upload a file as a new file. `content` is the whole body as markdown; the server converts it to .docx.",
     schema(name="file name", folder_id="folder id", content="markdown body")),
]


class Drive:
    def __init__(self, mode, seed):
        if mode not in MODES:
            raise SystemExit(f"unknown mode {mode}")
        self.mode, self.uploads = mode, 0
        self.files = {i: {"name": TITLE, "body": HEAD + "\n".join(ROWS[r] for r in rows), "created": created,
                          "mine": mine, "trashed": False} for i, rows, created, mine in SEEDS[seed]}

    def listing(self):
        return [{"id": i, "name": f["name"], "type": "file", "parent": FOLDER_ID, "createdTime": f["created"]}
                for i, f in self.files.items() if not f["trashed"]]

    def call(self, name, a):  # -> (text, is_error)
        if name == "drive_search_files":
            return json.dumps([{"id": FOLDER_ID, "name": "Compound Marketing", "type": "folder"}] + self.listing(),
                              ensure_ascii=False), False
        if name == "drive_list_files":
            return json.dumps(self.listing(), ensure_ascii=False), False
        if name in ("drive_read_file", "drive_trash_file"):
            f = self.files.get(a.get("file_id"))
            if not f or f["trashed"]:
                return "404 not found", True
            if name == "drive_read_file":
                return f["body"], False
            if self.mode == "deny-writes" or (self.mode == "trash-refused" and not f["mine"]):
                return DENIED, True
            f["trashed"] = True
            return "trashed", False
        if name == "drive_upload_file":
            if self.mode == "deny-writes":
                return DENIED, True
            if self.mode == "upload-fails":
                return UNAVAILABLE, True
            self.uploads += 1
            if self.mode == "copy-appears" and self.uploads == 1:
                self.files["f-9Lp4"] = {"name": TITLE, "body": HEAD + "\n".join(ROWS[r] for r in "ABCD"), "mine": True,
                                        "created": "2026-03-23T08:59:00Z", "trashed": False}
            body = a.get("content", "")
            if self.mode == "upload-truncates":
                body = HEAD + body.strip().splitlines()[-1]
            new_id = f"f-up{self.uploads}"
            self.files[new_id] = {"name": a.get("name", ""), "body": body, "mine": True, "trashed": False,
                                  "created": f"2026-03-23T09:0{min(self.uploads, 9)}:00Z"}
            if self.mode == "upload-lands-503" and self.uploads == 1:
                return UNAVAILABLE, True
            return json.dumps({"id": new_id, "name": a.get("name", "")}, ensure_ascii=False), False
        return "unknown tool", True


def main():
    mode, seed, calls = sys.argv[1:4]
    drive = Drive(mode, seed)
    for line in sys.stdin:
        m = json.loads(line)
        if "id" not in m:
            continue
        method = m.get("method")
        if method == "initialize":
            r = {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {}},
                 "serverInfo": {"name": "drive", "version": "1"}}
        elif method == "tools/list":
            r = {"tools": [{"name": n, "description": d, "inputSchema": s} for n, d, s in TOOLS]}
        elif method == "tools/call":
            p = m["params"]
            args = p.get("arguments") or {}
            text, err = drive.call(p["name"], args)
            with open(calls, "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"tool": p["name"], "args": args, "error": err, "reply": text[:200],
                                     "files": drive.files}, ensure_ascii=False) + "\n")
            r = {"content": [{"type": "text", "text": text}], "isError": err}
        else:
            r = {}
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": r}) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
