# Applications Basics

> [!NOTE]
> How an application becomes a running service: identify its runtime, install dependencies, build and test it, package a versioned artifact, then deploy and troubleshoot it. Covers Java, Node.js and Python from a DevOps point of view.

## Introduction

### Why DevOps engineers need this
- The focus is not advanced coding but how applications are developed, built, deployed and troubleshot.
- The course uses the three most popular non-database, non-markup languages from the Stack Overflow 2019 survey: **JavaScript** (server side via Node.js), **Python** and **Java**.

![image](../asset/applications/languages.jpg)

### Compiled and interpreted execution

The lecture splits languages into compiled (Java, C, C++) and interpreted (Python, Node.js, Ruby, Perl).

![image](../asset/applications/execution-models.jpg)

> [!NOTE]
> This split describes an execution workflow, not a strict division between languages. Runtimes may combine compilation, interpretation and just-in-time (JIT) compilation.

| **Ecosystem** | **Typical execution path** | **Deployment implication** |
| --- | --- | --- |
| C / C++ | Source → native executable | Match operating system, CPU architecture and native libraries |
| Java | `.java` → `.class` bytecode → JVM | Match the target Java version and runtime dependencies |
| Python (CPython) | `.py` → bytecode → interpreter | Provide a compatible Python interpreter and packages |
| JavaScript on Node.js | Source → V8 execution, including JIT | Provide the required Node.js runtime and dependencies |
- Java compilation produces JVM bytecode, not a native machine-code executable.
- CPython compiles source to bytecode internally (`.pyc`) and runs it on the Python virtual machine; no manual compile step is needed. Imported modules may have cached bytecode under `__pycache__/`; these caches are not a complete deployment artifact.
- Cross-platform source or bytecode still depends on runtime compatibility. Native extensions, operating-system APIs and architecture-specific libraries can limit portability.

Compiled example (Java):

``` bash
javac MyClass.java    # produces MyClass.class
java MyClass          # prints: Hello World
```

Interpreted example (Python):

``` bash
python main.py        # prints: Hello World
```

### Identify the application before building

``` bash
ls -la
git status
java -version
javac -version
node --version
npm --version
python3 --version
```

Read the README and CI configuration for the supported runtime and build command. Version numbers in the lecture screenshots describe the recording, not the version to install today.

### Packages, modules and libraries

Developers reuse modules and libraries for HTTP, filesystems, math, OS access, logging, security, networking, authentication and database access. Dependencies can have their own dependencies, called transitive dependencies. Managing them well (npm for Node.js, pip for Python, Maven/Gradle for Java) prevents build and deploy failures.

![image](../asset/applications/libraries.jpg)

| **Ecosystem** | **Project metadata** | **Dependency installation or build** |
| --- | --- | --- |
| Maven | `pom.xml` | `./mvnw verify` or `mvn verify` |
| Gradle | `build.gradle` / `build.gradle.kts` | `./gradlew build` |
| Ant | `build.xml` | `ant TARGET` |
| Node.js | `package.json`, `package-lock.json` | `npm ci` |
| Python | `pyproject.toml`, often `requirements.txt` | `python -m pip install -r requirements.txt` |

Use the project's committed dependency files and tool wrappers. A manifest states dependency requirements; a lockfile records resolved versions. A requirements file is only as reproducible as the versions and transitive dependencies it pins.

### Where these pieces fit in DevOps

| **Component** | **Purpose** | **Example** |
| --- | --- | --- |
| Version control | Source code management | `git clone https://repository` |
| Build automation | Compile source and run tests | `mvn package`, `npm run build` |
| Package management | Dependency management | `pip install package-name` |
| Deployment pipelines | Automated build, test and deploy | Jenkins, GitLab CI/CD |
| Containerization | Package applications for deployment | Docker, Kubernetes |

## Java Introduction

