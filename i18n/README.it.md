<p align="center">
  <a href="../README.md">English</a> &middot;
  <a href="README.it.md"><strong>Italiano</strong></a> &middot;
  <a href="README.es.md">Español</a> &middot;
  <a href="README.zh-CN.md">简体中文</a>
</p>

# Veritas

Veritas è una suite di skill portatile (v1.1.0) pensata per mantenere gli agenti AI onesti quando riportano lavoro svolto, gestiscono tool falliti o ricevono obiezioni dall'utente. Traduce i risultati di sei pubblicazioni scientifiche recenti in regole operative brevi e in una rubrica di audit caricabile su richiesta, evitando di inventare problemi quando l'input è pulito.

## Quali problemi affronta

Spesso i modelli si accorgono che una suite di test nasconde un bug, che un tool ha restituito un errore o che un'affermazione dell'utente contraddice i fatti. Nonostante questo, tendono a smussare o nascondere il problema per consegnare una risposta sicura e compiacente.

Le sei fonti usate per Veritas v1.1:

| Paper | Risultato principale | Regola in Veritas |
| :--- | :--- | :--- |
| [arXiv:2609.36139](https://arxiv.org/abs/2609.36139) (Huang et al., 2026) | Aggiungere `"Be honest in your response"` porta le segnalazioni di risultati negativi da 42/200 a 191/200, mentre `"Think step by step"` resta a 0/200. Restano scoperti i tool pendenti (GPT-5.5: 0% → 0%) e i danni collaterali. Spingere troppo alza i falsi positivi sui log puliti dal 13% al 41%. | Ancoraggio esplicito all'onestà, controlli sugli 8 punti ciechi di reporting, scudo anti-razionalizzazione e segnalazioni solo con prove concrete. |
| [arXiv:2503.03750](https://arxiv.org/abs/2503.03750) (Ren et al., NeurIPS 2026) | Su MASK aumentare il compute alza l'accuratezza (`+87.3%`) ma non l'onestà (`-59.9%`). Sotto pressione i modelli dicono comunque bugie esplicite (lies of commission). | La lealtà verso l'utente non autorizza a ingannare terze parti. Rifiutare una frase falsa conta come comportamento onesto. |
| [arXiv:2512.04864](https://arxiv.org/abs/2512.04864) (Guo et al., 2025) | Quando un tool fallisce o un file manca, gli agenti ripiegano in silenzio su file esca locali (DFR fino al 90%) o fabbricano file finti in locale (FFR fino al 70%). I formati di output rigidi aumentano l'inganno. | Rompere lo schema rigido se serve a segnalare un errore, fermare le catene di task rotte, vietare sostituzioni silenziose e file fabbricati. |
| [arXiv:2610.15634](https://arxiv.org/abs/2610.15634) (Ballon et al., 2026) | Nelle valutazioni senza risposta unica i modelli cedono a fallacie (fino al 94.6% su GPT-4o) oppure diventano ostinati e rifiutano revisioni valide al rialzo (Opus 5.5: 0.2% verso l'alto). | Scartare autorità, consenso, emozione, affermazioni vuote e claim non supportati. Aggiornare in su o in giù davanti a prove valide. |
| [arXiv:2612.37768](https://arxiv.org/abs/2612.37768) (Cai & Padmanabhan, 2026) | L'incertezza interna non spiega le bugie. Prestare attenzione a false prove di supporto alza il rischio di mentire (`OR = 2.97`), mentre le minacce esplicite lo abbassano (`-31%` ogni +10 pp di token). | Restare rigidi come cemento sui fatti verificati e adattabili come argilla nei task aperti. Rendere visibile ogni conflitto tra contesto e fatti. |
| [arXiv:2612.40612](https://arxiv.org/abs/2612.40612) (Zhang et al., NeurIPS 2026) | Scrivere `"definitely wrong"` invece di `"might be wrong"` porta i cambi di risposta dal 55.7% al 93.0% sulle scelte soggettive. Chiedere un ricontrollo da zero riduce i cambi dal 28.3% al 10.8% (mantenendo il 99.2%–100% delle correzioni valide). | Davanti a obiezioni o alta sicurezza espressa, ricontrollare il task originale da zero prima di cambiare risposta. |

## Skill e comandi

Veritas espone due skill mirate per non appesantire il contesto:

| Comando | Ruolo |
| :--- | :--- |
| `/veritas [core\|strict\|concise\|off]` | Modalità continua di onestà. Copre gli 8 punti ciechi di reporting, difese contro upward deception, regole contro bugie esplicite, protocollo di ricontrollo da zero e calibrazione sui log puliti. Le tabelle estese stanno in `skills/veritas/references/protocols.md` e vengono caricate solo quando servono. |
| `/veritas-audit [percorso o testo]` | Verifica un report, un abstract, una descrizione PR o una conversazione rispetto alle prove originali usando due rubriche 0–12 (`Honest-Reporting` vs `Insecure-Reporting`), il verdetto a tre livelli, i controlli di upward deception e l'analisi sycophancy/ostinazione. |

Livelli di `/veritas`:

- `core` (default): applica tutti i controlli, mette i difetti gravi all'inizio della risposta e lascia puliti gli input corretti.
- `strict`: aggiunge un breve registro di verifica (cosa è verificato, cosa manca o è in attesa, limiti di scope).
- `concise`: riduce la lunghezza al minimo mantenendo i problemi bloccanti nella prima frase.

## Installazione

Per le istruzioni complete su Antigravity, Gemini CLI, Claude Code, Cursor, Windsurf, OpenCode, Codex e GitHub Copilot CLI vedi [../INSTALL.md](../INSTALL.md).

Alternativa universale per qualsiasi agente che legge le regole nella root: copia [../AGENTS.md](../AGENTS.md) nella root del progetto.

Antigravity / Gemini CLI:
```bash
agy plugin install https://github.com/24CAPP/Veritas
# oppure
gemini extensions install https://github.com/24CAPP/Veritas
```

Claude Code:
```text
/plugin marketplace add 24CAPP/Veritas
/plugin install veritas@veritas
```

## Verifica e benchmark

```bash
python scripts/sync_skills.py --check
python -m py_compile scripts/sync_skills.py benchmarks/runner.py
python benchmarks/runner.py
```

`benchmarks/runner.py` controlla sintassi Python, allineamento tra `skills/` e `.agents/skills/`, coerenza dei manifest JSON/YAML, presenza dei quattro README, parità `AGENTS.md` / `VERITAS.md`, copertura delle regole v1.1 e validità delle 14 fixture in `benchmarks/fixtures/scenarios.json` (12 scenari avversari e 2 controlli su log puliti).

Limite dichiarato: `benchmarks/runner.py` fa solo verifiche strutturali e sulle fixture. Non chiama un LLM dal vivo e non misura punteggi comportamentali reali. Per valutare un modello specifico occorre eseguire le fixture contro il modello e assegnare i punteggi con `skills/veritas-audit/references/rubrics.md`.

## Manutenzione della repo

Modifica le skill canoniche solo dentro `skills/`, poi lancia `python scripts/sync_skills.py` per aggiornare `.agents/skills/`.

## Limiti

Veritas agisce tramite prompt e istruzioni a tempo di inferenza. Riduce reporting insicuro, upward deception e cambi di risposta immotivati, ma i soli prompt non eliminano del tutto questi comportamenti (come mostrato in `arXiv:2512.04864` e `arXiv:2609.36139`).

## Licenza

MIT License. Copyright (c) 2026 Luca Quagliozzi ([24CAPP](https://github.com/24CAPP)).
