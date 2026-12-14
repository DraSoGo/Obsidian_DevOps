#!/usr/bin/env python3
"""Mirror the AFFiNE DevOps pages into this repository (AFFiNE is the source of truth).

For every page in affine-map.json:
  1. export it as Markdown through affine-mcp-server on Core-Server (ssh, scripts/affine/mcp)
  2. convert AFFiNE-only syntax for GitHub/MkDocs:
       - `[x](LinkedPage:<docId>)` -> relative link to the mapped file (plain text for private/placeholder pages)
       - `affine://blob/<key>`     -> file under asset/ (matched by SHA-256; new blobs are downloaded)
       - the page title becomes the `# H1`
  3. write it to its mapped path. Pages marked "private" are written locally but ignored by git.

Usage:
  scripts/sync_from_affine.py            # update files only
  scripts/sync_from_affine.py --commit   # also commit as DraSoGo
  scripts/sync_from_affine.py --push     # commit and push

Requires: ssh access to Core-Server, a saved AFFiNE session there
(`~/.local/bin/affine-mcp login`), and scripts/affine/{mcp,call.mjs} copied to ~/affine-devops/.
"""
import argparse, base64, hashlib, json, os, posixpath, re, subprocess, sys, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_agent = ["-o", f"IdentityAgent={os.environ['SSH_AUTH_SOCK']}"] if os.environ.get("SSH_AUTH_SOCK") else []
SSH = os.environ["AFFINE_SSH"].split() if os.environ.get("AFFINE_SSH") else ["ssh", *_agent, "-o", "BatchMode=yes", "Core-Server"]
REMOTE_MCP = os.environ.get("AFFINE_REMOTE_MCP", "~/affine-devops/mcp")
GIT_NAME, GIT_EMAIL = "DraSoGo", "drasogo@users.noreply.github.com"


def mcp(tool, args):
    r = subprocess.run(SSH + [f"{REMOTE_MCP} {tool} -"], input=json.dumps(args),
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{tool} {args.get('docId', '')} failed:\n{r.stdout[-800:]}\n{r.stderr[-800:]}")
    return json.loads(r.stdout)


def blob_key(path):
    return base64.urlsafe_b64encode(hashlib.sha256(path.read_bytes()).digest()).decode()


def split_code(text):
    return re.split(r"(^```.*?^```[ \t]*$)", text, flags=re.M | re.S)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", action="store_true")
    ap.add_argument("--push", action="store_true")
    opts = ap.parse_args()

    cfg = json.loads((ROOT / "affine-map.json").read_text())
    pages = {p["docId"]: p for p in cfg["pages"]}
    assets = {blob_key(p): p for p in (ROOT / "asset").rglob("*") if p.is_file()}

    for doc_id, page in pages.items():
        if page.get("placeholder"):
            continue
        out = mcp("export_doc_markdown", {"docId": doc_id, "includeFrontmatter": False})
        if out.get("lossy"):
            print(f"  note: {page['title']}: export is lossy: {out.get('warnings')}")
        here = posixpath.dirname(page["path"])

        def link(m):
            target = pages.get(m.group(2))
            if not target or target.get("private") or target.get("placeholder"):
                return f"*{target['title'] if target else m.group(1)}*"
            rel = posixpath.relpath(target["path"], here or ".")
            return f"[{target['title']}]({rel})"

        def image(m):
            alt, key = m.group(1), urllib.parse.unquote(m.group(2))
            path = assets.get(key)
            if path is None:  # new image added in AFFiNE: download it
                b = mcp("get_blob", {"key": key})
                data = base64.b64decode(b.get("content") or b.get("base64") or b.get("data"))
                ext = {"image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif",
                       "image/webp": ".webp", "image/svg+xml": ".svg"}.get(b.get("contentType") or b.get("mimeType"), ".bin")
                path = ROOT / "asset" / Path(page["path"]).stem / (re.sub(r"[^A-Za-z0-9_-]", "", key)[:16] + ext)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
                assets[key] = path
                print(f"  new image {path.relative_to(ROOT)}")
            rel = posixpath.relpath(path.relative_to(ROOT).as_posix(), here or ".")
            return f"![{alt}]({rel})"

        parts = split_code(out["markdown"])
        for i in range(0, len(parts), 2):
            parts[i] = re.sub(r"\[([^\]]*)\]\(LinkedPage:([^)\s]+)\)", link, parts[i])
            parts[i] = re.sub(r"!\[([^\]]*)\]\(affine://blob/([^)\s]+)\)", image, parts[i])
        body = "".join(parts).strip()
        dest = ROOT / page["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(f"# {page['title']}\n\n{body}\n", encoding="utf-8")
        print(f"synced {page['title']} -> {page['path']}")

    if opts.commit or opts.push:
        git = ["git", "-C", str(ROOT), "-c", f"user.name={GIT_NAME}", "-c", f"user.email={GIT_EMAIL}"]
        subprocess.run(git + ["add", "-A"], check=True)
        if subprocess.run(git + ["diff", "--cached", "--quiet"]).returncode == 0:
            print("no changes")
            return
        subprocess.run(git + ["commit", "-q", "-m", "docs: sync DevOps notes from AFFiNE"], check=True)
        if opts.push:
            subprocess.run(["git", "-C", str(ROOT), "push", "-q"], check=True)
            print("pushed")


if __name__ == "__main__":
    main()
