# 📘 DevOps Lecture Notes

My DevOps study notes. They are written in my self-hosted AFFiNE workspace
(*Programming & Classes → DevOps*) and mirrored here, one Markdown file per AFFiNE page.
The site is published at https://drasogo.github.io/Obsidian_DevOps/.

## Structure

```text
Index.md                    ← AFFiNE "DevOps" (roadmap + progress)
Basic_knowledge/            ← AFFiNE "Basic Knowledge" (KodeKloud DevOps Pre-Requisite Course)
├── index.md                ← section overview
├── introduction.md
├── linux-basics.md
├── networking-basics.md
├── applications-basics.md
├── source-control-management.md
├── web-server.md
├── database-basics.md
├── security.md
├── general-prerequisites.md
├── 2-tier-applications.md
└── lab-setup.md
asset/                      ← images, one folder per page
affine-map.json             ← AFFiNE doc id → file path
scripts/sync_from_affine.py ← AFFiNE → GitHub sync
scripts/gen_pages.py        ← builds the MkDocs site (CI)
```

New topics (Shell Script, Git, Docker, Kubernetes, …) get one folder each when they start.

## Sync

AFFiNE is the source of truth. To mirror it:

```bash
scripts/sync_from_affine.py --push
```

The script exports every page in `affine-map.json` through `affine-mcp-server` on the home server,
turns AFFiNE page links and images into relative links and files under `asset/`,
then commits and pushes. Pages marked `"private"` (the home-server runbook) are written locally but ignored by git.

To add a page: create it in AFFiNE, link it from its parent page, add its doc id and path to
`affine-map.json` (and to `nav` in `mkdocs.yml`), then run the sync.
