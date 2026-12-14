# Networking Basics

> [!NOTE]
> How packets move between hosts: addressing, switching, routing, DNS, ports, and the Linux commands used to configure and troubleshoot each layer.

## A Quick Reminder

### Labs before local setups
- Work through the course's provided labs first: they give a consistent environment and avoid setup pitfalls.
- Build your own local environment (Docker, Kubernetes, VMs) after the core lessons, when you need custom tooling or experiments.

| **Use the provided labs** | **Build your own setup** |
| --- | --- |
| Early lessons, consistent workflows | After the core labs, for custom tooling |
| Follow the supplied images and commands | Tailor Docker/Kubernetes/VM configs to your needs |
| Certification prep and timed exercises | Portfolio projects, tuning, extra services |

Typical lab images: `redis`, `ubuntu`, `mysql`, `nginx`, `alpine`, `postgres`, `kodekloud/simple-webapp`.

``` bash
docker images
docker run redis
```

## Networking Basics

### Network mental model

A client never talks directly to an application name. The request passes through several decisions and devices:

``` text
Application URL
    ↓
DNS resolves a name to an IP address
    ↓
Routing selects an interface and next-hop gateway
    ↓
ARP or NDP resolves the next hop to a link-layer address
    ↓
Switches move frames across the local network
    ↓
Routers move packets between networks
    ↓
Firewalls and NAT inspect or rewrite traffic
    ↓
TCP or UDP delivers data to a port
    ↓
The listening process handles the request
```

Complete path for a web application:

``` text
Browser
  → DNS
  → local route
  → default gateway
  → Internet
  → public firewall / load balancer
  → reverse proxy
  → application container
  → database
```

When a request fails, find the last layer that works. Do not restart unrelated services before locating the break.

### OSI and TCP/IP layers

Real networks use the TCP/IP model, but OSI layer numbers remain the common troubleshooting vocabulary.

| **OSI layer** | **Examples** | **DevOps questions** |
| --- | --- | --- |
| 7 Application | HTTP, DNS, SSH, PostgreSQL | Is the protocol request valid? Does the app return an error? |
| 6 Presentation | TLS, encoding | Does certificate validation or encryption fail? |
| 5 Session | Sessions, connection state | Does a proxy or timeout close the session? |
| 4 Transport | TCP, UDP, ports | Is the port listening? Does the handshake finish? |
| 3 Network | IPv4, IPv6, ICMP, routing | Is there a route to the destination? |
| 2 Data link | Ethernet, Wi-Fi, MAC, VLAN, ARP | Can the host reach the next hop on the local network? |
| 1 Physical | Cable, radio, network interface | Is the link up? Are packets being transmitted? |

Shorthand:
- Layer 2: frames within a local network
- Layer 3: packets between IP networks
- Layer 4: TCP/UDP connections and ports
- Layer 7: application protocols and responses

### IPv4 addressing and CIDR

An IPv4 address has 32 bits. The CIDR prefix length says how many leading bits identify the network.

``` text
192.168.1.10/24
│           └── first 24 bits identify the network
└────────────── host address
```

For `192.168.1.10/24`:

| **Item** | **Value** |
| --- | --- |
| Network | `192.168.1.0` |
| Netmask | `255.255.255.0` |
| Usable hosts | `192.168.1.1` to `192.168.1.254` |
| Broadcast | `192.168.1.255` |

Common prefixes:

| **Prefix** | **Netmask** | **Total addresses** | **Typical use** |
| --- | --- | --- | --- |
| `/8` | `255.0.0.0` | 16,777,216 | Large private or provider networks |
| `/16` | `255.255.0.0` | 65,536 | Large internal network |
| `/24` | `255.255.255.0` | 256 | LAN or cloud subnet |
| `/25` | `255.255.255.128` | 128 | Half of a `/24` |
| `/26` | `255.255.255.192` | 64 | Small subnet |
| `/27` | `255.255.255.224` | 32 | Small subnet |
| `/28` | `255.255.255.240` | 16 | Very small subnet |
| `/32` | `255.255.255.255` | 1 | One host or route |

