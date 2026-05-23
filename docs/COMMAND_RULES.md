# Command Safety Rules

## NEVER Execute Destructive Commands

**Rule: Never use `rm -rf` or any other destructive file deletion command.**

### Why This Rule Exists
- Accidental deletion of critical files or directories
- Permanent data loss with no recovery
- Unintended deletion when paths are misconfigured

### Safe File Removal Methods

Files must be removed by:

1. **Not committing in the first place**
   - Use `.gitignore` to exclude unwanted files
   - Files not in git cannot be accidentally deployed or committed

2. **Resetting**
   - `git reset` to revert files to previous committed state
   - `git checkout -- <file>` to discard local changes

3. **Reverting**
   - `git revert <commit>` to safely undo a commit
   - Creates a new commit that undoes changes

### Destructive Command Examples to Avoid

| Command | Why It's Dangerous | Safe Alternative |
|---------|-------------------|------------------|
| `rm -rf` | Permanent deletion | Not committing + git reset |
| `rm -f` | Force deletion | `git checkout -- <file>` |
| `rm -r` | Recursive deletion | `git reset` |
| `mv` to delete location | Data loss risk | Use `git mv` for renames |

---

## Language-Specific Isolation Rules

### Python/Pip

**Rule: Always use a virtual environment.**

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate

# Install packages (to venv, not global)
pip install <package>

# Deactivate when done
deactivate
```

**Alternatives:**
- **Poetry** - Complete dependency management with isolated environments
- **uv** - Ultra-fast Python package installer
- **Pipenv** - Virtualenv + pip management combined

---

### Node.js/JavaScript (npm/yarn)

**Rule: Never use `sudo npm install -g`. Always use local dependencies.**

```bash
# Initialize project
npm init -y

# Install local dependency
npm install <package>

# Install dev dependency
npm install --save-dev <package>

# Run local binary (not global)
npm run <script>
npx <command>
```

**Why Local?**
- Avoids version conflicts between projects
- Ensures reproducible builds (package-lock.json)
- No permission issues

**When Global Install Is Needed:**
```bash
# Use nvm (Node Version Manager) to manage versions
# Install specific Node.js version locally
nvm install <version>
nvm use <version>

# For CLI tools, install locally and use npx instead:
npm install -D <cli-tool>
npx <cli-tool>  # runs local version
```

---

### Ruby (Bundler)

**Rule: Always use Bundler with a project-specific Gemfile.**

```bash
# Initialize project with Gemfile
bundle init

# Add gem to Gemfile
bundle add <gem-name>

# Install dependencies
bundle install

# Run with bundle exec
bundle exec <command>
```

**Alternatives:**
- **rbenv** - Ruby version management (per-project)
- **RVM** - Ruby environment manager with gemsets

---

### Java (Maven/Gradle)

**Rule: Use the build tool's dependency management. Never `sudo apt install` for project deps.**

**Maven:**
```bash
# Add dependency to pom.xml
mvn dependency:get -Dartifact=<groupId>:<artifactId>:<version>

# Build (dependencies downloaded to local .m2 repo)
mvn clean install
```

**Gradle:**
```bash
# Add dependency to build.gradle
gradle dependencies

# Build (dependencies downloaded to local .gradle dir)
./gradlew build
```

**Use SDKMAN for Java versions:**
```bash
# Install specific Java version
sdk install java <version>
sdk use java <version>
```

---

### Go (Go Modules)

**Rule: Always use Go Modules for dependency management.**

```bash
# Initialize module (creates go.mod)
go mod init <module-name>

# Add dependency (automatically added to go.mod/go.sum)
go get <package>@<version>

# Build
go build
```

**Avoid:**
- `go get` without modules (uses GOPATH)
- Global installation of packages

---

### Rust (Cargo)

**Rule: Always use Cargo for dependencies (Cargo.toml).**

```bash
# Initialize project
cargo new <project-name>
cargo init  # in existing directory

# Add dependency to Cargo.toml
cargo add <package>@<version>

# Build
cargo build
```

**Use rustup for Rust versions:**
```bash
# Install specific Rust version
rustup install <toolchain>
rustup default <toolchain>
```

---

### PHP (Composer)

**Rule: Always use Composer for dependencies.**

```bash
# Initialize project
composer init

# Add dependency
composer require <package>

# Install from composer.json
composer install

# Dev dependencies
composer require --dev <package>
```

**Alternatives:**
- **Docker** - Isolated PHP environments
- **Venv-like tools** - phpenv, phpvenv (less common)

---

### Prefer Sandboxed/Containerized Execution

When possible, use:
- **Docker** - Containerized execution (all languages)
- **Poetry** - Python isolated environments
- **nvm** - Node.js version management
- **rbenv** - Ruby version management
- **sdkman** - Java SDK management
- **rustup** - Rust toolchain management

This ensures:
- Reproducible builds across environments
- No interference with system packages
- Clear dependency tracking
- Language-specific version isolation

---

## Summary

| Rule | Action |
|------|--------|
| No `rm -rf` | Use git reset/revert/not committing |
| No global pip installs | Always use virtual environment |
| Prefer isolation | Use Docker, Poetry, or venv |

**When in doubt: Commit first, then reset/revert if needed.**