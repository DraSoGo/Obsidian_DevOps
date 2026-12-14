# Linux Basics

> [!NOTE]
> A practical Linux reference for DevOps work: the shell, files, editors, users and permissions, packages, and systemd services. Learn the model, not every command.

## Working your way through the CLI

### Why Linux matters for DevOps

Most DevOps tooling is built around Linux: Docker started as Linux-only, Ansible needs a Linux control node even when it manages Windows, and the Kubernetes control plane runs only on Linux. The KodeKloud course uses CentOS (the free rebuild of RHEL), so the skills transfer to Red Hat systems and to certifications such as Linux Essentials or LFCS.

> [!NOTE]
> The course labs give a live terminal plus a quiz portal (multiple-choice and task-based questions, one-hour sessions). Use them to practise every command below before building your own VM lab.

### Kernel and distributions

Linux is the kernel that manages CPU, memory, disks, networks, processes, and devices. A distribution combines the kernel with system tools, a package manager, repositories, and default configuration. Common server distributions include Ubuntu Server, Debian, Rocky Linux, and AlmaLinux.

``` shellscript
uname -r              # Kernel version
uname -a              # Kernel and system details
```

To identify the distribution, see *More Linux Commands → Identify the operating system*.

### Terminal, shell, and prompt

A terminal displays a command-line session. A shell runs inside it and interprets commands. Servers rarely have a GUI, so the shell is the main interface.

| **Shell** | **Notes** |
| --- | --- |
| `sh` | Bourne shell; portable Unix shell interface, limited features |
| `csh` / `tcsh` | C shell family |
| `bash` | Bourne Again Shell; common default on Linux servers; arithmetic, conditionals, arrays |
| `zsh` | Interactive shell with extensive customization |
| `fish` | User-friendly interactive shell; not POSIX-compatible |

``` shellscript
echo "$SHELL"            # Login shell
ps -p $$ -o comm=        # Shell used by this session
bash --version
```

A prompt such as `drasogo@server:~$` shows the user, host, current directory, and privilege level. `$` usually means a normal user; `#` means root.

### Filesystem layout

Linux uses one directory tree rooted at `/`.

| **Path** | **Purpose** |
| --- | --- |
| `/etc` | System and service configuration |
| `/home` | Normal users' home directories |
| `/root` | Root user's home directory |
| `/srv` | Data served by applications |
| `/var` | Logs, caches, databases, and changing application data |
| `/var/log` | System and application logs |
| `/mnt` | Administrator-managed mounts |
| `/media` | Removable media |
| `/tmp` | Temporary files |
| `/proc`, `/sys` | Runtime kernel and device information |

Paths beginning with `/` are absolute. Relative paths start from the current directory. `.` means the current directory, `..` its parent, and `~` the user's home.

### Navigate and inspect

``` shellscript
pwd                         # Current directory
ls                          # Directory contents
ls -lah                     # Details, sizes, and hidden files
tree /home/thor/test_dir    # Directory structure as a tree
cd /srv/docker/apps         # Absolute path
cd ..                       # Parent directory
cd ~                        # Home directory
```

Names beginning with `.` are hidden. Use `ls -a` to display them.

### Create, copy, move, and remove

``` shellscript
touch notes.txt                       # Empty file
mkdir -p project/config/nginx         # Create the whole tree if missing
cp source.txt destination.txt
cp -r source-dir/ destination-dir/    # -r / -R copies directories recursively
mv old-name.txt new-name.txt          # Move or rename
rm file.txt
rm -r directory/
```

Write a few lines into a file without an editor; finish input with `Ctrl+D`:

``` shellscript
cat > new_file.txt
This is some sample content.
```

> [!NOTE]
> `rm` does not use a recycle bin. Check the resolved path before using `rm -r` or `rm -rf`.

### Read files

``` shellscript
cat file.txt               # Small files
less file.txt              # Browse large files; press q to quit
head -n 20 file.txt
tail -n 20 file.txt
tail -f /var/log/syslog    # Follow appended lines
```

### Redirection and pipes