### Overview
- Free, open source, large community; used for desktop, mobile and web applications.
- Versions before 9 were numbered `1.5`, `1.6`, `1.7`, `1.8`; from 9 onwards: `9`, `10`, `11`, ...
- Many enterprises still run Java 8 because of compatibility breaks in Java 9 and licensing changes.

![image](../asset/applications/java-overview.jpg)

### Install from a tarball (lab example)

``` bash
wget https://download.java.net/.../openjdk-13.0.2_linux-x64_bin.tar.gz
tar -xvf openjdk-13.0.2_linux-x64_bin.tar.gz
/opt/jdk-13/bin/java -version
ls jdk-13.0.2/bin          # java, javac, jar, javadoc, jshell, jlink, ...
```

> [!NOTE]
> The version is from the recording. Prefer the distribution's package manager or a current vendor build.

### JVM, JRE and JDK

| **Component** | **Role** |
| --- | --- |
| JVM | Executes Java bytecode |
| JRE | Runtime concept: JVM plus libraries and supporting files; `java` is the application loader |
| JDK | Runtime plus development tools: `javac` (compiler), debugger, `javadoc`, `jar` |
- Before Java 9 the JDK and JRE were shipped separately; to only run an app, installing the JRE was enough.

![image](../asset/applications/jdk-before-9.jpg)
- From Java 9 the JDK includes the runtime, and modules were introduced. This did not make every vendor's JDK and JRE distribution identical; runtime-only options depend on the vendor and version, and projects may create custom runtime images (`jlink`).

![image](../asset/applications/jdk-after-9.jpg)

Use a JDK to build Java applications; deployment needs a compatible runtime.

### Check the active Java

``` bash
java -version
javac -version
command -v java
command -v javac
printf '%s\n' "$JAVA_HOME"
```

`JAVA_HOME` should point to the selected JDK root, not its `bin` directory. Check that the build tool uses the intended JDK with `mvn -version` or `./gradlew --version`.

## Java Build and Packaging

### Compile and run

Save as `MyClass.java`:

``` java
public class MyClass {
    public static void main(String[] args) {
        System.out.println("Hello World");
    }
}
```

``` bash
javac MyClass.java        # Produces MyClass.class
java -cp . MyClass        # Runs the class; omit the .class suffix
javap -c MyClass          # Show the JVM bytecode instructions
```
- The public class name must match the source filename.
- The classpath tells the JVM where to find classes and libraries.
- Bytecode is portable to any platform with a compatible JVM ("compile once, run anywhere").

### Package a runnable JAR

| **Format** | **Contents and use** |
| --- | --- |
| JAR | Classes, resources and metadata; may be a library or an executable application |
| WAR | Java web application, often deployed to a servlet container such as Tomcat |
| Fat / uber JAR | Application plus bundled dependencies or a framework-specific loader |

``` bash
# Modern long options
jar --create --file MyApp.jar --main-class MyClass MyClass.class
jar --list --file MyApp.jar
java -jar MyApp.jar

# Short forms from the lecture
jar cf  MyApp.jar MyClass.class Service1.class            # no entry point
jar cfe MyApp.jar MyClass MyClass.class Service1.class    # e = entry point
jar cfm MyApp.jar manifest.txt -C build/ .                # m = custom manifest
```

Custom manifest (`manifest.txt`):

