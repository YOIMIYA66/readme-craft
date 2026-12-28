<!-- Optional Block: Archify Story Walkthrough (Dual-Theme SVG + Optional Video/GIF Export) -->
<!-- Pair with templates/demos/archify-story-walkthrough.json to render multi-step architecture narratives. -->

## How It Works (Step-by-Step Story)

<!-- Dual-theme Camo-safe SVG exported via `archify story svg` -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/story-walkthrough-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/story-walkthrough-light.svg" />
  <img src="docs/assets/story-walkthrough-light.svg" width="100%" alt="<project-name> step-by-step architecture walkthrough" />
</picture>

<!--
Generate the dual-theme SVG story strip from a choreography JSON spec:

```bash
python scripts/archify_bridge.py story \
  templates/demos/archify-story-walkthrough.json \
  docs/assets/story-walkthrough \
  --mode svg --theme both --still
```

Optional: Export an animated MP4/WebM or palette-optimized GIF walkthrough:

```bash
python scripts/archify_bridge.py story \
  templates/demos/archify-story-walkthrough.json \
  docs/assets/story-walkthrough \
  --mode gif --gif-profile hero
```
-->
