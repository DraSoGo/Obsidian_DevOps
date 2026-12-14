# Source Control Management (SCM)

> [!NOTE]
> Git tracks changes to code and configuration so a team can version, share and merge its work. Locally you stage and commit; remotes such as GitHub or GitLab hold the shared history you push to and pull from.

## Git

### Why Git
- Records what changed, when and by whom.
- Lets several people work on the same project without overwriting each other.
- Creates named snapshots (commits) at important milestones.
- Useful for code, config files, playbooks and docs, not only for developers.

### Core concepts

| **State** | **Meaning** |
| --- | --- |
| Working directory | Your files as you edit them |
| `.git` directory | Repository metadata and history, created by `git init` |
| Staging area (index) | Changes selected with `git add` for the next commit |
| Commit | Snapshot of the staged changes, recorded by `git commit` |
- Git never versions on save: you create versions explicitly with `git add` \+ `git commit`.
- Stage only the changes that belong together to keep history focused.

### Install and verify

``` bash
sudo yum install -y git        # RHEL/CentOS; sudo apt install git on Debian/Ubuntu
git --version
```

Other systems: [https://git-scm.com/downloads](https://git-scm.com/downloads)

### Local workflow

``` bash
git init                       # creates .git/ in the project directory
git status                     # untracked, staged and modified files
git add LICENSE README.md main.py requirements.txt
git add .                      # or stage everything not excluded by .gitignore
git status
git commit -m "Initial commit"
```

Exclude personal or generated files (for example `notes.txt`, `node_modules/`, `.venv/`) with a `.gitignore` file:

``` text
notes.txt
node_modules/
.venv/
__pycache__/
```

### How `git add` behaves

| **Situation** | **Effect of** **`git add <file>`** |
| --- | --- |
| Untracked file | Starts tracking it and stages it |
| Tracked, modified file | Stages the current changes for the next commit |
| Only part of a file | `git add -p` lets you pick hunks interactively |

``` bash
git rm --cached <file>         # unstage a new file (keeps it on disk)
git restore <file>             # discard unstaged changes in the working directory
```

> [!NOTE]
> `git restore <file>` throws away uncommitted edits to that file; they cannot be recovered.

### Commit messages

Write messages that say what changed and why. Small, focused commits are easier to review and revert.

### Quick reference

| **Command** | **Purpose** |
| --- | --- |
| `git init` | Initialize a local repository |
| `git status` | Show untracked, staged and modified files |
| `git add <file>` | Stage changes for the next commit |
| `git commit -m "msg"` | Record staged changes as a commit |
| `git clone <url>` | Copy a remote repository locally |
| `git push` | Send commits to a remote |
| `git pull` | Fetch and merge changes from a remote |

## Git Remote Repositories

### Local vs remote
- Each developer works in their own local repository.
- A remote repository is the shared, central copy: the single source of truth everyone pushes to and pulls from.
- Git is the tool; GitHub, GitLab and Bitbucket are hosting services that add web UIs, access control, pull requests and CI/CD integrations.

| **Hosting option** | **Best for** | **Example** |
| --- | --- | --- |
| Public hosted service | Quick setup, collaboration, integrations | GitHub, GitLab, Bitbucket |
| Self-hosted Git server | Full control, internal-only access | `git daemon`, SSH, smart HTTP(S) |
| Private GitLab instance | Team collaboration inside a private network | `gitlab.example.com` |

### Push an existing project to a new remote
1. Commit locally.
1. Create an empty repository on the hosting service (for example `https://github.com/new`) and copy its URL.
1. Add the remote and push.

``` bash
echo "# my-application" >> README.md
git init
git add README.md
git commit -m "first commit"

git remote add origin https://github.com/USER/my-application.git
git push -u origin main        # -u sets the upstream for this branch
```
- A remote name is just an alias. `origin` is the convention; you can add more (`github`, `gitlab`, `upstream`).
- Many hosts now default to `main` instead of `master`; use your actual branch name.

### Clone

``` bash
git clone https://github.com/USER/my-application.git
git remote -v                  # origin is configured automatically
```

### Daily sync

``` bash
git add main.py
git commit -m "Update main.py with feature X"
git push origin main
git pull origin main           # fetch + merge (or rebase if configured)
```

### Merging and conflicts
- Changes to different files, or different parts of the same file, merge automatically.
- If two commits change the same lines, Git reports a merge conflict and inserts conflict markers in the file.
- Resolve by editing the file, then `git add` it and `git commit`. After pushing, teammates pull the merged history.

``` text
<<<<<<< HEAD
your version
=======
their version
>>>>>>> origin/main
```

### Quick reference

| **Action** | **Command** | **Notes** |
| --- | --- | --- |
| Add remote | `git remote add <name> <url>` | `origin` by convention |
| Show remotes | `git remote -v` | Fetch and push URLs |
| Clone | `git clone <url>` | Sets `origin` automatically |
| Push | `git push <remote> <branch>` | Use `-u` once to set upstream |
| Pull | `git pull <remote> <branch>` | Fetch + merge (or rebase) |

## Sources
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Source-Control-Management-SCM/Git](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Source-Control-Management-SCM/Git)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Source-Control-Management-SCM/Git-Remote-Repositories](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Source-Control-Management-SCM/Git-Remote-Repositories)
- [Git documentation](https://git-scm.com/doc)
- [git remote](https://git-scm.com/docs/git-remote), [git push](https://git-scm.com/docs/git-push)
- Practice: [Learn Git Branching](https://learngitbranching.js.org/)
