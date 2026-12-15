# uv cheatsheet 📘

**Description:**  
A comprehensive cheatsheet and guide for `uv`, an extremely fast, Rust‑based Python packaging and project manager from Astral. It aims to replace tools like pip, Poetry, venv, pipx, pyenv, and more. Ideal for teams and self‑hosted workflows.

---

## 📑 Table of Contents

- [🚀 Installation](#-installation)
- [📁 Project Management](#-project-management)
- [📦 Dependency Management](#-dependency-management)
- [🧪 Environment & Scripts](#-environment--scripts)
- [🛠 Global Tools (`pipx`‑like)](#-global-tools-pipxlike)
- [📦 Building & Publishing](#-building--publishing)
- [🐳 Docker Usage](#-docker-usage)
- [⚙ CI / CD (GitHub Actions)](#-ci--cd-github-actions)
- [📋 Summary Table](#-summary-table)
- [📚 Links & Resources](#-links--resources)

---

## 🚀 Installation

### Stand‑alone installer (recommended)

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows PowerShell
powershell -c \"irm https://astral.sh/uv/install.ps1 | iex\"
```

[🔝 Back to top](#-table-of-contents)

### Other options:

- **PyPI**:

```bash
    pipx install uv
    # or
    pip install uv
```

- **Homebrew** (macOS):

```bash
  brew install uv
```

- **WinGet** (Windows):

```powershell
  winget install --id=astral-sh.uv -e
```

- **Cargo**:

```bash
  cargo install --git https://github.com/astral-sh/uv uv
```

- **Docker image**:

```bash
  docker pull ghcr.io/astral-sh/uv
```

**Upgrading:**

- Standalone: `uv self update`
- pip: `pip install --upgrade uv`

[🔝 Back to top](#-table-of-contents)

### ⭐ Shell autocompletion

```bash
# Bash
echo 'eval \"$(uv generate-shell-completion bash)\"' >> ~/.bashrc

# Zsh
echo 'eval \"$(uv generate-shell-completion zsh)\"' >> ~/.zshrc

# Fish
uv generate-shell-completion fish | source > ~/.config/fish/completions/uv.fish

# PowerShell
Add-Content -Path $PROFILE -Value '(& uv generate-shell-completion powershell | Out-String)'
```

[🔝 Back to top](#-table-of-contents)

---

## 📁 Project Management

### Initialize a new project:

```bash

uv init <project_name>

# or inside existing folder:

    cd project; uv init

```

[🔝 Back to top](#-table-of-contents)

### Specify Python version:

```bash
uv init --python 3.11

```

Later pin version:

```bash
uv python pin 3.12
```

[🔝 Back to top](#-table-of-contents)

---

## 📦 Dependency Management

- **Add package(s)**:

```bash
  uv add <pkg>
  uv add --dev <pkg>
  uv add -r requirements.txt
```

- **Upgrade dependencies**:

```bash
  uv update
  uv add <pkg> --upgrade-package <pkg>
```

- **Remove package**:

```bash
  uv remove <pkg>
```

- Add from git:

```bash
  uv add \"name @ git+https://...\"
```

- Configure custom index in `pyproject.toml` under `[tool.uv.index]`

[🔝 Back to top](#-table-of-contents)

---

## 🧪 Environment & Scripts

- Run scripts:

```bash
  uv run <script>.py
  uv run <command> [args]
```

- Check status:

```bash
  uv status
```

- Activate manually:

```bash
    source .venv/bin/activate
```

- **Note**: `uv` auto-detects `.venv` — activation isn’t mandatory for commands.

Custom `.venv` path:

```bash
export UV_PROJECT_ENVIRONMENT=/path/to/venv
```

[🔝 Back to top](#-table-of-contents)

---

## 🛠 Global Tools (`pipx`‑like)

- Install/uninstall tools globally:

```bash
  uv tool install black
  uv tool uninstall flake8
```

- List installed tools:

```bash
  uv tool list
```

- Run ephemeral tool:

```bash
  uvx <tool> [args...]
```

(Alias for `uv tool run`)

[🔝 Back to top](#-table-of-contents)

---

## 📦 Building & Publishing

- Build project distributions:

```bash
  uv build # both sdist & wheel
  uv build --wheel # wheel only
  uv build --sdist # source only
```

- Publish to PyPI (or custom index):

```bash
  uv publish
  uv publish --index <index_name>
```

Index configuration via `pyproject.toml` under `[tool.uv.index]`

[🔝 Back to top](#-table-of-contents)

---

## 🐳 Docker Usage

### Example image usage:

```bash

docker run --rm -it ghcr.io/astral-sh/uv:debian uv --help

```

Available base tags include distroless, Alpine, Debian, Python images.

[🔝 Back to top](#-table-of-contents)

---

## ⚙ CI / CD (GitHub Actions)

Use `astral-sh/setup-uv@v3` action:

```yaml
- uses: astral-sh/setup-uv@v3
  with:
  version: \"latest\" # or specific version or semver range
```

Supports caching, checksum validation, local cache path, GitHub token integration.

[🔝 Back to top](#-table-of-contents)

---

## 📋 Summary Table

| Area                 | Command(s)                                     |
| -------------------- | ---------------------------------------------- |
| Init project         | `uv init [--python X]`                         |
| Pin Python version   | `uv python pin <version>`                      |
| Add dependency       | `uv add ...`                                   |
| Upgrade dependencies | `uv update` / `uv add <pkg> --upgrade-package` |
| Remove dependency    | `uv remove <pkg>`                              |
| Run script/command   | `uv run ...`                                   |
| Check status         | `uv status`                                    |
| Global tool install  | `uv tool install ...`, `uvx ...`               |
| Build & publish      | `uv build`, `uv publish`                       |

[🔝 Back to top](#-table-of-contents)

---

## 📚 Links & Resources

- Official docs: [astral.sh/uv](https://astral.sh/uv)
- GitHub repo: [github.com/astral-sh/uv](https://github.com/astral-sh/uv)

---

> _uv_ is pronounced **“you‑vee”**, always lowercase `uv`.

---

Enjoy blazing-fast Python packaging with `uv`! 🚀

[🔝 Back to top](#-table-of-contents)