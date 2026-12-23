# Device Control

<p align="center"><img src="assets/logo-512.png" alt="Device Control logo" width="160"></p>

**Bring your AI assistant over any Android app in one swipe — with zero screen clutter.**

🌐 **Live showcase:** https://serenejay.github.io/Device-control-homepage/
📦 **APK (v1.0.0, universal release):** [device-control-v1.0.0.apk](https://github.com/serenejay/Device-control-homepage/releases/download/v1.0.0/device-control-v1.0.0.apk) · [Release page](https://github.com/serenejay/Device-control-homepage/releases/tag/v1.0.0)
🔒 **Privacy Policy:** [privacy.html](https://serenejay.github.io/Device-control-homepage/privacy.html) · [PRIVACY.md](PRIVACY.md)

Device Control is a tiny native Android app (~149 KB) that puts a translucent assistant chat right on top of whatever you're doing. Swipe down, tap the **Device Control** Quick Settings tile, ask a question about what's on your screen, and read the answer without switching apps.

<p align="center">
  <img src="assets/hero-overlay.png" alt="Translucent multi-turn assistant chat overlay over an app" width="260">
  <img src="assets/quick-settings-tile.png" alt="Android Quick Settings panel with the Device Control tile" width="260">
  <img src="assets/setup-checklist.png" alt="Device Control setup checklist with green checkmarks" width="260">
</p>

*Illustrative mockups of the v0.8.1 experience.*

## How it works

1. **Swipe down & tap Device Control.** Open the Android Quick Settings panel and tap the **Device Control** tile over any app. The shade closes and the translucent chat card opens right over your current screen.
2. **Ask anything.** Type a question and press Send — or just press Send to ask “What is on my screen?”. Device Control quietly captures on-demand screen context: no recording icon, no “share screen” pop-ups and no app switching.
3. **Keep chatting.** Your question appears as **You:**, followed by **Assistant: Thinking…**, then the answer. Follow-ups continue the same scrollable, multi-turn conversation in the glass overlay.

## Features

- 🪶 **~149 KB native Android app** — zero bloat, no heavy frameworks, installs in seconds.
- ⬇️ **Zero-clutter Quick Settings tile** — launch the chat from the swipe-down panel; closing the card leaves nothing on screen. An optional floating bot bubble is available as a switch.
- 🤫 **Silent on-demand screen awareness** — screen context is captured only when you ask, never in the background.
- 🔐 **End-to-end encrypted bridge** — screen context and questions travel over an end-to-end encrypted bridge secured by your device's private pairing; replies return straight to the overlay.
- 💬 **Multi-turn conversational overlay** — translucent, scrollable chat that keeps recent context, with proactive visual understanding and live web research when needed.
- ✅ **Guided setup & remote controls** — a 6-step setup checklist (including your own Webhook URL) lights up with green ✓ marks as each stage is completed, plus remote device controls such as silent mode.

## Download v1.0.0 (universal release)

| | |
|---|---|
| **File** | [device-control-v1.0.0.apk](https://github.com/serenejay/Device-control-homepage/releases/download/v1.0.0/device-control-v1.0.0.apk) |
| **Version** | v1.0.0 (universal release) |
| **Size** | 152,414 bytes (~149 KB) |
| **SHA-256** | `6c277084992e9bd79e3f8011e2cbc2a005cf92d0fb92a92eabe3ca20374106f8` |
| **Requires** | Android 8.0+ · Android 11+ recommended for silent on-demand screen context |

v1.0.0 is the universal release: it contains no built-in endpoint. Each user pastes their own assistant's **Webhook URL** (https://) in the app, taps Save, and shares their pairing code with their assistant. If Android 13+ blocks Accessibility after sideloading, the in-app **Restricted Settings?** button explains how to allow it.

## Grok Bot Plugin

This repository also serves as the installable **Grok Bot MCP plugin** for Device Control: the local MCP server [`server.py`](server.py) (manifests [`.cursor-plugin/plugin.json`](.cursor-plugin/plugin.json) and [`mcp.json`](mcp.json)) plus the bundled setup skill [`skills/device-control/SKILL.md`](skills/device-control/SKILL.md). No separate bot template is needed. Reviewers: see [`REVIEWER_GUIDE.md`](REVIEWER_GUIDE.md). Test offline with `python3 server.py --self-test` (needs `pip install cryptography`).

The connector plugin files are MIT licensed (see [`LICENSE`](LICENSE)). The Device Control Android app, homepage content and logo remain proprietary; see [`COPYRIGHT.md`](COPYRIGHT.md).

## Copyright

© 2026 Elliott Whiteside (Serenejay). All Rights Reserved.

Device Control is proprietary software. See the [Privacy Policy](PRIVACY.md). See [COPYRIGHT.md](COPYRIGHT.md).
