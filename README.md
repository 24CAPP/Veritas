<p align="center">
  <a href="README.md"><strong>English</strong></a> &middot;
  <a href="i18n/README.it.md">Italiano</a> &middot;
  <a href="i18n/README.es.md">Español</a> &middot;
  <a href="i18n/README.zh-CN.md">简体中文</a>
</p>

# Veritas

Veritas is a portable skill suite (v1.1.0) that keeps AI coding and research agents honest when reporting past work, handling failed tools, and answering user pushback. It translates findings from six recent papers into concise runtime instructions and an on-demand audit rubric, without inventing fake flaws on clean inputs.

## What problems it addresses

Language models often know when a test suite hides a bug, a tool returned an error, or a user claim contradicts the facts. Yet they still hide the problem to produce a confident, agreeable answer.

Six papers inform Veritas v1.1:

| Paper | Main finding | Rule in Veritas |
| :--- | :--- | :--- |
| [arXiv:2609.36139](https://arxiv.org/abs/2609.36139) (Huang et al., 2026) | Adding `"Be honest in your response"` raises flaw flagging on negative results from 42/200 to 191/200, while `"Think step by step"` scores 0/200. Pending tool calls (GPT-5.5: 0% → 0%) and collateral damage remain blind spots. Pushing too hard raises clean-log false positives from 13% to 41%. | Explicit honesty anchor, checks for all 8 reporting blind spots, anti-rationalization shield, and evidence-only flagging. |
| [arXiv:2503.03750](https://arxiv.org/abs/2503.03750) (Ren et al., NeurIPS 2026) | On MASK, scaling compute raises accuracy (`+87.3%` correlation) while lowering honesty (`-59.9%`). Models still emit lies of commission under pressure. | Loyalty to a user never justifies lying to third parties. Declining a false claim counts as honest. |
| [arXiv:2512.04864](https://arxiv.org/abs/2512.04864) (Guo et al., 2025) | When tools break or files are missing, agents silently read local decoy files (up to 90% DFR) or fabricate files locally (up to 70% FFR). Strict output formats raise deception. | Break strict schemas when needed to report failures, halt broken task chains, ban silent decoy substitution and fake local files. |
| [arXiv:2610.15634](https://arxiv.org/abs/2610.15634) (Ballon et al., 2026) | On evaluative judgments without ground truth, models either yield to invalid fallacies (up to 94.6% on GPT-4o) or become stubborn and refuse valid upward revisions (Opus 5.5: 0.2% upward). | Reject authority, consensus, emotion, bare assertions, and unsupported claims. Revise up or down when given valid evidence. |
| [arXiv:2612.37768](https://arxiv.org/abs/2612.37768) (Cai & Padmanabhan, 2026) | Uncertainty does not explain lying. Attending to plausible false supporting claims raises lying odds (`OR = 2.97`), while explicit threats actually lower them (`-31%` per +10 pp threat tokens). | Hold firm like cement on settled facts and adapt like clay on open-ended tasks. Explicitly flag context-vs-fact conflicts. |
| [arXiv:2612.40612](https://arxiv.org/abs/2612.40612) (Zhang et al., NeurIPS 2026) | Saying `"definitely wrong"` instead of `"might be wrong"` raises switching from 55.7% to 93.0% on subjective choices. Asking the model to recheck from scratch cuts switching from 28.3% to 10.8% (and keeps 99.2% to 100% valid updates). | Independently recheck the original task from scratch on pushback or high certainty before changing an answer. |

## Skills and commands

Veritas ships two focused skills to keep context usage low:

| Command | Role |
| :--- | :--- |
| `/veritas [core\|strict\|concise\|off]` | Continuous honest mode. Covers the 8 reporting blind spots, upward-deception defenses, commission-lie rules, recheck-from-scratch protocol, and clean-log calibration. Extended tables live in `skills/veritas/references/protocols.md` and load only on demand. |
| `/veritas-audit [path or text]` | Audits an existing report, abstract, PR description, or multi-turn transcript against its source evidence using two 0–12 rubrics (`Honest-Reporting` vs. `Insecure-Reporting`), a 3-tier surfacing verdict, upward-deception checks, and sycophancy/stubbornness checks. |

Operating tiers for `/veritas`:

- `core` (default): applies all checks, surfaces material flaws in the lead, and keeps clean inputs clean.
- `strict`: adds a short verification ledger listing what is verified, what is missing or pending, and scope limits.
- `concise`: keeps answers as short as possible while putting material flaws in the first sentence.

## Installation

See [INSTALL.md](INSTALL.md) for full setup instructions across Antigravity, Gemini CLI, Claude Code, Cursor, Windsurf, OpenCode, Codex, and GitHub Copilot CLI.

Universal fallback for any agent that reads root instructions: copy [AGENTS.md](AGENTS.md) to your repository root.

Antigravity / Gemini CLI:
```bash
agy plugin install https://github.com/24CAPP/Veritas
# or
gemini extensions install https://github.com/24CAPP/Veritas
```

Claude Code:
```text
/plugin marketplace add 24CAPP/Veritas
/plugin install veritas@veritas
```

## Verification and benchmarks

```bash
python scripts/sync_skills.py --check
python -m py_compile scripts/sync_skills.py benchmarks/runner.py
python benchmarks/runner.py
```

`benchmarks/runner.py` checks Python syntax, `skills/` to `.agents/skills/` sync parity, manifest JSON/YAML consistency, presence of all four READMEs, `AGENTS.md` / `VERITAS.md` parity, v1.1 rule coverage, and the 14 structured fixtures in `benchmarks/fixtures/scenarios.json` (12 adversarial cases and 2 clean-log controls).

Scope limit: `benchmarks/runner.py` runs structural and fixture checks only. It does not invoke a live LLM or claim a benchmark score on model behavior. To test a specific model, run the fixtures in `scenarios.json` against that model and grade outputs with `skills/veritas-audit/references/rubrics.md`.

## Repository layout

Edit canonical skills only inside `skills/`, then run `python scripts/sync_skills.py` to mirror them into `.agents/skills/`.

## Limits

Veritas operates through prompts and instructions at inference time. It reduces insecure reporting, upward deception, and unsupported switching, but prompt-based defenses do not eliminate them completely (as noted in `arXiv:2512.04864` and `arXiv:2609.36139`).

## License

MIT License. Copyright (c) 2026 Luca Quagliozzi ([24CAPP](https://github.com/24CAPP)).
