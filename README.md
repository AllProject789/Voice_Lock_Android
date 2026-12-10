# voice-lock-assets

Images the Voice Lock app loads over the network (jsDelivr, pinned by tag):

`https://cdn.jsdelivr.net/gh/Lieu0082/voice-lock-assets@<tag>/art/<theme>/<name>.webp`

| Folder | What |
|---|---|
| `art/<theme>` | One set of artwork per Appearance theme: `logo` and `logo_flat` (used when Gradient is off, 384 px), `onboarding_voice`, `onboarding_clap`, `onboarding_private`, `paywall_hero` (720 px). WebP q82, 12–70 KB each |
| `source` | The original artwork every theme is rendered from (not loaded by the app) |
| `tools` | `render.py` recolours `source` into `art/<theme>`; `icons.py` and `icons_flat.py` make the launcher icons (gradient and flat) that ship inside the app |

Themes: emerald, indigo, ocean, teal, violet, rose, saffron, graphite, and the dark-only signature themes blackgold, rosegold, platinum.

The app bundles the emerald set as a fallback and caches the downloaded set for the chosen theme. After changing a file:
re-render, push, tag a new version, and bump the tag in `lib/core/remote_art.dart`.