Processes use standard input (`stdin`), standard output (`stdout`), and standard error (`stderr`).

``` shellscript
command > output.txt       # Replace file with stdout
command >> output.txt      # Append stdout
command 2> errors.txt      # Redirect stderr
command > all.txt 2>&1     # Combine stdout and stderr
command 2>/dev/null        # Discard errors
ps aux | grep nginx        # Pipe output into another command
```

### Search and command lookup

``` shellscript
find /etc -type f -name '*.conf'
find /var/log -type f -mtime -1
grep -n 'error' app.log
grep -Rni 'listen' /etc/nginx
type cd                    # Builtin, alias, or executable
command -v nginx           # Executable used by the shell
whereis nginx              # Binary and manual locations
```

### Chaining and exit status

``` shellscript
command1 && command2       # Continue only after success
command1 || command2       # Run command2 after failure
command1 ; command2        # Run both, in sequence
echo "$?"                  # Previous exit status
```

Exit status `0` means success; a non-zero value indicates an error. Example: `cd new_directory; mkdir www; pwd`.

### Variables, quoting, and expansion

``` shellscript
NAME="server"
echo "$NAME"
env
export APP_ENV=production
TODAY=$(date +%F)
```
- `echo` prints text or, with `$`, the value of a variable.
- Double quotes expand variables: `"Hello $USER"`
- Single quotes preserve literal text: `'Hello $USER'`
- Wildcards match filenames: `*.log`, `file?.txt`, `[abc]*`
- `$PATH` lists directories searched for commands

Shell configuration commonly lives in `~/.bashrc` or `~/.zshrc`.

``` shellscript
alias ll='ls -lah'

mkcd() {
  mkdir -p "$1" && cd "$1"
}

source ~/.bashrc
```

### History and help

``` shellscript
history
history | grep docker
man rsync
rsync --help
```

Use `Ctrl+R` to search command history and `!!` to repeat the previous command.

## VI Editor

### Why vi

`cat` and redirection are fine for a few lines, but configuration files on remote servers need a real editor. `vi` (usually `vim` today) is installed on almost every Linux system, so it is the editor you can always count on over SSH.

``` shellscript
vi index.html
```

### Modes
- **Normal (command) mode**: the default when a file opens. Move, copy, paste, delete, search; you cannot type text.
- **Insert mode**: press `i` to type text; press `Esc` to return to Normal mode.
- **Command-line mode**: press `:` in Normal mode to save, quit, or jump to a line.

### Essential keys

| **Action** | **Keys** |
| --- | --- |
| Move left / down / up / right | `h` / `j` / `k` / `l` or arrow keys |
| Scroll up / down half a page | `Ctrl+U` / `Ctrl+D` |
| Top / bottom of file | `gg` / `G` |
| Go to line 42 | `:42` |
| Delete character | `x` |
| Delete line | `dd` |
| Copy (yank) / paste line | `yy` / `p` |
| Undo / redo | `u` / `Ctrl+R` |
| Search | `/pattern`, then `n` (next) / `N` (previous) |
| Save (optionally as a new name) | `:w` or `:w filename` |
| Quit | `:q` |
| Save and quit | `:wq` or `ZZ` |
| Quit without saving | `:q!` |

### Nano

A simpler alternative when vi is not required:

``` shellscript
nano file.txt
sudo nano /etc/fstab
```
- `Ctrl+O`, `Enter`: save
- `Ctrl+X`: exit
- `Ctrl+W`: search

## More Linux Commands

### Users and privilege

``` shellscript
whoami                     # Current user name
id                         # UID, GID, and group memberships
groups
su aparna                  # Switch to another user (asks for that user's password)
ssh aparna@hostname        # Log in remotely as a different user
sudo command               # Run one command as root
sudo -i                    # Root shell; exit when finished
```

`root` has unrestricted access, so production systems usually block direct root login and give admins `sudo` instead. A normal user gets `Permission denied` on `ls /root`; `sudo ls /root` succeeds for a user with sudo rights. Use `sudo` only where administrative access is required.

### Permission model