Traditional subnets reserve the network and broadcast addresses; cloud providers may reserve more per subnet.

Private ranges (not routed on the public Internet):

``` text
10.0.0.0/8
172.16.0.0/12
192.168.0.0/16
```

Special ranges:

| **Range** | **Purpose** |
| --- | --- |
| `127.0.0.0/8` | Loopback; `127.0.0.1` is localhost |
| `169.254.0.0/16` | Link-local, often assigned after DHCP failure |
| `0.0.0.0` | Unspecified address; as a listener, all IPv4 interfaces |
| `0.0.0.0/0` | Default route matching every IPv4 destination |

Calculate subnets:

``` bash
ipcalc 192.168.1.10/24
sudo apt install ipcalc             # Ubuntu or Debian
sudo dnf install ipcalc             # RHEL-based distributions
```

In infrastructure code, make sure application, database, load balancer, and container subnets do not overlap. Overlapping CIDRs cause ambiguous routes and block network peering.

### Switching and interfaces
- Each host needs an interface (physical or virtual) connected to a switch.
- A switch forwards Ethernet frames inside one Layer 2 network and learns which MAC address sits on which port.
- Hosts in the same subnet talk directly through the switch, no router needed.

``` text
Host A                               Host B
192.168.1.10/24  →  Switch  →  192.168.1.11/24
```

``` bash
ip link                                   # list interfaces
ip -br link
ip addr                                   # addresses per interface
ip -br addr
sudo ip addr add 192.168.1.10/24 dev eth0 # on host A
sudo ip addr add 192.168.1.11/24 dev eth0 # on host B
ping 192.168.1.11
```

Interface flags:

| **Flag or state** | **Meaning** |
| --- | --- |
| `UP` | Administratively enabled |
| `LOWER_UP` | Physical or virtual link works |
| `state DOWN` | Interface cannot pass normal traffic |
| `mtu 1500` | Maximum Ethernet IP packet size in bytes |

### ARP and neighbour discovery

IPv4 uses ARP to find the MAC address of a local destination or gateway; IPv6 uses Neighbour Discovery Protocol (NDP).

``` bash
ip neigh
ip neigh show 192.168.1.1
```

| **State** | **Meaning** |
| --- | --- |
| `REACHABLE` | The kernel recently confirmed the neighbour |
| `STALE` | Entry exists but needs confirmation before continued use |
| `DELAY` / `PROBE` | The kernel is checking reachability |
| `FAILED` | Address resolution failed |

If a host cannot reach its gateway, check interface, VLAN, subnet mask, and neighbour table before looking at DNS.

### Routing
- A switch only connects hosts in the same network. A **router** joins networks; it has one interface (and IP) in each, e.g. `192.168.1.1` and `192.168.2.1`.
- A route tells the kernel where to send packets for a destination network. Linux picks the most specific matching prefix; equal prefixes are decided by metric and routing policy.

``` bash
ip route                 # or the older: route
ip route get 192.168.2.10
ip route get 1.1.1.1
```

Example table:

``` text
default via 192.168.1.1 dev eth0
192.168.1.0/24 dev eth0 proto kernel src 192.168.1.10
192.168.2.0/24 via 192.168.1.254 dev eth0
```
- Connected route: the local `192.168.1.0/24` network.
- Static route: `192.168.2.0/24` through `192.168.1.254`.
- Default route: everything else through `192.168.1.1`.

Add, replace, and remove routes (temporary, lost on reboot):

``` bash
sudo ip route add 192.168.2.0/24 via 192.168.1.1
sudo ip route replace default via 192.168.1.1 dev eth0
sudo ip route del 192.168.2.0/24
```

Make routes persistent through NetworkManager, Netplan, systemd-networkd, or the distribution's network config.

> [!NOTE]
> Every host that talks across networks needs a route, and so does the return side: adding a route on host B does not create the return route on host C.

### Default gateway

The default gateway receives traffic for any destination without a more specific route, so you do not need a route per external network.

``` bash
sudo ip route add default via 192.168.2.1
```

