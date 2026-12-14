# 2 Tier Applications

> [!NOTE]
> A 2-tier app splits into a web tier (Apache + PHP) and a data tier (MariaDB). KodeKloud's e-commerce demo deploys this LAMP stack on CentOS, first on one node, then across two.

## KodeKloud E-Commerce Application

### What it is
- A fictional online shop for electronics; the home page lists products (laptop, drone, VR, phone...) pulled from the database.
- Stack: **LAMP** = Linux (CentOS) + Apache httpd + MariaDB + PHP.
- MariaDB is a community fork of MySQL; the procedure and the `mysql` client are the same for both.
- Code: [https://github.com/kodekloudhub/learning-app-ecommerce](https://github.com/kodekloudhub/learning-app-ecommerce) (README has the full steps).

| **Tier** | **Component** | **Port** |
| --- | --- | --- |
| Web | Apache httpd + PHP (`php-mysqlnd` driver) | 80/tcp |
| Data | MariaDB (`ecomdb` database) | 3306/tcp |

### Deployment overview
1. Install and enable `firewalld`.
1. Install MariaDB, open 3306, create database and user, load the product data.
1. Install Apache + PHP, open 80, make `index.php` the default page.
1. Clone the app code into `/var/www/html` and point it at the database.
1. Test with `curl http://localhost`.

> [!NOTE]
> Set up the database first, then the web tier: the app is useless until it can query `ecomdb`.

### Single-node vs multi-node

|  | **Single node** | **Multi-node** |
| --- | --- | --- |
| Layout | DB and web server on the same host | DB on one host (e.g. `172.20.1.101`), web on another (e.g. `172.20.1.102`) |
| DB user host | `'ecomuser'@'localhost'` | `'ecomuser'@'<web server IP>'` |
| `index.php` DB host | `localhost` | DB server IP |
| Firewall | 3306 only needed locally | 3306 must be reachable from the web host |

Multi-node DB user (run on the DB server):

``` sql
CREATE USER 'ecomuser'@'172.20.1.102' IDENTIFIED BY 'ecompassword';
GRANT ALL PRIVILEGES ON *.* TO 'ecomuser'@'172.20.1.102';
FLUSH PRIVILEGES;
```

> [!NOTE]
> `GRANT ALL PRIVILEGES ON *.*` plus a known demo password is fine for a lab only. In real setups grant `ecomdb.*` with the minimum privileges, use a strong secret, and restrict which hosts can reach 3306.

### How `index.php` reads the products
- `mysqli_connect(host, user, password, database)` opens the connection.
- `SELECT * FROM products;` fetches the rows; a `while (mysqli_fetch_assoc(...))` loop renders one product card per row (image, name, price).

``` php
$link = mysqli_connect('172.20.1.101', 'ecomuser', 'ecompassword', 'ecomdb');
if ($link) {
    $res = mysqli_query($link, "SELECT * FROM products;");
    while ($row = mysqli_fetch_assoc($res)) {
        // render $row['ImageUrl'], $row['Name'], $row['Price']
    }
}
```

Change host, credentials and database name to match the environment.

### Deployment walkthrough

Single node, CentOS, run as a sudo user.

**1\. Firewall**

``` bash
sudo yum install -y firewalld
sudo systemctl start firewalld
sudo systemctl enable firewalld
sudo systemctl status firewalld
sudo firewall-cmd --list-all
```

**2\. Database: install and open port**

``` bash
sudo yum install -y mariadb-server
sudo vi /etc/my.cnf          # change port etc. here if needed; defaults are fine
sudo systemctl start mariadb
sudo systemctl enable mariadb

sudo firewall-cmd --permanent --zone=public --add-port=3306/tcp
sudo firewall-cmd --reload
```

Default `/etc/my.cnf`:

``` ini
# read by both client and server
[client-server]
!includedir /etc/my.cnf.d
```

**3\. Database: schema and user**

``` bash
sudo mysql
```

``` sql
CREATE DATABASE ecomdb;
SHOW DATABASES;
CREATE USER 'ecomuser'@'localhost' IDENTIFIED BY 'ecompassword';
GRANT ALL PRIVILEGES ON *.* TO 'ecomuser'@'localhost';
FLUSH PRIVILEGES;
```

**4\. Database: load inventory**

``` bash
cat > db-load-script.sql <<-EOF
USE ecomdb;
CREATE TABLE products (
    id mediumint(8) unsigned NOT NULL auto_increment,
    Name varchar(255) DEFAULT NULL,
    Price varchar(255) DEFAULT NULL,
    ImageUrl varchar(255) DEFAULT NULL,
    PRIMARY KEY (id)
) AUTO_INCREMENT=1;

INSERT INTO products (Name, Price, ImageUrl)
VALUES ("Laptop","100","c-1.png"),("Drone","200","c-2.png"),("VR","300","c-3.png"),
("Tablet","50","c-5.png"),("Watch","90","c-6.png"),("Phone Covers","20","c-7.png"),("Phone","80","c-8.png");
EOF

sudo mysql < db-load-script.sql
```

Check: `USE ecomdb; SELECT * FROM products;`

**5\. Web tier: Apache and PHP**

``` bash
sudo yum install -y httpd php php-mysqlnd
sudo firewall-cmd --permanent --zone=public --add-port=80/tcp
sudo firewall-cmd --reload

# make index.php the DirectoryIndex instead of index.html
sudo sed -i 's/index.html/index.php/g' /etc/httpd/conf/httpd.conf

sudo systemctl start httpd
sudo systemctl enable httpd
sudo systemctl status httpd
```

> [!NOTE]
> `sed -i` edits `httpd.conf` in place with no backup. Use `sed -i.bak ...` if you want one.

> [!NOTE]
> Older material installs `php-mysql`; on current CentOS/RHEL the package is `php-mysqlnd`.

**6\. Application code**

``` bash
sudo yum install -y git
sudo git clone https://github.com/kodekloudhub/learning-app-ecommerce.git /var/www/html

# sample code points at a hard-coded DB IP; switch to localhost for single node
sudo sed -i 's/172.20.1.101/localhost/g' /var/www/html/index.php
```

> [!NOTE]
> `git clone` into `/var/www/html` only works if that directory is empty. Do not wipe it on a host that already serves other sites.

**7\. Test**

``` bash
curl http://localhost
```

The page should list the products from `ecomdb`. If not, check the `mysqli_connect(...)` line in `/var/www/html/index.php` (host, user, password, database), then reload the page.

## Sources
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/2-Tier-Applications/KodeKloud-E-Commerce-Application](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/2-Tier-Applications/KodeKloud-E-Commerce-Application)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/2-Tier-Applications/Demo-KodeKloud-E-Commerce-Application](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/2-Tier-Applications/Demo-KodeKloud-E-Commerce-Application)
- Application repository: [https://github.com/kodekloudhub/learning-app-ecommerce](https://github.com/kodekloudhub/learning-app-ecommerce)
