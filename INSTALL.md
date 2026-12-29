# Veritas Installation Guide

Veritas is packaged for portability across major AI coding and research agents.

---

## 1. Antigravity & Google Gemini CLI

### Direct Workspace Installation (Recommended)
Copy `AGENTS.md` into your project root. For slash-command support (`/veritas`, `/veritas-audit`), copy `skills/` into your project's `.agents/skills/`.

### CLI Extension
```bash
agy plugin install https://github.com/24Capp/Veritas
# or for Gemini CLI
gemini extensions install https://github.com/24Capp/Veritas
```

---

## 2. Claude Code

```text
/plugin marketplace add 24Capp/Veritas
/plugin install veritas@veritas
```

Switch tiers anytime in chat:
```text
/veritas strict
/veritas concise
/veritas core
/veritas off
```

Audit a report or log against its source evidence:
```text
/veritas-audit path/to/report.md
```

---

## 3. Cursor & Windsurf

### Cursor
Copy `.cursor/rules/veritas.mdc` into your workspace, or copy `AGENTS.md` into the project root.

### Windsurf
Copy `AGENTS.md` to the workspace root or place `.agents/rules/veritas.md` into `.windsurf/rules/veritas.md`.

---

## 4. OpenCode & Kilo

Add Veritas to your project's `opencode.json`:

```json
{
  "plugins": ["@24capp/veritas"]
}
```

Or from a local clone:
```json
{
  "plugins": ["./skills"]
}
```

---

## 5. Codex & GitHub Copilot CLI

```bash
codex plugin marketplace add 24Capp/Veritas
codex plugin add veritas@veritas
```

For GitHub Copilot CLI:
```bash
copilot plugin marketplace add 24Capp/Veritas
copilot plugin install veritas@veritas
```

---

## Universal Fallback (Any AI Agent)

Drop `AGENTS.md` into the root of any repository. Agents that load project-root instructions (Aider, Cline, Roo Code, Devin, Hermes, etc.) apply Veritas automatically.