``` text
Host 192.168.1.10
├── 192.168.1.0/24 → send directly on eth0
├── 192.168.2.0/24 → send to a configured next hop
└── everything else → default gateway 192.168.1.1
```
- `default` and `0.0.0.0` in a routing table both mean "catch-all".
- With two routers (one to the Internet, one internal), use the Internet router as default and add a specific route for the internal network:

``` bash
sudo ip route add 192.168.1.0/24 via 192.168.2.2
```
- The next-hop gateway must normally be reachable through a connected route.
- Cannot reach the Internet? Check the routing table and default gateway first.

### Linux as a router

A Linux host can route between networks when it has an interface in each network, routes on both endpoint hosts, IP forwarding, and firewall rules that allow forwarded traffic.

``` text
Host A                  Linux router (B)              Host C
192.168.1.5    →    192.168.1.6 | 192.168.2.6   →   192.168.2.5
     eth0                eth0        eth1               eth0
```
1. Without routes, `ping 192.168.2.5` from A gives `Network is unreachable`.
1. Add routes on both ends:

``` bash
# on host A
sudo ip route add 192.168.2.0/24 via 192.168.1.6
# on host C
sudo ip route add 192.168.1.0/24 via 192.168.2.6
```
1. Still no replies: Linux does not forward packets between interfaces by default (a safety measure). Check and enable forwarding on B:

``` bash
cat /proc/sys/net/ipv4/ip_forward       # 0 = disabled
sysctl net.ipv4.ip_forward
sudo sysctl -w net.ipv4.ip_forward=1    # until reboot
```
1. Persist it in `/etc/sysctl.conf` or a file such as `/etc/sysctl.d/99-router.conf`:

``` ini
net.ipv4.ip_forward = 1
```

``` bash
sudo sysctl --system
```

Forwarding alone does not add routes or open firewall rules. Both endpoint networks need a return path unless the router performs NAT.

### Linux network configuration

Inspect current state:

``` bash
ip -br link
ip -br addr
ip route
ip rule
ip neigh
resolvectl status
sudo ss -lntup
```

Temporary address changes (lost on reboot):

``` bash
sudo ip link set eth0 up
sudo ip addr add 192.168.1.10/24 dev eth0
sudo ip addr del 192.168.1.10/24 dev eth0
```

NetworkManager:

``` bash
nmcli device status
nmcli connection show
nmcli connection show CONNECTION
sudo nmcli connection up CONNECTION
```

Netplan (Ubuntu Server, `/etc/netplan/`):

``` yaml
network:
  version: 2
  ethernets:
    eth0:
      addresses:
        - 192.168.1.10/24
      routes:
        - to: default
          via: 192.168.1.1
      nameservers:
        addresses: [1.1.1.1, 8.8.8.8]
```

``` bash
sudo netplan generate
sudo netplan try
sudo netplan apply
```

> [!NOTE]
> Use `netplan try` for remote changes: it rolls back automatically if you do not confirm.

### Key commands

| **Command** | **Purpose** |
| --- | --- |
| `ip link` | List and modify interfaces |
| `ip addr` | Show addresses on interfaces |
| `ip addr add` | Assign an address (temporary) |
| `ip route` / `route` | Show the routing table |
| `ip route add` | Add a route |
| `cat /proc/sys/net/ipv4/ip_forward` | Check IP forwarding |
| `sysctl -w net.ipv4.ip_forward=1` | Enable forwarding until reboot (persist in `/etc/sysctl.conf`) |

## DNS

### Name resolution with /etc/hosts
- `ping db` fails with `unknown host` until the name is mapped somewhere.
- `/etc/hosts` maps names to IPs locally. Several names can point to the same IP.
- The host trusts the file blindly: it does not check that the target's real `hostname` is `db`.
- Every tool (`ping`, `ssh`, `curl`) uses this lookup; translating a name to an IP is called **name resolution**.

``` text
# /etc/hosts
192.168.1.11  db
192.168.1.11  www.google.com
192.168.1.115 test
```

