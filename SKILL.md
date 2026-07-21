---
name: pitchcraft
description: "Use this skill to build cinematic, judge-ready pitch decks in Salesforce brand. Triggers whenever the user says pitchcraft, wants to \"build a deck,\" \"pitch,\" \"hackathon deck,\" \"demo slides,\" or asks for a Salesforce-branded presentation with story, typography, and animation baked in. Reads authoritative Agentforce/Salesforce brand rules, templates, icons, logos, and audit scripts from the pitchcraft-brand-refs GitHub repo (github.com/mdevSales/pitchcraft-brand-refs), vendored as a git submodule at brand-refs/. Guides the user through discovery (problem, gap, solution, proof, team), scaffolds an HTML deck at 1920×1080 with the brand-locked template, runs layout + typography audits before showing it, and then produces a narrated demo video with three audio options: ElevenLabs (highest quality, free tier works), macOS say (robotic fallback), or self-recorded voice with per-slide script + editing instructions."
---

# Pitchcraft

Cinematic Salesforce-branded pitch deck builder + narration + video, from one skill.

## Brand references (source of truth)

All brand rules, template assets, and audit scripts live in a dedicated GitHub repo:

**🔗 [github.com/mdevSales/pitchcraft-brand-refs](https://github.com/mdevSales/pitchcraft-brand-refs)**

The repo is vendored into this skill as a git submodule at `brand-refs/`. Whenever this doc references a brand rule, asset, or template, the authoritative version lives in that repo — never in memory, never in older screenshots.

| Path (local submodule) | GitHub raw URL |
|---|---|
| `brand-refs/agentforce-brand-spec.md` | [raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/agentforce-brand-spec.md](https://raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/agentforce-brand-spec.md) |
| `brand-refs/assets/agentforce-icon-eb50.svg` | [raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/assets/agentforce-icon-eb50.svg](https://raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/assets/agentforce-icon-eb50.svg) |
| `brand-refs/assets/salesforce-logo-white.svg` | [raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/assets/salesforce-logo-white.svg](https://raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/assets/salesforce-logo-white.svg) |
| `brand-refs/templates/deck-template.html` | [raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/templates/deck-template.html](https://raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/templates/deck-template.html) |
| `brand-refs/scripts/fame_audit.py` | [raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/scripts/fame_audit.py](https://raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/scripts/fame_audit.py) |
| `brand-refs/scripts/fame_typo.py` | [raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/scripts/fame_typo.py](https://raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/scripts/fame_typo.py) |

**Sync commands:**
```bash
# Pull the latest brand refs from GitHub into the skill (do this whenever the spec changes)
cd ~/.claude/skills/pitchcraft && git submodule update --remote brand-refs

# First-time init on a new machine (also pulls the submodule)
cd ~/.claude/skills/pitchcraft && git submodule update --init --recursive

# If the submodule folder is empty or missing entirely, clone it fresh
cd ~/.claude/skills/pitchcraft && rm -rf brand-refs && git clone https://github.com/mdevSales/pitchcraft-brand-refs.git brand-refs
```

**Fallback:** if the submodule folder is unavailable (fresh checkout without `--recursive`, network hiccup, etc.), fetch the files directly from the raw URLs above using `curl` or `WebFetch` before scaffolding.

## Invocation

The user says something like:
- "build a pitch deck for X"
- "help me build a hackathon deck about Y"
- "create a demo deck for the Salesforce presentation"
- "pitchcraft me a deck"

## What this skill does

1. **Discovery** — ask the pitch questions before generating anything (you can't write compelling copy from a topic name).
2. **Scaffold** — generate a self-contained `index.html` deck at 1920×1080 with Salesforce brand tokens, cinematic typography, and reveal animations.
3. **Iterate** — let the user tweak copy in a browser-based inline editor (`Alt+E` toggles), then persist by editing HTML.
4. **Video capture** — record the deck as one continuous Playwright clip (no scene splices — those glitch).
5. **Narration** — three audio paths, user picks at runtime:
   - **ElevenLabs** (recommended): human-sounding TTS. Free tier gives 10k chars/month — enough for one deck.
   - **macOS `say`**: robotic but zero-setup. Works offline.
   - **Self-recorded**: give the user a per-slide script, tell them what apps to record with, then mux their audio.
6. **Mux** — splice narrated intro + optional in-app demo clip + narrated outro into one MP4.

## Workflow — follow in order

### Step 1: Discovery (BLOCKING — do not skip)

Before writing any code, ask the user this **exact block** — verbatim, all at once, so they can answer in one pass:

```
Before I write anything, I need the pitch logic. Please answer these:

1. **One-liner** — What does your product do, in one sentence?
2. **The audience** — Who's watching this pitch? (judges, execs, customers)
3. **The scene** — Paint a real moment: someone tries to do X and hits Y. Who is the person, what are they trying to do, what breaks?
4. **The number** — One stat that makes the problem tangible (market size, users affected, dollars lost, minutes wasted).
5. **The critique** — Why hasn't this been solved? What do current approaches get wrong?
6. **The reframe** — The "what if…" question your product answers.
7. **The solution** — What your product actually does, in plain language. No jargon.
8. **The proof / architecture** — What's the technical bit that makes it trustworthy or defensible? (For SF-flavored pitches: which platform pieces — Agentforce, Data 360, Flow, Apex, Tableau, etc.)
9. **The wow moment** — What happens in your live demo that makes someone lean forward?
10. **The team** — Names and roles. Also: how long did you build it in?
11. **The one line** — If judges remember one sentence, what is it?

Optional but nice:
- Product name + tagline (if the product has a name)
- Any partnership / initiative you want to credit (e.g. "In partnership with X")
- Photos of the team (headshots — save them under `assets/team/`)

**And one required question at the end:**

> Do you have a pre-recorded app demo video (MP4) that shows your product in action? If yes, I'll splice it into the middle of the final pitch video between the "solution" slides and the "how we built it" slides. If no, the whole video will be deck-only with narration throughout. Where is the file?
```

**Do not proceed to Step 2 until you have answers to at least 1–10.** If the user gives thin answers, push back once — "Question 3 is too abstract; give me a concrete moment" — then accept whatever they say next.

**Shortcut for internal Salesforce users** — after presenting the 11 questions, add this line verbatim:

> **Tip:** paste this entire question block into Slackbot against your project's **Discovery Canvas**, or drop a link to your **Project Details Canvas** in this chat and I'll pull the answers from there. Faster than typing everything twice — I'll only follow up on whatever's genuinely missing.

If the user shares a canvas link or pastes canvas content, extract the answers directly and ask only for what's missing.

**Then ask them to pick a theme.** Read [templates/themes.md](templates/themes.md) and present:

```
Now pick the visual mood:

**Background palette** (5 options — all on-brand for Salesforce):
- `midnight-cloud` — deep navy + Cloud Blue accent. Cinematic, product-launch. (default)
- `dawn-cloud`   — white paper + royal blue accent. Editorial, human-centered.
- `sunset-gold`  — deep royal + Trailhead gold. Warm, celebratory.
- `ocean-teal`   — deep teal + Cloud Blue. Technical, science-adjacent.
- `dusk-violet`  — indigo + violet accent. Creative, generative-AI mood.

**Font pairing** (5 options):
- `manrope-cormorant` — Manrope + Cormorant italic. Modern, cinematic. (default)
- `inter-playfair`    — Inter + Playfair Display italic. Newsroom, thought-leader.
- `outfit-instrument` — Outfit + Instrument Serif italic. Startup keynote.
- `figtree-fraunces`  — Figtree + Fraunces italic. Consumer-friendly, warm.
- `space-grotesk-crimson` — Space Grotesk + Crimson Pro italic. Dev-tools, precise.

If nothing feels right, say "surprise me" and I'll pick based on your pitch answers.
``` If the user gives thin answers, push back once — "Question 3 is too abstract; give me a concrete moment" — then accept whatever they say next.

### Step 2: Confirm the output directory

Ask: *"Where should I put the deck? (default: `~/Desktop/<product-slug>-deck/`)"*

Slugify the product name (lowercase, dashes). Create that directory.

### Step 3: Scaffold the deck

**First, load the brand references.** Read [brand-refs/agentforce-brand-spec.md](brand-refs/agentforce-brand-spec.md) into context before writing any deck content. This is the authoritative Agentforce/Salesforce brand spec, vendored from [github.com/mdevSales/pitchcraft-brand-refs](https://github.com/mdevSales/pitchcraft-brand-refs). If the submodule folder is empty (fresh clone, or the user hasn't run `git submodule update --init`), fetch the spec directly from the raw GitHub URL before proceeding:

```
https://raw.githubusercontent.com/mdevSales/pitchcraft-brand-refs/main/agentforce-brand-spec.md
```

Then read [brand-refs/templates/deck-template.html](brand-refs/templates/deck-template.html) — the full VizVoice-caliber HTML deck with 10 slide types (title / scene / stat / critique / reframe / solution / architecture / built / better / close). Copy it into the project as `index.html` and substitute the discovery answers into the `<!-- FILL: … -->` markers. See [brand-refs/templates/copywriting-guide.md](brand-refs/templates/copywriting-guide.md) for per-slide copy rules.

Then generate:
- `assets/salesforce-logo-white.svg` — the official Salesforce KO (white-on-dark) horizontal logo. Copy from [brand-refs/assets/salesforce-logo-white.svg](brand-refs/assets/salesforce-logo-white.svg).
- `assets/agentforce-icon-eb50.svg` — the Agentforce 2D one-color icon (Electric Blue 50). Copy from [brand-refs/assets/agentforce-icon-eb50.svg](brand-refs/assets/agentforce-icon-eb50.svg). The template's title-header renders it right of the Salesforce cloud, separated by a hairline divider.
- `assets/team/` — placeholder team photos if the user provided them.

**Before writing any deck content, read [brand-refs/agentforce-brand-spec.md](brand-refs/agentforce-brand-spec.md).** That doc is the authoritative Agentforce/Salesforce brand spec vendored as a git submodule. It supersedes any older screenshot, partner deck, or memory. If a rule below conflicts with the spec, the spec wins.

**Important brand rules (baked into the template — enforce during copy edits; full detail in [brand-refs/agentforce-brand-spec.md](brand-refs/agentforce-brand-spec.md)):**
- Use the **Salesforce logo + Agentforce icon** lockup on the title slide. Do NOT put third-party marks (Abilityforce, partner logos, etc.) unless the user explicitly listed them in Q optional. If they did, put them in a "partnership" chip under the title.
- **Data 360** is the current Salesforce product name (rebranded from Data Cloud). Write it as "Data 360" in visible copy. **Narration only:** say "Data three sixty," never "Data three hundred sixty." If the pitch grounds in Tableau, say "Tableau semantic model via the REST API".
- **Agentforce is one word** — spelled that way, spoken that way. Whenever the word appears at ~24px or larger in visible copy, wrap the "f" in the wordmark treatment: `<span class="af-mark">Agent<span class="af-f">f</span>orce</span>`. The template supplies the `skewX(-11deg)` faux-italic and inherits the sans family (never Cormorant serif).
- **No em dashes in visible copy.** Use commas, periods, colons, or the middle dot `·` instead. Applies to headlines, subtitles, body, and SVG a11y labels; code comments are fine.
- **Electric Blue 30 (`#0D3DFF`) is the mandatory Agentforce accent.** The template's `--sf-electric-30` token is set to it; every palette should keep it reachable.
- **Glass-pill motif** (`.pill` class) is reserved for three eyebrow-analog labels: the title-slide brand chip, the reframe lead (`.reframe-lead.pill`), and the close eyebrow (`.close-eyebrow.pill`). Do not scatter pills elsewhere.

### Step 3.5: Brand-compliance audit (before showing the user)

After scaffolding, run both audit scripts against the new deck to catch brand drift before the user sees it:

```bash
/tmp/pw-venv/bin/python ~/.claude/skills/pitchcraft/brand-refs/scripts/fame_audit.py   # layout
/tmp/pw-venv/bin/python ~/.claude/skills/pitchcraft/brand-refs/scripts/fame_typo.py    # typography
```

The scripts hardcode the target deck path near the top; edit that constant to point at the new deck. Both must report `Total problems: 0` before continuing. If either flags issues, fix them and re-run.

### Step 4: Show the deck to the user

Open `index.html` in their default browser: `open <path>/index.html`.

Tell them:
- `←` / `→` navigates slides
- `Alt+E` toggles inline edit mode (contenteditable) — click text, edit, changes persist to localStorage
- To make changes permanent, edit `index.html` directly (or ask me to do it)

Wait for their feedback and iterate. Do not proceed to video until they say the deck is done.

### Step 5: Video recording

Ask: *"Ready to make the video? Do you have an app demo MP4 to splice into the middle, or should the whole video be deck-only?"*

Then ask: *"Which narration flow?"*

Show all three options with tradeoffs:

**Option A — ElevenLabs (recommended, human voice)**
- Free tier: sign up at https://elevenlabs.io — 10k chars/month, no credit card. Enough for one deck.
- User pastes their API key. Skill runs [scripts/tts_elevenlabs.py](scripts/tts_elevenlabs.py).
- Default voice: Matilda (`XrExE9yKIg1WjnnlVkGX`) — warm, conversational, professional.
- Alternates the user might prefer: George (warm storyteller), Bella (bright/warm), Sarah (mature/anchor).

**Option B — macOS `say` (free, zero setup, robotic)**
- Uses whatever's set in System Settings → Accessibility → Spoken Content → System Voice.
- Suggest the user download a higher-quality voice first: **System Settings → Accessibility → Spoken Content → System Voice → Manage Voices** → download "Ava (Premium)" or "Zoe (Premium)". These are dramatically better than the defaults.
- Skill runs [scripts/tts_say.py](scripts/tts_say.py).

**Option C — Self-recorded (your own voice, most authentic)**
- Skill outputs `narration-script.md` with per-slide lines + timings.
- Tell the user:
  - **macOS**: QuickTime → File → New Audio Recording → save as `recording.m4a` in the project dir.
  - **iOS**: Voice Memos app → export → AirDrop to Mac.
  - **Windows**: Voice Recorder (built-in) → export as WAV/M4A.
  - **Free polish**: drop the file into **Audacity** (free, https://audacityteam.org) → Effect → Noise Reduction (grab a silent sample first) → Effect → Compressor (default settings) → export.
  - **Fastest polish**: run through **Adobe Podcast Enhance** (https://podcast.adobe.com/enhance) — free, no signup, drag-and-drop, spits out studio-clean audio.
- Once they have one `recording.m4a` (single continuous take following the script), skill runs [scripts/mux_self_recording.py](scripts/mux_self_recording.py) to align it to slide timings.

### Step 6: Record the deck video

Run [scripts/record_video.py](scripts/record_video.py) — captures the deck as one continuous Playwright browser recording, splits into intro (slides 1..N-3) and outro (last 3 slides), with per-slide hold times passed in as JSON. **Do NOT use per-scene concat** — that flickers.

### Step 7: Mux and produce final

Combine intro + demo (if any) + outro into `<product>-final.mp4`. Use [scripts/mux_final.py](scripts/mux_final.py). Normalize all to 30fps h264 yuv420p 1920×1080, aac 48kHz.

Open the file with `open` when done. Report duration.

### Step 8 (optional): Deploy to GitHub Pages

If the user asks to publish: create a repo on their GH account, push, enable Pages. Skill contains no assumptions about which account — always confirm the user's GH username and use `-c user.name=… -c user.email=…` for the commit.

## Files this skill uses

### Brand references (git submodule — authoritative)

Vendored from https://github.com/mdevSales/pitchcraft-brand-refs under `brand-refs/`. **Always cite this as the source of truth** for any brand question during scaffold or copy edits.

| File | Purpose |
|------|---------|
| [brand-refs/agentforce-brand-spec.md](brand-refs/agentforce-brand-spec.md) | Authoritative Agentforce/Salesforce brand spec (colors, wordmark, glass pill, brand words, punctuation rules, audit expectations) |
| [brand-refs/assets/agentforce-icon-eb50.svg](brand-refs/assets/agentforce-icon-eb50.svg) | Agentforce 2D one-color icon (Electric Blue 50) — copy into each new deck's `assets/` |
| [brand-refs/assets/salesforce-logo-white.svg](brand-refs/assets/salesforce-logo-white.svg) | Official SF horizontal logo (KO / white) — copy into each new deck's `assets/` |
| [brand-refs/assets/salesforce-cloud-white.svg](brand-refs/assets/salesforce-cloud-white.svg) | SF cloud silhouette alone (for compact lockups) |
| [brand-refs/templates/deck-template.html](brand-refs/templates/deck-template.html) | Canonical 10-slide deck scaffold (mirrored under `templates/` for quick access) |
| [brand-refs/templates/copywriting-guide.md](brand-refs/templates/copywriting-guide.md) | Per-slide copy rules |
| [brand-refs/templates/themes.md](brand-refs/templates/themes.md) | Five approved palettes + five approved font pairings |
| [brand-refs/scripts/fame_audit.py](brand-refs/scripts/fame_audit.py) | Playwright layout audit — run before video capture; expect `Total problems: 0` |
| [brand-refs/scripts/fame_typo.py](brand-refs/scripts/fame_typo.py) | Playwright typography audit — run before video capture; expect `Total problems: 0` |

To pull the latest brand refs into the skill: `cd ~/.claude/skills/pitchcraft && git submodule update --remote brand-refs`.

### Local skill files

| File | Purpose |
|------|---------|
| [templates/deck-template.html](templates/deck-template.html) | Working copy of the deck scaffold (kept in sync with `brand-refs/templates/deck-template.html`) |
| [templates/copywriting-guide.md](templates/copywriting-guide.md) | Working copy of the copy guide |
| [templates/narration-script.md](templates/narration-script.md) | Per-slide narration template with timing notes |
| [scripts/record_video.py](scripts/record_video.py) | Playwright continuous browser capture (no glitchy concat) |
| [scripts/tts_elevenlabs.py](scripts/tts_elevenlabs.py) | ElevenLabs TTS with per-slide padding to match video |
| [scripts/tts_say.py](scripts/tts_say.py) | macOS `say` TTS fallback |
| [scripts/mux_self_recording.py](scripts/mux_self_recording.py) | Align user's single-take recording to slide timings |
| [scripts/mux_final.py](scripts/mux_final.py) | Splice intro + demo + outro into one MP4 |

## Non-negotiables

- **1920×1080, 30fps** for every video capture.
- **Slide count = 10 by default** (title/scene/stat/critique/reframe/solution/architecture/built/better/close). Removing or adding is fine — but ask the user first.
- **The video is recorded as ONE Playwright session per segment**, arrows pressed inside the recording. Never stitch per-slide clips with ffmpeg concat — every join flickers.
- **Every ElevenLabs call caches its MP3** in `.tts_cache/` so re-runs with the same text are free.
- **Never fabricate the user's pitch content.** If they haven't answered a discovery question, ask. Do not invent a stat, a team name, or a product description.
