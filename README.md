# voice-lock-assets

Images the Voice Lock app loads over the network (jsDelivr, pinned by tag):

`https://cdn.jsdelivr.net/gh/AllProject789/Voice_Lock_Android@<tag>/art/<theme>/<name>.webp`

| Folder | What |
|---|---|
| `art/<theme>` | One set of artwork per Appearance theme: `logo` and `logo_flat` (used when Gradient is off, 384 px), `onboarding_voice`, `onboarding_clap`, `onboarding_private`, `paywall_hero` (720 px). WebP q82, 12–70 KB each |
| `art/<theme>` (paywall) | `pw_hero` and `pw_feature_voice` / `_clap` / `_adfree` / `_private`: paywall hero and feature pictures, made in ChatGPT per theme (sliced by the app repo's `tools/paywall_assets/slice_sheet.py`) |
| `art/<theme>` (banner) | `banner_mic`, `_shield`, `_phone`, `_clap`, `_badge`, `_arcs`, `_wave`: transparent objects of the Settings premium banner (sliced by `tools/banner_assets/slice_objects.py`) |
| `source` | The original artwork every theme is rendered from (not loaded by the app) |
| `tools` | `render.py` recolours `source` into `art/<theme>`; `icons.py` and `icons_flat.py` make the launcher icons (gradient and flat) that ship inside the app |

Themes: emerald, indigo, ocean, teal, violet, rose, saffron, graphite, and the dark-only signature themes blackgold, rosegold, platinum.

The app bundles the emerald set as a fallback and caches the downloaded set for the chosen theme. After changing a file:
re-render, push, tag a new version, and bump the tag in `lib/core/remote_art.dart`.
