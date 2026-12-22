# Device Control

**Bring Grok over any Android app in one swipe — with zero screen clutter.**

🌐 **Live showcase:** https://serenejay.github.io/Device-control-homepage/
📦 **Test APK (v0.8.1 preview):** [device-control-v0.8.1-preview.apk](https://github.com/serenejay/Device-control-homepage/releases/download/v0.8.1-preview/device-control-v0.8.1-preview.apk) · [Release page](https://github.com/serenejay/Device-control-homepage/releases/tag/v0.8.1-preview)

Device Control is a tiny native Android app (~88 KB) that puts a translucent Grok chat right on top of whatever you're doing. Swipe down, tap the **Grok** Quick Settings tile, ask a question about what's on your screen, and read the answer without switching apps.

<p align="center">
  <img src="assets/hero-overlay.png" alt="Translucent multi-turn Grok chat overlay over an app" width="260">
  <img src="assets/quick-settings-tile.png" alt="Android Quick Settings panel with the Grok tile" width="260">
  <img src="assets/setup-checklist.png" alt="Device Control setup checklist with green checkmarks" width="260">
</p>

*Illustrative mockups of the v0.8.1 experience.*

## How it works

1. **Swipe down & tap Grok.** Open the Android Quick Settings panel and tap the **Grok** tile over any app. The shade closes and the translucent chat card opens right over your current screen.
2. **Ask anything.** Type a question and press Send — or just press Send to ask “What is on my screen?”. Device Control quietly captures on-demand screen context: no recording icon, no “share screen” pop-ups and no app switching.
3. **Keep chatting.** Your question appears as **You:**, followed by **Grok: Thinking…**, then the answer. Follow-ups continue the same scrollable, multi-turn conversation in the glass overlay.

## Features

- 🪶 **~88 KB native Android app** — zero bloat, no heavy frameworks, installs in seconds.
- ⬇️ **Zero-clutter Quick Settings tile** — launch Grok from the swipe-down panel; closing the card leaves nothing on screen. An optional floating bot bubble is available as a switch.
- 🤫 **Silent on-demand screen awareness** — screen context is captured only when you ask, never in the background.
- 🔐 **End-to-end encrypted bridge** — screen context and questions travel over an end-to-end encrypted bridge secured by your device's private pairing; replies return straight to the overlay.
- 💬 **Multi-turn conversational overlay** — translucent, scrollable chat that keeps recent context, with proactive visual understanding and live web research when needed.
- ✅ **Guided setup & remote controls** — a 5-step setup checklist lights up with green ✓ marks as each stage is completed, plus remote device controls such as silent mode.

## Test APK preview

| | |
|---|---|
| **File** | [device-control-v0.8.1-preview.apk](https://github.com/serenejay/Device-control-homepage/releases/download/v0.8.1-preview/device-control-v0.8.1-preview.apk) |
| **Version** | v0.8.1 (preview build) |
| **Size** | 90,568 bytes (~88 KB) |
| **SHA-256** | `a203a970a6d5ef1615d3c39de1a12af14d0a899c7403cd77977711bf193c89cb` |
| **Requires** | Android 8.0+ · Android 11+ recommended for silent on-demand screen context |

The public preview APK lets you explore the full v0.8.1 interface — the dark main screen, the 5-step green-checkmark setup checklist, the Quick Settings tile, the optional floating bubble and the translucent scrollable chat overlay. Live AI responses require pairing with a personal backend, so the preview will not return Grok answers on its own.

## Copyright

© 2026 Elliott Whiteside (Serenejay). All Rights Reserved.

Device Control is proprietary software. The preview APK is provided for evaluation and testing only. See [COPYRIGHT.md](COPYRIGHT.md).