`ls -l` displays permissions for the owner, group, and others. Permissions use `r` (read), `w` (write), and `x` (execute). Numeric values are `r=4`, `w=2`, and `x=1`.

| **Mode** | **Meaning** |
| --- | --- |
| `644` | Owner reads/writes; everyone else reads |
| `600` | Owner reads/writes; no other access |
| `755` | Owner writes; everyone can read/execute |
| `700` | Owner only |

``` shellscript
chmod 755 deploy.sh
chmod u+x deploy.sh
chown user:group file
sudo chown -R drasogo:drasogo /srv/app
chgrp devops file
```

> [!NOTE]
> Avoid `chmod 777`; it grants write access to every local user.

### Download files

``` shellscript
curl -O http://www.some-site.com/some-file.txt    # Save under the remote file name
wget http://www.some-site.com/some-file.txt
```

Useful for fetching RPM packages, binaries, or images that are not in a repository.

### Identify the operating system

Release file names differ per distribution, so use a wildcard:

``` shellscript
ls /etc/*release*          # e.g. centos-release, os-release, redhat-release
cat /etc/*release*         # All release details
cat /etc/os-release        # Standard NAME, VERSION, ID, ID_LIKE fields
```

### Processes and jobs

``` shellscript
ps aux
pgrep -a nginx
top
htop
kill PID                   # SIGTERM: request a clean shutdown
kill -9 PID                # SIGKILL: immediate termination
pkill process-name
```

> [!NOTE]
> Use SIGKILL (`kill -9`) only when a process ignores normal termination, because it cannot clean up resources.

``` shellscript
long-command &             # Start in background
jobs
fg %1
bg %1
nohup command > app.log 2>&1 &
```

`Ctrl+C` interrupts a foreground process. `Ctrl+Z` suspends it.

### System resources

Disks and filesystems:

``` shellscript
lsblk -f
df -h
du -sh directory/
du -h --max-depth=1 /var | sort -h
mount
mountpoint /mnt/data
```

Memory, CPU, and host:

``` shellscript
free -h
lscpu
uptime
hostnamectl
date
timedatectl
```

## Package Management

### Why package managers

Web servers, databases, and DevOps tools are installed as packages. A package manager downloads software from repositories, resolves dependencies, upgrades it, and records what is installed.

| **Family** | **Low-level tool and format** | **High-level tool** |
| --- | --- | --- |
| RHEL, CentOS Stream, Rocky Linux, AlmaLinux, Fedora | `rpm`, `.rpm` | `dnf` (`yum` on older releases, kept as a compatibility command) |
| Ubuntu, Debian | `dpkg`, `.deb` | `apt` |

### RPM

RPM (Red Hat Package Manager) works with individual `.rpm` files and the local package database, but it does not resolve dependencies from repositories. Installing Ansible with `rpm -i` alone, for example, fails if Python libraries are missing.

``` shellscript
sudo rpm -i package.rpm          # Install an RPM file
sudo rpm -U package.rpm          # Install or upgrade an RPM file
sudo rpm -e package-name         # Remove an installed package
rpm -q package-name              # Query an installed package
rpm -qi package-name             # Display package information
rpm -ql package-name             # List files installed by a package
rpm -qf /path/to/file            # Find the package that owns a file
```

### DNF and YUM

DNF is the standard high-level package manager on current Red Hat-based systems. It downloads packages from configured repositories and installs dependencies in the correct order.

``` shellscript
sudo dnf check-update             # Check for available updates
sudo dnf upgrade                  # Upgrade installed packages
sudo dnf install ansible          # Install a package and dependencies
sudo dnf remove ansible           # Remove a package
dnf search ansible                # Search enabled repositories
dnf info ansible                  # Show package information
dnf list installed                # List installed packages
sudo dnf autoremove               # Remove unused dependencies
sudo dnf clean all                # Clear cached repository data
```

`yum` accepts the same core subcommands (`install`, `remove`, `search`, `update`). Prefer DNF/YUM over `rpm -i` for normal installation because the package manager handles repositories, dependencies, upgrades, and package history.