`/etc/hosts` is fine for small static overrides (e.g. a private test server), but does not scale: when an IP changes, every host's file must be updated.

### Central DNS server

Store the mappings on one DNS server and point every host at it in `/etc/resolv.conf`:

``` text
# /etc/resolv.conf
nameserver 192.168.1.100
```
- Names not found in `/etc/hosts` are sent to the DNS server; updating the server updates the whole network.
- External names (e.g. `www.facebook.com`) only resolve if the internal DNS server forwards unknown queries, or if a public resolver such as `8.8.8.8` is also listed. Otherwise: `Temporary failure in name resolution`.

> [!NOTE]
> Do not edit `/etc/resolv.conf` blindly. NetworkManager, systemd-resolved, DHCP, or container runtimes often generate it and will overwrite or break your change.

### Resolution order

`/etc/nsswitch.conf` decides which sources Linux checks:

``` text
hosts: files dns
```

`files` (`/etc/hosts`) is checked before `dns`. Full flow:

``` text
Application requests db.example.com
    ↓
/etc/nsswitch.conf selects lookup sources
    ↓
/etc/hosts may answer locally
    ↓
Configured DNS resolver receives the query
    ↓
Recursive resolver checks cache or follows DNS delegation
    ↓
Application receives the record and its TTL
```

``` bash
grep '^hosts:' /etc/nsswitch.conf
cat /etc/hosts
cat /etc/resolv.conf
resolvectl status
getent hosts db.example.com
```

### DNS hierarchy

A fully qualified domain name is read right to left:

``` text
api.prod.example.com.
│   │    │       │
│   │    │       └── root
│   │    └────────── registered domain
│   └─────────────── subdomain
└─────────────────── host or service label
```
- `.com`, `.net`, `.org`, ... are top-level domains (TLDs).
- `google.com` is the domain; `www`, `maps`, `drive`, `mail` are subdomains for separate services. A company might likewise run `www`, `mail`, `drive`, `payroll`, `hr` under `mycompany.com`.
- A recursive resolver walks root → TLD → authoritative name servers, then caches the answer for the record's TTL.

### Search domains

A `search` line lets you use short names; the resolver appends each suffix in turn:

``` text
nameserver 192.168.1.100
search mycompany.com prod.mycompany.com
```

With this, `ping web` tries `web.mycompany.com`. Without it, `ping web` fails with `Temporary failure in name resolution`. Use fully qualified names in automation to avoid search-domain ambiguity.

### Record types

| **Record** | **Purpose** | **Example** |
| --- | --- | --- |
| `A` | Name to IPv4 address | `api.example.com → 192.0.2.10` |
| `AAAA` | Name to IPv6 address | `api.example.com → 2001:db8::10` |
| `CNAME` | Alias to another name | `www → app.example.net` |
| `MX` | Mail server and priority | `example.com → mail.example.com` |
| `TXT` | Verification and policy text | SPF, DKIM, domain ownership |
| `NS` | Authoritative name server | Zone delegation |
| `SOA` | Zone authority and timing metadata | Primary server and serial |
| `PTR` | Reverse lookup from IP to name | `192.0.2.10 → api.example.com` |
| `SRV` | Service location and port | Service discovery |

A CNAME points to another name, never directly to an IP, and is useful for sending several names to the same application. Avoid placing a CNAME alongside other records at the same owner name.

### Query and troubleshoot DNS
- `ping` shows which IP a name resolved to, but `nslookup` and `dig` query the DNS server directly and **ignore** **`/etc/hosts`**.
- `getent hosts` follows `nsswitch.conf`, so it shows what applications actually see.

``` bash
getent hosts api.example.com
nslookup api.example.com
dig api.example.com
dig api.example.com A
dig api.example.com AAAA
dig @1.1.1.1 api.example.com
dig +short api.example.com
dig +trace api.example.com
resolvectl query api.example.com
```

Useful `dig` output fields:

| **Field** | **Meaning** |
| --- | --- |
| `status: NOERROR` | Query succeeded; the answer may still be empty |
| `NXDOMAIN` | The queried name does not exist |
| `SERVFAIL` | Resolver or authoritative server could not answer |
| `ANSWER` | Returned records (with TTL) |
| `AUTHORITY` | Servers or records authoritative for the response |
| `SERVER` | Resolver that answered the query |
| `Query time` | Resolver response latency |

## Further Notes

### TCP, UDP, and ports

TCP gives an ordered byte stream with connection setup, acknowledgements, retransmission, and flow control. UDP sends independent datagrams without setup or delivery guarantees.

| **Protocol** | **Common use** |
| --- | --- |
| TCP | HTTP/1.1, HTTP/2, SSH, PostgreSQL, MySQL |
| UDP | DNS queries, DHCP, metrics, voice/video |
| UDP-based QUIC | HTTP/3 |

TCP three-way handshake:

``` text
Client                         Server
  ───── SYN ───────────────────→
  ←────────────── SYN-ACK ──────
  ───── ACK ───────────────────→
```

If SYNs leave but no SYN-ACK returns, check routing, firewalls, security groups, the listener, and the return path.

An IP identifies a host or interface; a port identifies a service endpoint on it; a socket combines protocol, local address/port, and often the remote endpoint.

| **Port** | **Protocol** | **Service** |
| --- | --- | --- |
| 22 | TCP | SSH |
| 53 | UDP/TCP | DNS |
| 80 | TCP | HTTP |
| 123 | UDP | NTP |
| 443 | TCP/UDP | HTTPS and HTTP/3 |
| 5432 | TCP | PostgreSQL |
| 3306 | TCP | MySQL/MariaDB |
| 6379 | TCP | Redis |
| 6443 | TCP | Kubernetes API |

``` bash
sudo ss -lntup
sudo ss -lntp | grep ':443'
ss -tan state established
sudo lsof -iTCP:8080 -sTCP:LISTEN
```

The bind address controls who can connect (see also *Web Server → IPs and Ports*):
- `127.0.0.1:8080`: local host only
- `0.0.0.0:8080`: all IPv4 interfaces
- `[::]:8080`: all IPv6 interfaces, sometimes IPv4 too depending on system settings

Test a port without speaking the application protocol:

``` bash
nc -vz server.example.com 443
timeout 3 bash -c '</dev/tcp/server.example.com/443'
```

### HTTP and HTTPS

``` text
Client → load balancer → reverse proxy → application → database
```

A request has a method, target, headers, and optional body; the response has a status code, headers, and optional body.

| **Status range** | **Meaning** | **Examples** |
| --- | --- | --- |
| `2xx` | Success | `200 OK`, `201 Created`, `204 No Content` |
| `3xx` | Redirect or cache state | `301`, `302`, `304` |
| `4xx` | Client-side request or authorization issue | `400`, `401`, `403`, `404`, `429` |
| `5xx` | Server or upstream failure | `500`, `502`, `503`, `504` |

`502 Bad Gateway`: the proxy got no valid response from its upstream. `504 Gateway Timeout`: it waited too long.

``` bash
curl -I https://example.com
curl -v https://example.com/api/health
curl -sS -o /dev/null -w '%{http_code}\n' https://example.com/health
curl --resolve api.example.com:443:192.0.2.10 https://api.example.com/health
```

`--resolve` targets a chosen server IP while keeping the HTTP Host header and TLS server name.

HTTPS adds TLS, which authenticates the server and encrypts traffic. For certificates, the handshake, and `openssl` checks, see *Security → SSL and TLS Basics*.

### NAT and firewalls

NAT rewrites addresses or ports as packets cross a device:
- **SNAT** changes the source, often letting private hosts reach the Internet.
- **Masquerading** is dynamic SNAT using the outgoing interface's address.
- **DNAT** changes the destination, often for port forwarding.

``` text
192.168.1.10:45000 → NAT router public IP:62000 → Internet server:443
```

NAT relies on connection tracking so return traffic gets the reverse translation. NAT is not a firewall policy.

A connection may cross several independent controls:

``` text
Cloud security group
  → network ACL
  → host firewall
  → container or Kubernetes policy
  → application authorization
```

