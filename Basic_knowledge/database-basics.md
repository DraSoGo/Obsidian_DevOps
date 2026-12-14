# Database Basics

> [!NOTE]
> Applications store data in SQL (tables) or NoSQL (documents) databases. A DevOps engineer installs and secures the database server, and troubleshoots how applications connect to it; MySQL and MongoDB are the examples.

## Introduction

### Why it matters for DevOps
- Operations engineers deploy and manage database servers; developers write the applications that use them.
- Typical DevOps tasks: deploy a database, wire the application to it, and fix connectivity problems.
- Popular SQL databases: MySQL, PostgreSQL, Microsoft SQL Server. Popular NoSQL: MongoDB, Redis, DynamoDB, Cassandra, Elasticsearch.

### SQL vs NoSQL
- **SQL**: data in tables of rows and columns with a fixed schema. Adding a field (salary, grade) adds a column for every row, often leaving many empty cells.
- **NoSQL (document)**: each record is a self-contained JSON-like document in a collection; documents can have different fields without affecting each other.

``` json
{ "name": "Dave Smith", "age": 34, "location": "New York", "salary": 4000, "organization": "ACME" }
{ "name": "Aryan Kumar", "age": 10, "location": "New York", "Grade": "A" }
```

| **Feature** | **SQL** | **NoSQL (document)** |
| --- | --- | --- |
| Data model | Tables (rows, columns) | Documents (JSON-like) in collections |
| Schema | Predefined, rigid | Dynamic, flexible |
| Query language | SQL | Database-specific (e.g. MongoDB Query Language) |
| Typical use | Structured data, transactions | Semi-structured or changing data, horizontal scale |

> [!NOTE]
> JSON is worth knowing well: it is used by document databases and by many application configuration files.

### Same query, two databases

``` sql
SELECT * FROM persons WHERE age > 10;
```

``` javascript
db.persons.find({ age: { $gt: 10 } })
```

## MySQL

### Overview
- Open-source SQL database known for speed and reliability; Community (free) and commercial Enterprise editions.
- Default port **3306**. Service name `mysqld`, log `/var/log/mysqld.log`.

### Install and start (RHEL/CentOS lab)

``` bash
wget https://dev.mysql.com/get/mysql80-community-release-el7-3.noarch.rpm
rpm -ivh mysql80-community-release-el7-3.noarch.rpm
yum install mysql-server
systemctl start mysqld
systemctl status mysqld
```

> [!NOTE]
> Repository package names are from the recording; check [https://dev.mysql.com/downloads/](https://dev.mysql.com/downloads/) for the current one.

### Logs and first login

On first start MySQL writes a temporary root password to the log, along with version and port.

``` bash
grep 'temporary password' /var/log/mysqld.log
mysql -u root -p               # prompts for the password
```

> [!NOTE]
> Avoid `mysql -u root -pPASSWORD`: a password on the command line is visible in shell history and the process list.

``` sql
ALTER USER 'root'@'localhost' IDENTIFIED BY 'NewStrongPassword';
```

Then run `mysql_secure_installation` from the shell for further hardening.

### Databases and tables

``` sql
SHOW DATABASES;                -- information_schema, mysql, performance_schema, sys
CREATE DATABASE school;
USE school;

CREATE TABLE persons (
  Name VARCHAR(255),
  Age INT,
  Location VARCHAR(255)
);

INSERT INTO persons VALUES ("John Doe", 45, "New York");
SELECT * FROM persons;
SHOW TABLES;
```

### Users and privileges

Do not let applications connect as root; create dedicated users with the least privilege they need. A MySQL user is `'name'@'host'`.

``` sql
CREATE USER 'john'@'localhost'    IDENTIFIED BY 'StrongPass!';   -- local only
CREATE USER 'john'@'192.168.1.10' IDENTIFIED BY 'StrongPass!';   -- one remote host
CREATE USER 'john'@'%'            IDENTIFIED BY 'StrongPass!';   -- any host

GRANT SELECT ON school.persons TO 'john'@'%';
GRANT SELECT, UPDATE ON school.persons TO 'john'@'%';
GRANT SELECT, UPDATE ON school.* TO 'john'@'%';
SHOW GRANTS FOR 'john'@'%';
```

> [!NOTE]
> `GRANT ALL PRIVILEGES ON *.* TO 'john'@'%';` gives full control of every database from any host. Use only when truly required.

| **Privilege scope** | **Syntax** |
| --- | --- |
| One table | `school.persons` |
| All tables in a database | `school.*` |
| Everything | `*.*` |

## MongoDB

### Overview
- NoSQL document database: JSON-like **documents** → **collections** → **databases**; one server hosts many databases.
- Community (free) and Enterprise editions; also offered as managed cloud service MongoDB Atlas.
- Service `mongod`, default port **27017**, config `/etc/mongod.conf`, log `/var/log/mongodb/mongod.log`.

### Install (yum)

Create `/etc/yum.repos.d/mongodb-org-4.2.repo`:

``` ini
[mongodb-org-4.2]
name=MongoDB Repository
baseurl=https://repo.mongodb.org/yum/redhat/$releasever/mongodb-org/4.2/x86_64/
gpgcheck=1
enabled=1
gpgkey=https://www.mongodb.org/static/pgp/server-4.2.asc
```

``` bash
yum install mongodb-org
systemctl start mongod
systemctl status mongod
cat /var/log/mongodb/mongod.log     # version, "waiting for connections on port 27017"
```

> [!NOTE]
> 4.2 is the lecture's version; use the current repository from the MongoDB docs.

### Configuration

``` yaml
systemLog:
  destination: file
  logAppend: true
  path: /var/log/mongodb/mongod.log
storage:
  dbPath: /var/lib/mongo
net:
  port: 27017
  bindIp: 127.0.0.1
```
- `bindIp: 127.0.0.1` accepts only local connections, a safe default. Change it to allow remote application servers.
- Access control is **off** by default. Enable authentication before exposing MongoDB beyond localhost.

### mongo shell basics

The shell is JavaScript-based (`mongo` in older releases, `mongosh` in current ones).

``` javascript
show dbs
use school                          // create or switch database
db                                  // current database
db.createCollection("persons")
db.persons.insert({ "name": "John Doe", "age": 45, "location": "New York", "salary": 5000 })
db.persons.find()
db.persons.find({ "name": "John Doe" })
```
- Every document gets an automatic `_id` (`ObjectId`).
- Current drivers and `mongosh` use `insertOne()` / `insertMany()` instead of the legacy `insert()`.

### SQL to MongoDB terms

| **SQL** | **MongoDB** |
| --- | --- |
| Database | Database |
| Table | Collection |
| Row | Document |
| Column | Field |

## Sources
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Database-Basics/Introduction](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Database-Basics/Introduction)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Database-Basics/MySQL](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Database-Basics/MySQL)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Database-Basics/MongoDB](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Database-Basics/MongoDB)
- [MySQL documentation](https://dev.mysql.com/doc/)
- [MongoDB manual](https://www.mongodb.com/docs/manual/)