### Repositories and versions

Repositories are collections of packages on a local or remote server. On RHEL-family systems each repository is defined by a `.repo` file in `/etc/yum.repos.d/` that points to its URL.

``` shellscript
yum repolist                          # Enabled repositories (base, extras, epel, mysql, ...)
ls /etc/yum.repos.d/                  # Repository definition files
yum list ansible                      # Installed/available version and source repo
yum --showduplicates list ansible     # Every available version
sudo yum install ansible-2.4.2.0      # Install a specific version
```

Default repositories often ship older versions (for example Ansible 2.4 while 2.9 exists). Follow the software's documentation to add a newer repository, such as EPEL:

``` shellscript
sudo yum install https://dl.fedoraproject.org/pub/epel/epel-release-latest-7.noarch.rpm
```

### Ubuntu and Debian

``` shellscript
sudo apt update
apt list --upgradable
sudo apt upgrade
sudo apt install package-name
sudo apt remove package-name
sudo apt autoremove
dpkg -l | grep package-name
sudo dpkg -i package.deb
sudo apt -f install
```

## Services

Services are background programs such as web servers, databases, and the Docker daemon. Systemd starts and supervises them: it starts them at boot in the right order, handles dependencies, and restarts them after a crash. It also manages timers, mounts, sockets, devices, and other unit types. Installing a package such as Apache usually registers a service (`httpd`) automatically.

The legacy `service httpd start` still works on many systems, but `systemctl` is the modern interface.

### Unit file locations

| **Path** | **Purpose** |
| --- | --- |
| `/usr/lib/systemd/system/` | Vendor units on RHEL-based distributions |
| `/lib/systemd/system/` | Vendor units on Debian-based distributions |
| `/etc/systemd/system/` | Administrator-created units and local overrides |
| `~/.config/systemd/user/` | Units for one user |

Do not edit vendor files directly because package upgrades can replace them. Create custom units under `/etc/systemd/system/` or use an override:

``` shellscript
sudo systemctl edit nginx.service
systemctl cat nginx.service
systemctl show nginx.service
```

### Anatomy of a service unit

A `.service` file describes what to run, when to run it, which user owns the process, and how systemd reacts when it exits. It normally has three sections:

``` ini
[Unit]
Description=Short description of the service
Documentation=https://example.com/docs
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=appuser
Group=appuser
WorkingDirectory=/opt/my-app
EnvironmentFile=-/etc/my-app/my-app.env
ExecStartPre=/opt/my-app/configure-db.sh
ExecStart=/usr/bin/python3 /opt/my-app/my_app.py
ExecStartPost=/opt/my-app/report-startup.sh
ExecReload=/bin/kill -HUP $MAINPID
Restart=on-failure
RestartSec=5s

[Install]
WantedBy=multi-user.target
```

#### `[Unit]`: description and ordering

| **Directive** | **Purpose** |
| --- | --- |
| `Description=` | Human-readable name shown by `systemctl status` |
| `Documentation=` | Documentation URL or manual page |
| `After=` | Start this unit after the listed units; it does not create a dependency |
| `Before=` | Start this unit before the listed units |
| `Wants=` | Add a weak dependency; this unit can still start if the dependency fails |
| `Requires=` | Add a strong dependency; stopping or failing a required unit affects this unit |
| `BindsTo=` | Tie this unit's active state more closely to another unit |

Ordering and dependency are separate concepts. A service that needs the network commonly uses both `Wants=network-online.target` and `After=network-online.target`.

#### `[Service]`: process configuration