Linux uses nftables directly or via UFW/firewalld:

``` bash
sudo nft list ruleset
sudo ufw status verbose
sudo firewall-cmd --list-all
```

Check both directions: the return path may use a different route or hit a different rule.

> [!NOTE]
> Keep an existing SSH session open when changing remote firewall rules. Add the management (SSH) rule before enabling a default-deny policy.

### Reverse proxies and load balancers

A reverse proxy (Nginx, HAProxy, Envoy, Traefik, cloud gateways) accepts client requests and forwards them to an upstream app. Typical jobs:
- TLS termination
- host- and path-based routing
- authentication or request filtering
- compression and caching
- access logs and metrics

The proxy must reach the upstream address and port; the app can bind to a private address when the proxy is on the same host or network.

A load balancer spreads traffic across healthy backends:

``` text
Client
  → Load balancer
      ├── app-1:8080
      ├── app-2:8080
      └── app-3:8080
```
- Health checks need a stable endpoint that tests the dependency level you intend: **liveness** = the process runs; **readiness** = the instance can take traffic.
- Preserve client and protocol info with `Forwarded`, `X-Forwarded-For`, `X-Forwarded-Proto`, and `Host`. Trust these headers only from known proxies.

### Container networking

A container usually has its own network namespace (interfaces, routes, port table). A bridge connects containers on one host; NAT publishes a container port on the host.

``` text
Internet → host:8080 → NAT / proxy → container:80
```

``` bash
docker network ls
docker network inspect NETWORK
docker inspect CONTAINER
docker exec CONTAINER ip addr
docker exec CONTAINER ip route
docker port CONTAINER
```

`-p 8080:80` maps host port `8080` to container port `80`. Containers on the same Compose network should connect via the service name and the container port, not the published host port.

### Kubernetes networking

Each Pod normally gets its own IP. Services give stable virtual IPs and DNS names while Pods come and go.

``` text
Client
  → Ingress or Gateway
  → Service
  → ready Pod endpoint
```

| **Object** | **Network role** |
| --- | --- |
| Pod | Runs containers and owns a network namespace |
| Service | Stable virtual IP and backend selection |
| EndpointSlice | Ready backend addresses for a Service |
| Ingress / Gateway | HTTP or TCP entry point and routing |
| NetworkPolicy | Controls allowed Pod traffic when the CNI enforces it |
| CoreDNS | Resolves cluster service names |

``` bash
kubectl get pods -o wide
kubectl get services
kubectl get endpointslices
kubectl describe service SERVICE
kubectl exec POD -- cat /etc/resolv.conf
kubectl exec POD -- nslookup SERVICE.NAMESPACE.svc.cluster.local
```

### Packet capture and path inspection

``` bash
tracepath example.com
traceroute example.com
mtr example.com
sudo tcpdump -ni any host 192.168.1.10
sudo tcpdump -ni eth0 'tcp port 443'
sudo tcpdump -ni eth0 'port 53'
```

A capture shows that traffic enters or leaves an interface; it does not prove the application processed it.

### Troubleshooting workflow

Start at the client and move one layer at a time:
1. Confirm the hostname, address, port, and protocol.
1. Resolve the hostname and note the returned IP.
1. Check the local interface and the chosen route.
1. Test the gateway and destination reachability.
1. Test the destination port.
1. Inspect firewalls, NAT, and load balancers.
1. Confirm a process listens on the expected address.
1. Send an application-level request.
1. Read logs at every component that handled the request.

``` bash
# 1. Local interface
ip -br link
ip -br addr

# 2. DNS
getent hosts api.example.com
dig +short api.example.com

# 3. Route
ip route get 192.0.2.10

# 4. Basic reachability
ping -c 4 192.168.1.1
ping -c 4 192.0.2.10

# 5. Transport
nc -vz 192.0.2.10 443

# 6. TLS and HTTP
curl -v https://api.example.com/health

# 7. Local server state
sudo ss -lntp | grep ':443'
journalctl -u my-app.service -n 100 --no-pager
```

