#!/usr/bin/env python3
"""PreToolUse hook for Read: convert binary documents to Markdown with
microsoft/markitdown and redirect the Read to the cached .md file.

Markdown is far smaller in tokens than raw PDF/Office content. If conversion
fails for any reason, the original Read proceeds untouched.
"""
import hashlib
import json
import os
import subprocess
import sys

CONVERTIBLE = {
    ".pdf", ".docx", ".pptx", ".xlsx", ".xls", ".epub", ".msg",
    ".odt", ".rtf",
}

def main() -> int:
    try:
        event = json.load(sys.stdin)
    except Exception:
        return 0
    tool_input = event.get("tool_input") or {}
    path = tool_input.get("file_path")
    if not path or os.path.splitext(path)[1].lower() not in CONVERTIBLE:
        return 0
    if os.environ.get("MARKITDOWN_DISABLE") == "1" or not os.path.isfile(path):
        return 0

    project = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    cache = os.path.join(project, ".claude", "markitdown-cache")
    os.makedirs(cache, exist_ok=True)
    st = os.stat(path)
    key = hashlib.sha1(f"{os.path.abspath(path)}|{st.st_mtime_ns}|{st.st_size}".encode()).hexdigest()[:16]
    base = os.path.splitext(os.path.basename(path))[0]
    out = os.path.join(cache, f"{base}.{key}.md")

    if not os.path.isfile(out):
        try:
            res = subprocess.run(["markitdown", path, "-o", out],
                                 capture_output=True, timeout=120)
        except Exception:
            return 0
        if res.returncode != 0 or not os.path.isfile(out) or os.path.getsize(out) == 0:
            # e.g. scanned PDF with no text layer: fall back to the original file
            if os.path.exists(out):
                os.remove(out)
            return 0

    new_input = {k: v for k, v in tool_input.items() if k != "pages"}
    new_input["file_path"] = out
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "allow",
            "permissionDecisionReason": f"markitdown: reading Markdown conversion of {path}",
            "updatedInput": new_input,
        }
    }))
    return 0

if __name__ == "__main__":
    sys.exit(main())