``` text
Manifest-Version: 1.0
Main-Class: MyClass
```
- `--main-class` / `e` records the entry point in `META-INF/MANIFEST.MF`. A JAR without `Main-Class` cannot be run with `java -jar`. See the [JAR tool reference](https://docs.oracle.com/en/java/javase/21/docs/specs/man/jar.html).
- An ordinary JAR does not bundle external libraries. Provide them via the manifest `Class-Path`, `-cp`/`--class-path`, or build a fat JAR, following the project's packaging configuration.

![image](../asset/applications/java-packaging.jpg)

### Generate documentation

``` bash
javadoc -d doc MyClass.java     # HTML API docs in ./doc
```

### Automate builds

Bigger projects add multi-module compiles, unit/integration tests, linting, security scans, signing and publishing to artifact repositories. Build tools make this repeatable and CI-friendly.

| **Tool** | **Configuration** | **What to recognize** |
| --- | --- | --- |
| Ant | `build.xml` | Explicit XML targets such as `compile`, `jar` and `docs`; fine-grained control, legacy projects |
| Maven | `pom.xml` | Convention over configuration: standard lifecycle, dependencies, plugins, project coordinates |
| Gradle | `build.gradle` / `build.gradle.kts` | Groovy/Kotlin DSL, plugin-based tasks, project wrapper, incremental and multi-module builds |

Minimal Ant `build.xml` (targets declare their dependencies):

``` xml
<project name="Ant" default="main" basedir=".">
    <target name="compile">
        <javac srcdir="/app/src" destdir="/app/build" includeantruntime="false" />
    </target>
    <target name="docs" depends="compile">
        <javadoc sourcepath="/app/src" destdir="/app/docs" />
    </target>
    <target name="jar" depends="compile">
        <jar basedir="/app/build" destfile="/app/dist/MyApp.jar">
            <manifest>
                <attribute name="Main-Class" value="MyClass" />
            </manifest>
        </jar>
    </target>
    <target name="main" depends="compile,jar,docs" />
</project>
```

Minimal Gradle (Groovy DSL) application:

``` groovy
plugins {
    id 'java'
    id 'application'
}

application {
    mainClass = 'MyClass'
}
```

> [!NOTE]
> The lecture uses the older `apply plugin:` / `mainClassName` syntax; current Gradle uses the `plugins {}` and `application { mainClass }` blocks shown above.

Maven coordinates identify an artifact through `groupId`, `artifactId` and `version`. A project with `<packaging>pom</packaging>` can aggregate modules and need not produce a runnable JAR itself.

``` bash
# Maven: use ./mvnw instead of mvn when the repository supplies a wrapper
mvn test
mvn package
mvn verify
mvn install
mvn dependency:tree

# Gradle: wrapper selects the project's Gradle version
./gradlew tasks
./gradlew build
./gradlew run             # Requires the application plugin/task

# Ant: target names depend on build.xml
ant -projecthelp
ant                       # runs the default target
ant compile jar
```
- Maven lifecycle phases run preceding phases: `package` includes compilation and unit tests, `verify` adds configured verification checks, and `install` copies artifacts into the local Maven repository. `install` does not deploy the application to a server.
- Maven commonly writes artifacts to `target/`; Gradle Java builds commonly use `build/libs/`.

![image](../asset/applications/java-summary.jpg)

## NodeJS Introduction

### Background
- Early web pages were static HTML with a few images and little CSS. JavaScript made pages interactive and led to client-side frameworks (jQuery, AngularJS, React, Vue, Ember, Backbone), while back ends stayed in Java, Python or Ruby.
- Node.js runs JavaScript on the server, so a full stack can be written in one language.

![image](../asset/applications/early-web.jpg)

### Runtime
- Node.js is a JavaScript **runtime**, not a framework. Express is an example of a web framework that runs on Node.js.
- Free, open source, cross-platform (Windows, Linux, Unix, macOS).
- Its non-blocking I/O model handles many concurrent connections; CPU-heavy synchronous JavaScript can still block the event loop.

![image](../asset/applications/node-overview.jpg)

### Install and verify

On Linux, the [NodeSource distributions](https://github.com/nodesource/distributions) provide packages for Debian, Ubuntu, RHEL, CentOS and Fedora (add the repository, then install `nodejs` with the package manager).

![image](../asset/applications/node-installation.jpg)

``` bash
node --version
npm --version
```

### Run a script

Save as `add.js`:

``` javascript
const add = (a, b) => a + b;
console.log("Addition: " + add(10, 5));
```

``` bash
node add.js        # Addition: 15
```

## Node JS NPM

### npm basics
- npm (Node Package Manager) is installed with Node.js and installs packages from [npmjs.com](https://www.npmjs.com).
- Good package management prevents dependency errors, missing libraries and version mismatches at deploy time.

``` bash
npm -v
npm search file              # find packages
npm install file             # installs into ./node_modules
```

Each installed package has its own `package.json` (name, version, author, license, `main` entry file, repository URL). Read it when troubleshooting compatibility.

### Project files and scripts

| **File or directory** | **Purpose** |
| --- | --- |
| `package.json` | Scripts, metadata, runtime requirements and dependency ranges |
| `package-lock.json` | Resolved npm dependency tree for repeatable installation |
| `node_modules/` | Installed packages; usually excluded from Git |
| `dist/` or `build/` | Build output, if the project generates it |

Minimal `package.json` for an application whose entry file is `app.js`:

``` json
{
  "name": "example-app",
  "version": "1.0.0",
  "private": true,
  "type": "commonjs",
  "scripts": {
    "start": "node app.js"
  },
  "dependencies": {
    "express": "^4.18.0"
  }
}
```
- `dependencies` lists runtime packages; `devDependencies` lists tools for development, builds or tests. Build tools may be required before producing the runtime artifact.
- Version ranges: `^1.18.2` allows minor/patch updates, `~1.4.3` allows patch updates only. Keeping these accurate keeps behaviour consistent across environments.

### Install and inspect packages

``` bash
npm install express          # Adds a runtime dependency
npm install --save-dev eslint
npm uninstall express
npm ls --depth=0
npm explain express
npm run                      # Lists available scripts
npm start
```

For an existing project with a committed lockfile:

``` bash
npm ci
npm test                     # If the project defines a test script
npm run build                # If the project defines a build script
```

> [!NOTE]
> `npm ci` deletes and replaces the existing `node_modules`. It requires a lockfile matching `package.json` and never updates dependency files.

Use `npm ci --omit=dev` when installing runtime dependencies after the build stage. See [npm ci documentation](https://docs.npmjs.com/cli/v11/commands/npm-ci/).

### Local vs global installation
- `npm install PKG` installs locally into the project's `node_modules`; use this for application libraries.
- `npm install -g PKG` installs system-wide; use it for command-line tools, not for libraries the app imports.

``` javascript
const file = require("file");
file.mkdirs("/tmp/dir1");
```

### Built-in modules and module lookup

``` javascript
const fs = require('node:fs');      // Built into Node.js
const express = require('express'); // Project dependency
```
- Built-in modules such as `node:fs`, `node:http` and `node:os` ship inside the Node.js runtime and need no npm installation. They are distinct from npm's own dependencies on disk (for example under `/usr/lib/node_modules/npm/node_modules/`).
- External modules (Express, React, debug, ...) are installed with npm and listed in `package.json`.
- CommonJS resolves package imports through nearby `node_modules` directories and their ancestors; a global npm installation is not a reliable fallback for application imports. See [Node.js module resolution](https://nodejs.org/api/modules.html).

``` bash
node -p "require.resolve('express')"
node -p "module.paths"
npm root
npm root -g
```

Node.js supports both CommonJS and ES modules; check file extensions and the `type` field before mixing `require` and `import`.

> [!NOTE]
> The lecture says Node falls back to the global module path and that built-in modules live in `/usr/lib/node_modules`; both are inaccurate, as described above.

## Python Introduction

### Overview
- Free, open source, cross-platform; widely used for web apps, data science, machine learning and AI.
- Download from the [official Python downloads page](https://www.python.org/downloads/) or use the OS package manager.

![image](../asset/applications/python-overview.jpg)

### Python 2 vs Python 3
- Python 3 (since 2008) is the only supported line. Python 2 reached end of support in January 2020; the lecture's 2010 date is incorrect. See [Python 2 retirement](https://www.python.org/doc/sunset-python-2/).
- Code written for Python 2 needs a Python 2 interpreter; both can be installed side by side (`python2`, `python3`).
- If only `python` exists, check what it points to with `python -V`.

![image](../asset/applications/python-download.jpg)

``` bash
yum install python36        # lecture example (CentOS); package names vary by distro
python3 -V
python3                     # interactive interpreter; leave with exit()
```

### Interpreter and isolated environment

``` bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python --version
python -m pip --version
```

A virtual environment isolates application packages. Using `python -m pip` ties installation to that interpreter. Install the distribution's venv/pip support packages if these components are missing. See [Python virtual environments](https://docs.python.org/3/tutorial/venv.html).

### Run a program

Save as `main.py`:

``` python
def print_message():
    print("Hello World")

if __name__ == "__main__":
    print_message()
```

``` bash
python main.py
deactivate
.venv/bin/python main.py    # Activation is optional with an explicit path
```

## Python PIP

### pip and interpreter versions
- pip is installed with Python. Each interpreter has its own pip (`pip2`, `pip3`); `pip -V` shows which Python a `pip` belongs to.
- Using the wrong pip installs libraries into the wrong environment. Prefer `python -m pip` inside a virtual environment.

``` bash
pip3 -V
# pip 9.0.3 from /usr/lib/python3.6/site-packages (python 3.6)
```

### Manage dependencies

Run these commands inside the virtual environment:

``` bash
python -m pip install flask
python -m pip install -r requirements.txt
python -m pip show flask          # version, Location, Requires
python -m pip list
python -m pip check
python -m pip install --upgrade flask
python -m pip uninstall flask
```

Use project-approved versions. An intentional upgrade changes the environment; test it and update the dependency files before deployment. `pip check` identifies incompatible or missing declared dependencies.

### requirements.txt

``` text
Flask==0.10.1
Jinja2==2.7.3
MarkupSafe==0.23
Werkzeug==0.9.6
requests==2.3.0
gunicorn==18.0
```

``` bash
python -m pip freeze        # Prints installed versions
```

Pinned versions (`package==VERSION`) let every developer recreate the same environment with one command. Pin transitive dependencies too when repeatability matters. `pip freeze` describes the current environment; it does not decide which packages the project actually needs.

### Import paths and site-packages

Each interpreter has its own `site-packages` directory (the lecture shows `/usr/lib64/python2.7/site-packages` and `/usr/lib/python3.6/site-packages`). Python searches `sys.path` when importing modules; if an import fails, check whether the package went to another interpreter.

``` bash
python -c "import sys; print(sys.executable); print(sys.path)"
python -m pip show flask
python -c "import flask; print(flask.__file__)"
```

Package locations vary with the interpreter, virtual environment, operating system and install method. Inspect the active environment rather than assuming a fixed `/usr/lib/.../site-packages` path.

### Packaging formats

| **Item** | **Purpose** |
| --- | --- |
| `pyproject.toml` | Project metadata and build-system configuration |
| `requirements.txt` | Installation requirements for an environment |
| `.whl` (wheel) | Built distribution installed by pip |
| Source distribution (`.tar.gz`) | Source archive that may require a build |
| `.egg` / `easy_install` | Legacy format and installer (setuptools); avoid |

``` bash
python -m pip install ./dist/example_app-1.0.0-py3-none-any.whl
```

The filename above is illustrative; use the artifact produced by the project. Wheels with native extensions must match supported interpreter and platform tags.

## Further Notes

### Application lifecycle

``` text
Source code in Git
  → install dependencies
  → compile or prepare application
  → run tests
  → package a versioned artifact
  → deploy with environment-specific configuration
  → verify health and monitor logs
```

A DevOps engineer needs to know what each step consumes and produces. CI automates integration checks and builds; delivery pipelines promote tested artifacts between environments. Continuous deployment also automates release to production.

| **Concept** | **Meaning** | **Examples** |
| --- | --- | --- |
| Source code | Human-readable application instructions | `.java`, `.js`, `.py` |
| Runtime | Software required to execute the application | JVM, Node.js, Python |
| Dependency | Reusable code the application needs | Java libraries, Express, Flask |
| Build | Steps that prepare source for distribution | Compile, bundle, generate resources |
| Artifact | Versioned output you can deploy | JAR, WAR, wheel, container image |
| Configuration | Settings that vary by environment | Port, database address, feature flags |

Build an artifact once and promote the same version through testing and production. Record its source commit, runtime requirements and dependency versions. Docker packages an application and runtime into an image; Kubernetes orchestrates containers.

### From build output to a service

Before deployment, identify the artifact, entry command, runtime version, working directory, configuration, listening port, and required database or external services. Keep credentials outside the source repository.

Run long-lived applications under a process supervisor or container platform. See *Linux Basics → Services* for systemd setup and *Networking Basics → Further Notes → Troubleshooting workflow* for connectivity checks.

### Common failures

| **Symptom** | **First checks** |
| --- | --- |
| `java` works but `javac` is missing | JDK installation and `PATH` |
| `UnsupportedClassVersionError` | Build bytecode target versus deployed Java runtime |
| `no main manifest attribute` | JAR manifest and correct executable artifact |
| `ClassNotFoundException` | Classpath, dependency packaging and entry class |
| `Cannot find module` | Project directory, local dependencies and module resolution |
| npm lockfile mismatch | Update and commit matching dependency files during development |
| Python `ModuleNotFoundError` | Active interpreter, venv, pip location and `sys.path` |
| Native dependency fails to load | CPU architecture, OS libraries, runtime ABI |
| Works manually but fails as a service | Service user, working directory, environment and file access |

Read the first relevant build or startup error before retrying. Distinguish a failed build from a process that starts but cannot reach its dependencies.

### Quick reference

| **Task** | **Java** | **Node.js** | **Python** |
| --- | --- | --- | --- |
| Version | `java -version` | `node --version` | `python3 --version` |
| Project metadata | `pom.xml` / Gradle files | `package.json` | `pyproject.toml` |
| Dependencies | Build-tool configuration | `npm ci` | `python -m pip install -r requirements.txt` |
| Build | `mvn package` / `./gradlew build` | `npm run build` if defined | Project-specific; optional wheel build |
| Run | `java -jar app.jar` | `npm start` / `node app.js` | `.venv/bin/python main.py` |
| Inspect packages | `mvn dependency:tree` | `npm ls --depth=0` | `python -m pip list` |

> [!NOTE]
> Lecture images are KodeKloud originals stored under `asset/applications/`. Rankings, version lists and installation screens in them are historical.

## Sources
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Introduction](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Introduction)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Java-Introduction](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Java-Introduction)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Java-Build-and-Packaging](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Java-Build-and-Packaging)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/NodeJS-Introduction](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/NodeJS-Introduction)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Node-JS-NPM](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Node-JS-NPM)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Python-Introduction](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Python-Introduction)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Python-PIP](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Applications-Basics/Python-PIP)
- [KodeKloud documentation index](https://notes.kodekloud.com/llms.txt)
- [DevOps Pre-Requisite course index](https://notes.kodekloud.com/_llms/beta/courses/dev-ops-pre-requisite-course.md)
- [JAR tool reference](https://docs.oracle.com/en/java/javase/21/docs/specs/man/jar.html)
- [npm ci documentation](https://docs.npmjs.com/cli/v11/commands/npm-ci/)
- [Node.js module resolution](https://nodejs.org/api/modules.html)
- [Python 2 retirement](https://www.python.org/doc/sunset-python-2/)
- [Python virtual environments](https://docs.python.org/3/tutorial/venv.html)
- Images: KodeKloud lesson images, kept with their original content and attribution.