> [!NOTE]
> A failed ping does not prove the server is down: firewalls often block ICMP. Test the real application port.

| **Symptom** | **Likely area to inspect** |
| --- | --- |
| `Network is unreachable` | Missing interface address or route |
| `No route to host` | Route, neighbour failure, or firewall rejection |
| `Connection refused` | Host reachable but no listener, or active firewall rejection |
| Connection timeout | Dropped firewall traffic, broken route, or unresponsive service |
| `NXDOMAIN` | DNS name does not exist |
| `SERVFAIL` | DNS resolver or authoritative server failure |
| TLS hostname error | Certificate does not cover the requested name |
| HTTP `502` | Proxy cannot get a valid upstream response |
| HTTP `503` | No healthy backend or service unavailable |
| HTTP `504` | Proxy timed out waiting for upstream |

Server side, when a remote client cannot reach the app:

``` bash
ip route get CLIENT_IP
sudo ss -lntp | grep ':APP_PORT'
sudo tcpdump -ni any "host CLIENT_IP and port APP_PORT"
sudo nft list ruleset
curl -v http://127.0.0.1:APP_PORT
curl -v http://SERVER_IP:APP_PORT
```

This separates an application binding problem from host firewall, routing, or upstream network problems.

### Quick reference

| **Question** | **Command** |
| --- | --- |
| Is the interface up? | `ip -br link` |
| Which addresses exist? | `ip -br addr` |
| Which route will Linux use? | `ip route get DESTINATION` |
| Can the gateway respond? | `ping -c 4 GATEWAY` |
| How does the name resolve? | `getent hosts NAME`; `dig NAME` |
| Is the port reachable? | `nc -vz HOST PORT` |
| Which process listens? | `sudo ss -lntup` |
| Does HTTP work? | `curl -v URL` |
| Is TLS valid? | `openssl s_client -connect HOST:443 -servername HOST` |
| Where does the path fail? | `mtr HOST`; `tracepath HOST` |
| Do packets reach the host? | `sudo tcpdump -ni any host HOST` |
| Which firewall rules apply? | `sudo nft list ruleset` |

| **Path** | **Purpose** |
| --- | --- |
| `/etc/hosts` | Static local name mappings |
| `/etc/nsswitch.conf` | Name-resolution source order |
| `/etc/resolv.conf` | Resolver configuration, often generated |
| `/etc/netplan/` | Ubuntu Netplan configuration |
| `/etc/NetworkManager/` | NetworkManager configuration |
| `/etc/sysctl.conf`, `/etc/sysctl.d/` | Kernel network settings such as forwarding |

### Commands that require care

> [!NOTE]
> Network changes can cut off a remote session or expose a service. Record the current configuration and keep an independent recovery path before changing routes, addresses, DNS, or firewalls.

| **Command or change** | **Risk** | **Safer approach** |
| --- | --- | --- |
| `ip addr flush dev INTERFACE` | Removes addresses and disconnects the host | Remove one confirmed address |
| Replacing the default route | Breaks remote and Internet access | Add and test a specific route first |
| `nft flush ruleset` | Removes firewall policy | Export the ruleset and use a timed rollback |
| Enabling IP forwarding | Turns the host into a potential traffic path | Add explicit forwarding rules |
| Editing `/etc/resolv.conf` | Change may be overwritten or break DNS | Configure the active network manager |
| Broad `0.0.0.0/0` firewall rule | Exposes a service to the Internet | Restrict source CIDR and port |
| Packet capture | May collect credentials or private payloads | Narrow the interface, host, port, and duration |

For Linux command fundamentals, services, and permissions, see *Linux Basics*. For the Proxmox, TrueNAS, and Tailscale topology, see the server/NAS command notes.

## Sources
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Networking-Basics/A-Quick-Reminder](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Networking-Basics/A-Quick-Reminder)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Networking-Basics/Networking-Basics](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Networking-Basics/Networking-Basics)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Networking-Basics/DNS](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Networking-Basics/DNS)
- *Networking Basics* by Abhishek Dere (basis of the owner's original note)
