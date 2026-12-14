# Lab Setup

> [!NOTE]
> Build a personal lab with VirtualBox VMs: create them from ready-made disk images, reach them over SSH, network them with NAT / host-only / bridged adapters, then automate the whole thing with Vagrant.

## Virtual Box

### Why a VM lab
- DevOps means many tools (Git, Jenkins, Java/Python/Node, Apache/NGINX/Tomcat, MySQL/MongoDB, Docker, Kubernetes, Ansible...). Installing all of them on the laptop clutters it and causes conflicts.
- VMs isolate each experiment; a broken VM is deleted or restored from a snapshot without touching the host.
- Run any guest OS (Ubuntu, CentOS...) on any host (Windows, Linux, macOS).

### Hypervisor types

| **Type** | **Runs on** | **Examples** | **Fit for a home lab** |
| --- | --- | --- | --- |
| Type 1 (bare metal) | Directly on hardware | VMware ESXi, Microsoft Hyper-V | Enterprise; heavier and costlier |
| Type 2 (hosted) | On top of an existing OS | Oracle VirtualBox, VMware Workstation | Easy to install on a laptop |
- **VirtualBox** is the recommended choice: free, open source, runs on Windows, Linux, macOS and Solaris, supports snapshots, cloning and isolated VM networks.
- VMware alternatives: Workstation (Windows/Linux), free Player, Fusion (macOS).
- Host sizing for one or two small VMs: 2 to 4 cores, at least 4 GB RAM, about 100 GB disk. VirtualBox itself needs only about 30 MB.

