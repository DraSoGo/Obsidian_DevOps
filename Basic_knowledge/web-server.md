# Web Server

> [!NOTE]
> What web and application servers do, and how to run Apache HTTP Server, Tomcat, Flask (Gunicorn), and Express (PM2), plus how IP binding and ports decide who can reach them.

## Introduction

### Why it matters

Websites and web apps are the most common workloads moved to the cloud, so most DevOps and cloud courses use web servers as the example for containerising and hosting applications.

### Standalone vs client-server
- **Standalone**: all logic runs locally (e.g. a calculator).
- **Client-server**: a local client talks to a server (e.g. Slack). One server handles many clients at once: browsers, desktop apps, mobile apps.

Language strengths seen in practice: Java for many desktop apps and IDEs, Node.js for high-concurrency I/O web apps (non-blocking), Python for analytics and data processing.

### Types of servers

| **Server** | **Role** |
| --- | --- |
| Web server | Serves static content: HTML, CSS, JS, images, video |
| Application server | Runs business logic: orders, payments, database access |
| Database server | Runs MySQL, PostgreSQL, MongoDB, ... |
| Email server | Sends and receives mail |
| Backup server | Runs routine backups |
- What makes a machine a server is software **listening on a port** for requests, not its size. A laptop, a Raspberry Pi, or an IoT device can be a server.
- In an e-commerce app, the web server handles the UI and the application server processes orders and payments. Small apps run both on one host; large systems split them across many servers.

## Web Servers Introduction

### Web frameworks

Frameworks handle routing, middleware, and data access so request/response handling is simpler.

| **Language** | **Back-end frameworks** |
| --- | --- |
| Java | Spring (Boot) |
| JavaScript (Node.js) | Express |
| Python | Django, Flask |

The same `/products` endpoint in three frameworks:

``` java
@SpringBootApplication
@RestController
public class DemoApplication {
    public static void main(String[] args) {
        SpringApplication.run(DemoApplication.class, args);
    }

    @GetMapping("/products")
    public String[] getProducts() {
        return getProductList();
    }
}
```

``` python
from flask import Flask
app = Flask(__name__)

@app.route('/products')
def get_products():
    return getProductList()

if __name__ == '__main__':
    app.run()
```

``` javascript
const express = require('express');
const app = express();

app.get('/products', (req, res) => {
    res.send(getProductList());
});

app.listen(3000, () => console.log('Server running on port 3000'));
```
- **Server-side** code (Java, Python, JavaScript) runs on the server.
- **Client-side** code (HTML, CSS, JS) is rendered in the browser and can be inspected with the browser's developer tools.