| **Directive** | **Purpose** |
| --- | --- |
| `Type=simple` | `ExecStart` is the main foreground process; suitable for many applications |
| `Type=exec` | Like `simple`, but startup succeeds only after systemd executes the binary |
| `Type=oneshot` | Run a task and wait for it to finish |
| `Type=forking` | The program forks into the background and usually needs `PIDFile=` |
| `Type=notify` | The program signals systemd when startup finishes |
| `User=` / `Group=` | Run the process with limited privileges |
| `WorkingDirectory=` | Set the process working directory |
| `Environment=` | Define one or more environment variables |
| `EnvironmentFile=` | Read variables from a file; a leading `-` makes the file optional |
| `ExecStartPre=` | Run a command before the main process |
| `ExecStart=` | Start the main service process |
| `ExecStartPost=` | Run a command after systemd considers the service started |
| `ExecReload=` | Define how `systemctl reload` signals the application |
| `Restart=` | Choose whether systemd restarts an exited process |
| `RestartSec=` | Wait before restarting |

Each `Exec...` value must begin with an executable path. Systemd does not interpret shell operators such as pipes, redirects, or `&&` unless you explicitly call a shell. Prefer a separate script when a command needs shell logic.

Keep the application in the foreground. Do not add `&`, use `nohup`, or make a `Type=simple` application daemonize itself; systemd needs to track the main process.

#### `[Install]`: enablement

`WantedBy=multi-user.target` tells systemd where to link the unit when you enable it, so it starts when the system reaches the normal multi-user boot target. Enabling configures automatic startup; it does not start the service in the current session unless you add `--now`.

``` shellscript
sudo systemctl enable my-app.service
sudo systemctl enable --now my-app.service
sudo systemctl disable --now my-app.service
```

### Build a Python application service

Assume the application is `/opt/my-app/my_app.py` (a small Flask app) and listens on `127.0.0.1:5000`. Running `/usr/bin/python3 /opt/my-app/my_app.py` by hand works, but a service removes the need to remember paths and adds start at boot and restart on crash.

#### Prepare the application account and files

``` shellscript
sudo useradd --system --home /opt/my-app --shell /usr/sbin/nologin my-app
sudo mkdir -p /opt/my-app /etc/my-app
sudo chown -R my-app:my-app /opt/my-app
sudo chmod 750 /opt/my-app
```

Store non-secret configuration in `/etc/my-app/my-app.env`:

``` ini
APP_ENV=production
APP_PORT=5000
```

``` shellscript
sudo chown root:my-app /etc/my-app/my-app.env
sudo chmod 640 /etc/my-app/my-app.env
```

Do not put credentials directly in the unit file because `systemctl cat` exposes it. An environment file limits accidental display but does not provide encrypted secret storage.

#### Create the unit

Create `/etc/systemd/system/my-app.service`:

``` ini
[Unit]
Description=My Python web application
After=network-online.target
Wants=network-online.target

[Service]
Type=exec
User=my-app
Group=my-app
WorkingDirectory=/opt/my-app
EnvironmentFile=-/etc/my-app/my-app.env
ExecStartPre=/opt/my-app/configure-db.sh
ExecStart=/usr/bin/python3 /opt/my-app/my_app.py
ExecStartPost=/opt/my-app/report-startup.sh
Restart=on-failure
RestartSec=5s

# Basic hardening
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/my-app

[Install]
WantedBy=multi-user.target
```

`ExecStartPre` and `ExecStartPost` are optional. Their scripts must exist, be executable, and return exit status `0`; otherwise systemd marks the service as failed. Remove either directive when the application does not need it.

> [!NOTE]
> Python's built-in development server is suitable for learning and local testing. Use a production WSGI server such as Gunicorn for an Internet-facing application.

#### Validate and start

``` shellscript
sudo systemd-analyze verify /etc/systemd/system/my-app.service
sudo systemctl daemon-reload
sudo systemctl enable --now my-app.service
systemctl status my-app.service
curl http://127.0.0.1:5000          # Expect "Hello, World!"
```

Run `daemon-reload` after creating or changing any unit file, then `systemctl restart` when the running process must pick up the new configuration.

### Manage services

``` shellscript
systemctl is-active my-app.service
systemctl is-enabled my-app.service
sudo systemctl start my-app.service
sudo systemctl stop my-app.service
sudo systemctl restart my-app.service
sudo systemctl reload my-app.service
sudo systemctl reload-or-restart my-app.service
systemctl --failed
systemctl list-units --type=service
```

