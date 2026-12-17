"""PostToolUse hook: remind Claude to keep CLAUDE.md current.

Reads the hook payload on stdin. When the tool call edited a file that
CLAUDE.md describes, prints JSON that adds a reminder to Claude's context.
Prints nothing otherwise. Never fails the tool call.
"""
import json
import os
import re
import sys

# Paths (relative to the repo root, forward slashes) that CLAUDE.md describes.
WATCHED = [
    re.compile(r"^\.github/workflows/[^/]+$"),
    re.compile(r"^\.github/dependabot\.yml$"),
    re.compile(r"^build\.sh$"),
    re.compile(r"^wrangler\.jsonc$"),
    re.compile(r"^hugo\.toml$"),
    re.compile(r"^\.gitmodules$"),
    re.compile(r"^themes/hugo-coder$"),
    re.compile(r"^layouts/"),
    re.compile(r"^assets/"),
]

# Shell commands that write files. Only these make a Bash call count as an edit.
SHELL_WRITE = re.compile(r"sed\s+-i|\btee\b|>\s*[\w./\"']|\bmv\b|\bcp\b|git\s+(?:mv|rm|checkout|restore)|submodule\s+update")


def rel(path, root):
    path = path.replace("\\", "/")
    root = root.replace("\\", "/").rstrip("/")
    if path.lower().startswith(root.lower() + "/"):
        path = path[len(root) + 1:]
    return path[2:] if path.startswith("./") else path


def watched(path):
    return any(p.search(path) for p in WATCHED)


def main():
    data = json.load(sys.stdin)
    root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    tool = data.get("tool_name", "")
    tool_input = data.get("tool_input") or {}

    hits = []
    if tool in ("Edit", "Write", "MultiEdit"):
        path = rel(tool_input.get("file_path", ""), root)
        if watched(path):
            hits.append(path)
    elif tool == "Bash":
        command = tool_input.get("command", "")
        if SHELL_WRITE.search(command):
            for p in ["hugo.toml", "build.sh", "wrangler.jsonc", ".gitmodules",
                      ".github/workflows/", ".github/dependabot.yml",
                      "layouts/", "assets/", "themes/hugo-coder"]:
                if p in command.replace("\\", "/"):
                    hits.append(p)

    if not hits:
        return
    message = (
        "You just changed " + ", ".join(sorted(set(hits))) + ", which CLAUDE.md describes. "
        "If this makes any statement in CLAUDE.md outdated (tool versions, languages, menus, "
        "theme overrides, deploy setup), update CLAUDE.md in the same change. "
        "If nothing in it is affected, carry on."
    )
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                             "additionalContext": message}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # a reminder is never worth breaking a tool call