### Serving the application
- Serving means the app listens on a port and processes incoming requests.
- Built-in dev servers (e.g. Flask's `app.run()`) are not built for production; use a dedicated web/application server for live traffic.
- Python and Node.js code often runs as-is; Java is packaged into an artifact (JAR/WAR) first.
- One web server can host several apps, routing by hostname, URL, or path.

Default ports (all configurable):

| **Server** | **Default port** |
| --- | --- |
| Apache Tomcat | 8080 |
| NGINX / Apache HTTP Server | 80 |
| Gunicorn | 8000 |

Other servers: GlassFish, JBoss, uWSGI.

### Static vs dynamic

| **Website type** | **Description** | **Typical server** |
| --- | --- | --- |
| Static | Unchanging content, e.g. an image gallery | Apache HTTP Server, NGINX |
| Dynamic | Content rendered on demand from a database, e.g. a shop | Tomcat, Gunicorn (application servers) |

## Apache Web Server

### Install and start (CentOS/RHEL)

Apache HTTP Server (`httpd`) is an open-source HTTP server from the Apache Software Foundation, mainly for static content, often in front of an application server.

``` bash
sudo yum install httpd
sudo systemctl start httpd        # older: service httpd start
sudo systemctl status httpd
sudo firewall-cmd --permanent --add-service=http && sudo firewall-cmd --reload
```

If a host firewall is active, allow HTTP traffic (last line above).

### Logs and main config

| **Path** | **Contents** |
| --- | --- |
| `/var/log/httpd/access_log` | One line per request |
| `/var/log/httpd/error_log` | Errors |
| `/etc/httpd/conf/httpd.conf` | Main config: port, document root, SSL, logging |

``` apache
Listen 80
DocumentRoot "/var/www/html"
```
- `Listen 80`: listen on port 80 on all IPs of the host.
- `DocumentRoot`: put your static files here to replace the default test page.

### ServerName

``` apache
Listen 80
DocumentRoot "/var/www/"
ServerName www.houses.com:80
```

The name must resolve to the server's IP. For local testing, add it to `/etc/hosts` (see *Networking Basics → DNS*):

``` text
127.0.0.1   www.houses.com
```

### Virtual hosts

Host several sites on one server, each with its own `ServerName` and `DocumentRoot`. Apache picks the site from the hostname in the request.

``` apache
<VirtualHost *:80>
    ServerName www.houses.com
    DocumentRoot /var/www/houses
</VirtualHost>

<VirtualHost *:80>
    ServerName www.oranges.com
    DocumentRoot /var/www/oranges
</VirtualHost>
```

Split each site into its own file and include it from `httpd.conf`:

``` apache
Include conf/houses.conf
Include conf/oranges.conf
```

``` text
# /etc/hosts for local testing
127.0.0.1   localhost
127.0.0.1   www.houses.com
127.0.0.1   www.oranges.com
```

Restart after any config change:

``` bash
sudo systemctl restart httpd
```

## Apache Tomcat

### Install (CentOS/RHEL)

Tomcat is a web server and servlet container for Java web applications. It needs Java installed first.

``` bash
sudo yum install java-1.8.0-openjdk-devel
wget https://downloads.apache.org/tomcat/tomcat-8/v8.5.53/bin/apache-tomcat-8.5.53.tar.gz
tar xvf apache-tomcat-8.5.53.tar.gz
./apache-tomcat-8.5.53/bin/startup.sh
```

Then browse to `http://HOST:8080` for the welcome page.

> [!NOTE]
> The version above is the course example; check the Tomcat download page for a current release. In production, run Tomcat as a dedicated user and as a systemd service.

### Directory layout

| **Directory** | **Contents** |
| --- | --- |
| `bin` | Start/stop scripts (`.sh` for Linux, `.bat` for Windows) |
| `conf` | `server.xml`, `web.xml`, other config |
| `logs` | Server logs, including `catalina.out` |
| `webapps` | Deployment directory; WAR files dropped here auto-deploy |
| `lib`, `temp`, `work` | Libraries, temp files, work data |

The port is set by the `Connector` in `conf/server.xml` (restart after changes):

``` xml
<Connector port="8080" protocol="HTTP/1.1"
           connectionTimeout="20000"
           redirectPort="8443" />
```

### Deploy a WAR
1. Package the app as a WAR:

``` bash
jar -cvf app.war *
mvn package
gradle build
```
1. Copy `app.war` into `webapps/`. A running Tomcat detects it, extracts it to `webapps/app/`, and deploys it.
1. Check the log for a `Deployment of web application archive [...app.war] has finished` line:

``` bash
cat ~/apache-tomcat-8.5.53/logs/catalina.out
```
1. Open `http://HOST:8080/app` (the context path is the WAR file name).

## Python Deploy Flask App

### Project layout

A typical Python web project has `main.py` as the entry point, `requirements.txt` for dependencies, plus folders such as core, db, services, routes, shared utilities, tests, and `LICENSE`/`README`.

### Development server

``` bash
pip install -r requirements.txt
python main.py
```

``` python
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return 'Hello, World!'

if __name__ == '__main__':
    app.run()
```
- Listens on `http://127.0.0.1:5000` by default.
- Flask itself warns that this is a development server; do not use it in production.

### Production with Gunicorn

Production WSGI servers: Gunicorn, uWSGI, gevent, Twisted Web.

``` bash
gunicorn main:app          # module "main", Flask object "app"; listens on 127.0.0.1:8000
gunicorn main:app -w 2     # 2 worker processes for more concurrency
```

All traffic to port 8000 is shared across the workers.

## NodeJS Deploy Express App

### Project layout

| **File / folder** | **Purpose** |
| --- | --- |
| `package.json` | Metadata, dependencies, scripts |
| `app.js` | Entry point |
| `public/` | Front-end assets (HTML, CSS, JS) |
| `routes/`, `services/`, `core/`, `DB/`, `config/`, `test/` | Larger-app structure |
| `LICENSE`, `README` | Licence and docs |

``` javascript
const express = require('express');
const path = require('path');
const app = express();

app.get('/products', (req, res) => {
  res.send(getProductList());
});

app.use(express.static(path.join(__dirname, 'public')));

app.listen(3000);
```

### Install and run

``` bash
npm install          # install dependencies from package.json
node app.js          # run directly
```

Environment-specific scripts in `package.json`:

``` json
{
  "scripts": {
    "start": "NODE_ENV=production node app.js",
    "start:dev": "NODE_ENV=dev node app.js",
    "test:unit": "jest tests/unit"
  }
}
```

``` bash
npm run start        # production mode
npm run start:dev    # development mode
```

### Production with PM2

A plain `node app.js` process stays down after a crash. Use a process manager such as PM2, which restarts the app and has a built-in load balancer:

``` bash
pm2 start app.js
pm2 start app.js -i 4    # cluster mode, 4 instances
```

## IPs and Ports

### Interfaces and IP addresses
- Every host has one or more network interfaces (Ethernet, Wi-Fi), each with its own IP.
- A laptop with both Ethernet (`10.0.2.15`) and Wi-Fi (`10.0.2.16`) on the same network is reachable on either address.

``` bash
ip addr show
```

### Ports
- Each IP has 65,535 TCP ports; each listening service uses its own port (Flask defaults to 5000).
- A server listens on a combination of **IP + port**; choose both.

``` python
app.run(port=8000, host='10.0.2.15')   # only requests to 10.0.2.15:8000
app.run(port=8000, host='0.0.0.0')     # all interfaces
app.run(port=8000, host='127.0.0.1')   # this machine only
```

### Loopback and localhost
- Every host has a loopback interface `lo` with `127.0.0.1` (name: `localhost`). Traffic to it never leaves the machine.
- Binding to `127.0.0.1` is safe for development, but no other host can connect.

### Common connectivity problems

| **Symptom** | **Usual cause** |
| --- | --- |
| Works in the server's own browser, not from another machine | App bound to `127.0.0.1`; bind to the host IP or `0.0.0.0` |
| Web app cannot reach its database on another host | DB listens only on `127.0.0.1`, wrong IP/port in the app config, or firewall |
| Wrong port | App listens on a different port than the client uses; check with `sudo ss -lntp` |

For TCP/UDP, listeners, and firewall troubleshooting, see *Networking Basics → Further Notes*.

## Sources
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/Introduction](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/Introduction)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/Web-Servers-Introduction](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/Web-Servers-Introduction)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/Apache-Web-Server](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/Apache-Web-Server)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/Apache-Tomcat](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/Apache-Tomcat)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/Python-Deploy-Flask-App](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/Python-Deploy-Flask-App)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/NodeJS-Deploy-Express-App](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/NodeJS-Deploy-Express-App)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/IPs-and-Ports](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Web-Server/IPs-and-Ports)