Use `reload` only when the unit defines `ExecReload` and the application supports reloading. Otherwise restart it.

### Restart policies and limits

Common `Restart=` values:

| **Value** | **Behavior** |
| --- | --- |
| `no` | Do not restart; this is the default |
| `on-failure` | Restart after errors, signals, or timeouts |
| `always` | Restart after clean and failed exits |

Prevent a failing application from restarting without limit:

``` ini
[Unit]
StartLimitIntervalSec=60s
StartLimitBurst=3

[Service]
Restart=on-failure
RestartSec=5s
```

Resource limits such as `LimitNOFILE=`, `LimitNPROC=`, and `LimitCORE=` raise or lower process limits. Use explicit values based on measured requirements. Settings such as `infinity`, used by services like Docker, are rarely appropriate for a small application.

### Example: the Docker unit

Docker's vendor unit (`/lib/systemd/system/docker.service`) shows the same building blocks on a real daemon:

``` ini
[Unit]
Description=Docker Application Container Engine
BindsTo=containerd.service
After=network-online.target firewalld.service containerd.service
Wants=network-online.target
Requires=docker.socket

[Service]
Type=notify
ExecStart=/usr/bin/dockerd -H fd:// --containerd=/run/containerd/containerd.sock
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always
StartLimitBurst=3
StartLimitInterval=60s
LimitNOFILE=infinity

[Install]
WantedBy=multi-user.target
```

### Logs and troubleshooting

Systemd sends service output to the journal unless the unit redirects it elsewhere.

``` shellscript
journalctl -u my-app.service -n 100 --no-pager
journalctl -u my-app.service -f
journalctl -u my-app.service --since today
journalctl -u my-app.service -b --no-pager     # Current boot only
journalctl -p err
```

If a service fails:

``` shellscript
systemctl status my-app.service --no-pager -l
systemctl show my-app.service -p User -p Group -p ExecStart -p EnvironmentFiles
sudo -u my-app /usr/bin/python3 /opt/my-app/my_app.py    # Run it by hand as the service user
sudo ss -lntp | grep ':5000'                             # Port already in use?
curl -v http://127.0.0.1:5000
```

Also re-run `systemctl cat` and `systemd-analyze verify` from above. Check file permissions, executable paths, environment files, port conflicts, and the application's own error output before changing the unit.

## Further Notes

### Networking and remote access

Interfaces, routes, and connectivity (details in *Networking Basics*):

``` shellscript
ip addr
ip link
ip route
ip route get 1.1.1.1
ip neigh
cat /etc/resolv.conf
resolvectl status

ping -c 4 192.168.1.1     # Local gateway
ping -c 4 1.1.1.1         # Internet without DNS
ping -c 4 example.com      # Internet with DNS
curl -I https://example.com
sudo ss -lntup             # Listening TCP/UDP sockets
ss -tunap                  # Network connections
```

Firewall (UFW):

``` shellscript
sudo ufw status verbose
sudo ufw allow 80/tcp
sudo ufw allow from 192.168.1.0/24 to any port 22 proto tcp
sudo ufw status numbered
sudo ufw delete RULE_NUMBER
```

> [!NOTE]
> Keep the current SSH session open while changing remote firewall access.

SSH and file transfer:

``` shellscript
ssh user@server
ssh-keygen -t ed25519 -C "device-name"
ssh-copy-id user@server
scp file.txt user@server:/tmp/
scp -r directory/ user@server:/srv/
rsync -avh --progress source/ user@server:/srv/destination/
```

``` shellscript
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys ~/.ssh/id_ed25519
chmod 644 ~/.ssh/id_ed25519.pub
```

### Archives

``` shellscript
tar -cvf archive.tar directory/
tar -xvf archive.tar
tar -czvf archive.tar.gz directory/
tar -xzvf archive.tar.gz
zip -r archive.zip directory/
unzip archive.zip
```

### Bash scripting

Minimal safe script:

``` shellscript
#!/usr/bin/env bash
set -euo pipefail

readonly SOURCE="${1:?Usage: $0 SOURCE}"
readonly DESTINATION="${2:?Usage: $0 SOURCE DESTINATION}"

if [[ ! -d "$SOURCE" ]]; then
  echo "Source directory not found: $SOURCE" >&2
  exit 1
fi

rsync -avh "$SOURCE/" "$DESTINATION/"
```

``` shellscript
chmod +x script.sh
./script.sh /source /destination
```

| **Variable** | **Meaning** |
| --- | --- |
| `$0` | Script name |
| `$1`, `$2` | Positional arguments |
| `$#` | Number of arguments |
| `$@` | All arguments as separate values |
| `$?` | Previous exit status |
| `$$` | Current shell PID |

``` shellscript
if [[ -f "$FILE" ]]; then
  echo "File exists"
elif [[ -d "$FILE" ]]; then
  echo "Directory exists"
else
  echo "Path not found" >&2
fi

for file in *.log; do
  gzip "$file"
done

while read -r host; do
  ping -c 1 "$host"
done < hosts.txt
```

Common tests include `-e` (exists), `-f` (file), `-d` (directory), `-r` (readable), `-w` (writable), `-x` (executable), and `-z` (empty string).

### Text processing

| **Tool** | **Typical use** | **Example** |
| --- | --- | --- |
| `wc` | Count lines, words, or bytes | `wc -l app.log` |
| `sort` | Sort lines | `sort names.txt` |
| `uniq` | Count adjacent duplicates | sort access.log \| uniq -c |
| `cut` | Select delimited fields | `cut -d: -f1 /etc/passwd` |
| `awk` | Select or transform columns | `awk '{print $1}' access.log` |
| `sed` | Replace or select text | `sed 's/http:/https:/' file` |
| `xargs` | Build commands from input | find . -name '\*.tmp' -print0 \| xargs -0 rm |

``` shellscript
journalctl -u nginx --since today | grep -i error | tail -n 50
awk '{print $1}' access.log | sort | uniq -c | sort -nr | head
```

### Troubleshooting workflow
1. Define the symptom and when it started.
1. Inspect current state before changing anything.
1. Read the relevant logs.
1. Test one layer at a time.
1. Make one reversible change.
1. Repeat the original test and record the result.

Service example:

``` shellscript
systemctl status nginx
journalctl -u nginx -n 100 --no-pager
sudo nginx -t
sudo ss -lntp | grep ':80'
curl -I http://127.0.0.1
```

Docker example:

``` shellscript
docker compose ps
docker compose logs --tail=100
docker inspect CONTAINER
curl -v http://127.0.0.1:PORT
```

Network example: work outward with `ip addr`, `ip route`, then the three `ping` tests (gateway, `1.1.1.1`, a hostname) from *Networking and remote access* above.

### Commands that require care

> [!NOTE]
> Inspect variables, wildcards, paths, and current state before running commands that delete data or interrupt services.

| **Command** | **Risk** |
| --- | --- |
| `rm -rf PATH` | Permanently deletes a directory tree |
| `chmod -R ... PATH` | Recursively changes permissions |
| `chown -R ... PATH` | Recursively changes ownership |
| `rsync --delete SOURCE/ DEST/` | Deletes extra destination files |
| `kill -9 PID` | Prevents process cleanup |
| `sudo command` | Runs with administrative privileges |

Before pressing Enter:
- Expand variables with `printf '%s\n' "$VARIABLE"`.
- Verify the working directory with `pwd`.
- Preview paths with `ls -ld`.
- Use `rsync --dry-run` or another preview option when available.
- Confirm that a current backup can be restored.

### Next steps

Continue with Git, Docker, CI/CD, infrastructure as code, observability, and cloud platforms. Server-specific commands for this vault are in the *Server and NAS Commands* note.

## Sources
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/Labs-Introduction](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/Labs-Introduction)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/Working-your-way-through-the-CLI](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/Working-your-way-through-the-CLI)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/VI-Editor](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/VI-Editor)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/More-Linux-Commands](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/More-Linux-Commands)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/Package-Management](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/Package-Management)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/Services](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Linux-Basics/Services)
