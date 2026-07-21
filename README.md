# pitchcraft

Claude skill for building cinematic, judge-ready pitch decks in Salesforce brand — with narration and video, from a single conversation.

Ask Claude Code (or Claude in any environment that supports skills):

> "pitchcraft me a deck about [your project]"

The skill walks you through 11 discovery questions, scaffolds a 10-slide branded HTML deck at 1920×1080, runs layout + typography audits, then produces a narrated MP4.

---

## Install (teammates start here)

```bash
# 1. Clone into your Claude skills folder (with the brand-refs submodule)
git clone --recurse-submodules https://github.com/mdevSales/pitchcraft-skill.git ~/.claude/skills/pitchcraft

# 2. If you already cloned without --recurse-submodules:
cd ~/.claude/skills/pitchcraft && git submodule update --init --recursive

# 3. Set up the Playwright venv used by the audits + video capture
python3 -m venv /tmp/pw-venv
/tmp/pw-venv/bin/pip install playwright
/tmp/pw-venv/bin/playwright install chromium

# 4. Install ffmpeg for the video mux step
brew install ffmpeg
```

Optional — for the ElevenLabs narration path:

```bash
# Get a free API key at https://elevenlabs.io (10k chars/month free tier)
export ELEVEN_KEY=sk_your_key_here   # add to ~/.zshrc if you want it persistent
```

That's it. Open Claude Code and say "pitchcraft me a deck about X."

---

## What's in this repo

```
pitchcraft/
├── SKILL.md                        ← the skill definition Claude reads
├── README.md                       ← this file
├── .gitignore
├── assets/                         ← local copies of brand assets (mirrored from brand-refs)
├── templates/                      ← working copies (mirrored from brand-refs)
│   ├── deck-template.html
│   ├── copywriting-guide.md
│   ├── themes.md
│   └── narration-script.md
├── scripts/                        ← skill-specific tooling (not brand refs)
│   ├── record_video.py             ← Playwright continuous browser capture
│   ├── tts_elevenlabs.py           ← ElevenLabs narration
│   ├── tts_say.py                  ← macOS `say` narration
│   ├── mux_self_recording.py       ← align user's voice-take to slide timings
│   └── mux_final.py                ← splice intro + demo + outro
└── brand-refs/                     ← git submodule → mdevSales/pitchcraft-brand-refs
    ├── agentforce-brand-spec.md    ← authoritative brand rulebook
    ├── assets/                     ← official SVG assets
    ├── templates/                  ← canonical deck template
    ├── scripts/                    ← Playwright audit scripts
    └── docs/HOW-THE-SKILL-WORKS.md ← full system walkthrough with screenshots
```

---

## The three-layer system

1. **`pitchcraft-brand-refs`** (this repo's `brand-refs/` submodule) — the *rulebook*. Colors, wordmark, glass-pill motif, brand words, punctuation rules, audit scripts. [github.com/mdevSales/pitchcraft-brand-refs](https://github.com/mdevSales/pitchcraft-brand-refs)
2. **`pitchcraft` skill** (this repo) — the *process*. Discovery, scaffold, audit, video, TTS, mux.
3. **A finished pitch deck** — the *output*. Lives under `~/Desktop/<project>-deck/`, self-contained.

See [brand-refs/docs/HOW-THE-SKILL-WORKS.md](brand-refs/docs/HOW-THE-SKILL-WORKS.md) for the full walkthrough with VizVoice reference screenshots.

---

## Non-negotiable brand rules (enforced by the template + audits)

- **Electric Blue 30 (`#0D3DFF`)** is the mandatory Agentforce accent.
- **Agentforce** is one word; at ≥24px, wrapped as `<span class="af-mark">Agent<span class="af-f">f</span>orce</span>` (sans faux-italic, never Cormorant serif).
- **Data 360** is the current brand name (rebranded from Data Cloud). Write "Data 360" in copy; narrate it as "Data three sixty."
- **No em dashes** in visible deck copy — use commas, periods, or middle dots.
- **Glass-pill motif** is reserved for three eyebrow-analog labels: title chip, reframe lead, close eyebrow.
- **Every scaffold runs two audits** (`fame_audit.py` + `fame_typo.py`). Both must return `Total problems: 0`.

Full spec: [brand-refs/agentforce-brand-spec.md](brand-refs/agentforce-brand-spec.md).

---

## Updating

**Pull the latest brand refs** (rules changed):
```bash
cd ~/.claude/skills/pitchcraft && git submodule update --remote brand-refs
```

**Pull the latest skill** (new scaffold step, new script):
```bash
cd ~/.claude/skills/pitchcraft && git pull && git submodule update --init --recursive
```

---

## Secrets

The skill never hardcodes API keys. `ELEVEN_KEY` is read from your shell environment. If you fork this repo, keep it that way.

---

## Credits

- Skill: Mahathi Devulapalli
- Brand system: Salesforce / Agentforce brand guideline materials
- Reference pitch: **VizVoice** (Agentforce for Good, Builder Track 2026 — Mahathi Devulapalli, Leandria Streeter, Russell Evans)
