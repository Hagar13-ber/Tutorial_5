"""A lock for Sam's rule: never edit tests/test_shipping.py (the carrier's contract numbers).

Copilot runs this script before each file edit or shell command and sends the
tool call as JSON on stdin. The script prints a "deny" decision to block the
call, or prints nothing to let it run. Standard library only.
"""
import json
import re
import sys

PROTECTED = "tests/test_shipping.py"

# Signs that a shell command writes to, moves or deletes a file.
WRITE_SIGNS = re.compile(
    r">(?!&)"                                   # > file, >> file (but not 2>&1)
    r"|\btee\b|\bsed\b[^|;&]*\s-i|\bperl\b[^|;&]*\s-i"
    r"|\b(rm|mv|cp|truncate|dd|touch|ln|chmod|unlink)\b"
    r"|\bgit\s+(checkout|restore|rm|mv|apply|stash)\b"
    r"|\bopen\(|\.write|write_text"            # Python one-liners
    r"|Set-Content|Add-Content|Out-File|Remove-Item|Move-Item|Copy-Item|New-Item",
    re.IGNORECASE,
)
# apply_patch sends a patch as plain text, with lines such as "*** Update File: tests/test_shipping.py".
PATCH_FILE = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.MULTILINE)


def is_protected(path):
    return path.strip().replace("\\", "/").endswith(PROTECTED)


def changes_contract(tool, args):
    if tool in ("view", "grep", "glob"):              # reading is fine
        return False
    if isinstance(args, str):                          # apply_patch
        return any(is_protected(p) for p in PATCH_FILE.findall(args))
    path = str(args.get("path") or args.get("file_path") or "")
    if path:                                           # edit, create
        return is_protected(path) and args.get("command") != "view"
    command = str(args.get("command") or args.get("input") or "")   # bash, powershell
    return PROTECTED.split("/")[-1] in command and bool(WRITE_SIGNS.search(command))


call = json.load(sys.stdin)
tool = call.get("toolName", call.get("tool_name", ""))
args = call.get("toolArgs", call.get("tool_input", {}))
if isinstance(args, str):                              # the arguments can arrive as a JSON string
    try:
        args = json.loads(args)
    except ValueError:
        pass                                           # not JSON: a patch, keep the text

if changes_contract(tool, args):
    print(json.dumps({
        "permissionDecision": "deny",
        "permissionDecisionReason": (
            "Blocked by the repository hook: tests/test_shipping.py holds the carrier's "
            "contract numbers and must not change. Put new tests in a new file in tests/."
        ),
    }))