### Creating a VM
1. **New** → name and folder for the VM.
1. Type / version, e.g. Linux → Red Hat (64-bit) for CentOS.
1. Memory size for the guest OS.
1. Hard disk: a new blank disk needs a manual OS install from an ISO. Faster: **use an existing virtual hard disk file** downloaded from [https://www.osboxes.org](https://www.osboxes.org) (Ubuntu, Debian, CentOS, Fedora...).
1. Start it: right-click → **Normal Start**.

### Install on Windows
1. Download the Windows installer from [https://www.virtualbox.org](https://www.virtualbox.org) and run the wizard.
1. From [osboxes.org](http://osboxes.org) → *VirtualBox images* → CentOS → CentOS 7, **64-bit**. The download is a `.7z` archive; extract it (7-Zip, WinZip) and find the `.vdi` disk in the `64-bit` folder.
1. **New** → name it e.g. `CentOS-template` (later cloned), type Linux, version "Other Linux (64-bit)".
1. RAM about 2048 MB instead of the 512 MB default.
1. Hard disk → *Use an existing virtual hard disk file* → browse to the `.vdi`.
1. **Settings** → System → 2 CPUs; Network → Adapter 1 = **Bridged Adapter** so the VM gets a LAN IP and internet.
1. Power on and log in as `osboxes` (default password is on the image's Info tab on [osboxes.org](http://osboxes.org)).

> [!NOTE]
> No 64-bit options in the version list means hardware virtualization is off. Reboot into BIOS/UEFI and enable "Virtualization Technology" (VT-x / AMD-V).

### Install on macOS

Same flow as Windows:
1. Download the macOS package from [virtualbox.org](http://virtualbox.org) and install it.
1. Download and extract the CentOS 7 64-bit `.vdi` from [osboxes.org](http://osboxes.org).
1. **New** → type Linux → memory (e.g. 1024 MB) → *Use an existing virtual hard disk file*.
1. **Settings** → System → at least 2 CPUs, sized to the host.
1. Power on. The Mac demo keeps the default **NAT** adapter, which needs port forwarding for SSH (see *Connecting on Mac* below).

## Virtual Box Connectivity

### Normal vs headless start

| **Mode** | **What you get** | **Good for** |
| --- | --- | --- |
| Normal | VM console window (GUI or text), like a physical monitor | First boot, initial config, debugging |
| Headless | No window; VM runs in the background | Daily use via SSH (Linux) or Remote Desktop (Windows) |
- Console work is slow (switching windows, no easy file copy), so use SSH for routine management.
- Closing a normal-mode console asks: save state (suspend), send shutdown signal, or power off.

### Preparing a VM for SSH

Done once from the console:

``` bash
# SSH daemon running?
service sshd status          # or: systemctl status sshd
service sshd start           # if it is not

# which IP does the VM have?
ip addr show                 # look at eth0 / enp0s3, ignore lo (127.0.0.1)
```

Then from the host:

``` bash
ssh 192.168.1.10
```

Requirements: the VM has an IP reachable from the host, and the service (sshd, or RDP for Windows guests) is running. Clients: Terminal (macOS/Linux), PuTTY or MobaXterm (Windows), Remote Desktop for Windows guests.

### Connecting on Windows (bridged)

With a **Bridged Adapter** the VM is just another host on the LAN.

``` bash
ifconfig                     # or: ip addr show
# enp0s3: inet 192.168.1.112  netmask 255.255.255.0
```

In MobaXterm (or PuTTY): new SSH session → host `192.168.1.112`, user `osboxes` → enter the password. Or from any terminal: `ssh osboxes@192.168.1.112`.

### Connecting on Mac (NAT + port forwarding)

With the default **NAT** adapter the VM gets `10.0.2.15`, a private address behind VirtualBox's NAT router.
- The host cannot ping or SSH to `10.0.2.15`.
- Every NAT VM gets the same `10.0.2.15` and they cannot see each other.
- Outbound internet still works (`ping www.google.com`).

To SSH in, add a port-forwarding rule: **Settings → Network → Adapter 1 → Advanced → Port Forwarding**.

| **Name** | **Protocol** | **Host IP** | **Host port** | **Guest port** |
| --- | --- | --- | --- | --- |
| SSH port | TCP | (blank / 127.0.0.1) | 2222 | 22 |

Use a host port other than 22 because the host may already use it.

``` bash
ssh root@127.0.0.1 -p 2222
cat /etc/*release            # confirm you are on the CentOS 7 guest
```

> [!NOTE]
> If the console is tiny on a Retina screen, use View → Virtual Screen → Scale to 200 to 300%.

## Virtual Box Networking

### Basics
- Each network interface (Ethernet, Wi-Fi) gets its own IP, set manually or by DHCP. One machine can sit on several networks at once.
- `ip addr show` lists interfaces and addresses.
- Each VirtualBox VM has up to **4 adapters**; Adapter 1 defaults to NAT. Each adapter can use a different mode.

### Networking modes

| **Mode** | **VM ↔ VM** | **VM ↔ host** | **VM → internet** | **LAN → VM** | **Typical use** |
| --- | --- | --- | --- | --- | --- |
| NAT (default) | No | Only via port forwarding | Yes | Only via port forwarding | Single VM that just needs internet |
| NAT Network | Yes | Only via port forwarding | Yes | Only via port forwarding | Several VMs that talk and need internet |
| Host-only | Yes | Yes | No | No | Private lab network, safe testing |
| Bridged | Yes | Yes | Yes (through LAN) | Yes | VM must look like a real LAN host (servers) |

### Host-only network
- VirtualBox creates a virtual host interface, e.g. `vboxnet0` = `192.168.5.1`.
- With DHCP enabled, VMs get addresses from that range (`192.168.5.2`, `.3`...).
- Traffic stays between host and VMs; nothing reaches the outside.
- Create: **File → Host Network Manager → Create** (Tools → Network in newer releases), then attach each VM's adapter to it.

### NAT and NAT Network
- NAT rewrites the VM's source IP to the host's on the way out and back again on the way in, so the VM reaches external systems while staying hidden.
- **NAT**: one private NAT engine per VM; VMs are isolated from each other.
- **NAT Network**: VMs share one NAT engine, so they can reach each other too. Create it under **Preferences → Network → NAT Networks → +**, then set the adapter to *NAT Network*.

### Bridged
- The VM attaches to the physical LAN and gets an IP from the LAN's DHCP (e.g. `192.168.1.12`), like any physical machine.
- Other devices on the LAN can reach its services directly.

### Internet for host-only VMs

Host-only VMs have no internet. Two options:
- Enable IP forwarding on the host so it routes between the host-only network and the LAN.
- Simpler: give each VM a **second adapter on NAT** (see *Multiple VMs networking* below).

### Port forwarding

Maps a host port to a guest port on a NAT adapter, per VM and per protocol (TCP/UDP).

| **Service** | **Host port** | **Guest port** | **Access from host** |
| --- | --- | --- | --- |
| SSH | 2222 | 22 | `ssh -p 2222 user@127.0.0.1` |
| Web | 8080 (or 80) | 80 | `http://localhost:8080` |

From another LAN machine, use the host's IP: `ssh 192.168.1.10 -p 2222`.

### Multiple VMs networking

**Clone a template VM** (power it off first): right-click → Clone.

| **Clone type** | **Disk usage** | **Caveat** |
| --- | --- | --- |
| Full clone | Full copy of the disk | Independent of the original |
| Linked clone | Only the changes | Depends on the original's disk |

> [!NOTE]
> Moving or deleting the original VM breaks its linked clones.

**Dual-adapter setup** (internet plus VM-to-VM):

| **Adapter** | **Mode** | **Purpose** | **Guest interface / IP** |
| --- | --- | --- | --- |
| 1 | NAT | Internet | `enp0s3`, `10.0.2.15` |
| 2 | Host-only (`vboxnet1`, DHCP on) | VM ↔ VM and host | `enp0s8`, `192.168.57.3`, `.4`... |

The host is `192.168.57.1` on that network. VMs then ping and SSH each other directly by their `192.168.57.x` addresses with no port forwarding, and still reach the internet via Adapter 1. Switching Adapter 1 to host-only as well removes internet access.

> [!NOTE]
> On a host with limited resources, lower CPU and RAM per VM before running several.

**Snapshots** save a VM's state for rollback:

``` bash
mkdir /opt/app && cd /opt/app
echo "An example file" > example.txt
# VirtualBox: Snapshots → Take → name "good state"
echo "garbage" > example.txt          # simulate a bad change
# VirtualBox: power off → right-click "good state" → Restore → start VM
cat /opt/app/example.txt              # An example file
```

> [!NOTE]
> Restoring a snapshot discards everything changed since it was taken (unless you let VirtualBox snapshot the current state first).
- Use snapshots before upgrades or risky config changes.
- A snapshot can also be cloned into a new VM.

## Vagrant

### What it solves

Manual VM setup (download image, create VM, set networks and port forwards, boot) is repetitive. Vagrant does it from one file and one command, `vagrant up`, which is ideal for multi-VM labs and for sharing an identical environment with others.
- **Box**: pre-packaged OS image plus config, e.g. `centos/7`. Browse boxes at [https://app.vagrantup.com/boxes/search](https://app.vagrantup.com/boxes/search).
- **Vagrantfile**: Ruby file describing the VM(s), in the project directory.
- **Provider**: the hypervisor. VirtualBox by default; also VMware Workstation/Fusion and Hyper-V (`vagrant up --provider=<name>`).

### Getting started

Install Vagrant from [https://www.vagrantup.com](https://www.vagrantup.com) plus a provider (e.g. VirtualBox), then:

``` bash
mkdir centos7 && cd centos7
vagrant init centos/7        # writes a Vagrantfile with config.vm.box = "centos/7"
vagrant up                   # download box, create VM, NAT + port 22 → 2222, boot
vagrant ssh                  # key-based login as user "vagrant"
vagrant status               # running / poweroff / saved
vagrant halt                 # shut down
```

What `vagrant up` prints, in short:

``` text
==> default: Importing base box 'centos/7'...
==> default: Preparing network interfaces based on configuration...
    default: Adapter 1: nat
==> default: Forwarding ports...
    default: 22 (guest) => 2222 (host) (adapter 1)
==> default: Booting VM...
    SSH address: 127.0.0.1:2222
    SSH username: vagrant
    SSH auth method: private key
==> default: Machine booted and ready!
```

### Command reference

| **Command** | **Effect** |
| --- | --- |
| `vagrant init <box>` | Create a Vagrantfile |
| `vagrant up` | Create/start and provision the VM |
| `vagrant ssh` | SSH in (Vagrant picks the port and key) |
| `vagrant status` | Show VM state |
| `vagrant suspend` / `vagrant resume` | Pause / continue |
| `vagrant halt` | Shut down |
| `vagrant reload` | Restart and re-read the Vagrantfile |
| `vagrant snapshot` | Save / restore snapshots |
| `vagrant destroy` | Stop and delete the VM |

> [!NOTE]
> `vagrant destroy` deletes the VM and its disk. Anything not in synced folders or provisioning scripts is lost.

### Vagrantfile examples

``` ruby
Vagrant.configure("2") do |config|
  config.vm.box = "centos/7"
  config.vm.network "forwarded_port", guest: 80, host: 8080   # http://localhost:8080
  config.vm.synced_folder "../data", "/vagrant_data"          # host dir ↔ guest dir

  config.vm.provider "virtualbox" do |vb|
    vb.gui    = true            # show the console window
    vb.memory = "1024"          # default box may only have 512 MB
    vb.cpus   = 2
    vb.name   = "my_centos_vm"
  end

  config.vm.provision "shell", inline: <<-SHELL
    yum update -y
    yum install -y httpd
  SHELL
end
```
- Generated Vagrantfiles contain many commented examples (box update check, port forwarding, provider, provisioners): uncomment what you need.
- Apply changes with `vagrant reload` (add `--provision` to rerun provisioners).
- Provisioners besides shell: Ansible, Chef, Puppet, Salt, Docker.

> [!NOTE]
> A forwarded port is reachable from other machines too, not only from the host, unless you set `host_ip: "127.0.0.1"`.

### Boot timeout errors

``` text
default: Warning: Connection reset. Retrying...
Timed out while waiting for the machine to boot ... ("config.vm.boot_timeout").
```
- First check networking and SSH authentication.
- If the box simply boots slowly, raise the timeout (seconds), then `vagrant reload`:

``` ruby
config.vm.boot_timeout = 600
```

## Sources
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Virtual-Box](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Virtual-Box)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Install-VirtualBox-on-Windows](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Install-VirtualBox-on-Windows)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Install-VirtualBox-on-MacOS](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Install-VirtualBox-on-MacOS)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Virtual-Box-Connectivity](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Virtual-Box-Connectivity)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Connecting-to-VM-on-Windows](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Connecting-to-VM-on-Windows)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Connecting-to-VM-on-Mac](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Connecting-to-VM-on-Mac)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Virtual-Box-Networking](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Virtual-Box-Networking)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Multiple-VMs-Networking](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Multiple-VMs-Networking)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Vagrant](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Vagrant)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Vagrant](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Lab-Setup/Demo-Vagrant)
