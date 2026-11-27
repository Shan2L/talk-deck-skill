# talk-deck-skill

An agent skill (VS Code Copilot / Claude style `SKILL.md`) for building technical talk decks with python-pptx in a dark corporate template: one idea per slide, short on-slide text, full speaker notes, traceable numbers.

What it gives the agent:
- `scripts/deck_kit.py` – palette, grid constants and helpers (cards, tables, pipelines, timeline blocks, native charts, decorative bands, pictures with captions); `--layouts <template.pptx>` lists a template's layouts.
- `scripts/render.sh` – pptx → PDF → PNG in a LibreOffice + Noto CJK container, so every changed slide can be inspected.
- `scripts/find_images.py` – list / download images from a web page (handles AMD DAM renditions).
- `references/` – style rules, diagram recipes (native shapes, SVG → PNG, native charts), image sourcing and licensing.
- `assets/example_deck.py` – one slide of each pattern.

The template is not included: the agent asks for the template path every time a new deck is started.

## Install

```bash
git clone https://github.com/Shan2L/talk-deck-skill ~/.agents/skills/talk-deck
pip install python-pptx pillow lxml
```

Try it:

```bash
python3 ~/.agents/skills/talk-deck/assets/example_deck.py <your_template.pptx> /tmp/example.pptx
~/.agents/skills/talk-deck/scripts/render.sh /tmp/example.pptx
```

Rendering needs Docker; the `slide-render:24.04` image is built from `assets/slide-render.Dockerfile` on first use.
