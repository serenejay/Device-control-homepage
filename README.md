# Android Widget

<p align="center"><img src="assets/logo-512.png" alt="Android Widget logo" width="160"></p>

**Use your Grok Bot anywhere on Android — What's on your screen over any app / game, check phone status, toggle silent mode, (WIP device control)...**

🌐 **Live showcase:** https://serenejay.github.io/Device-control-homepage/
📦 **APK (v1.4.0, universal release):** [android-widget-v1.4.0.apk](https://github.com/serenejay/Device-control-homepage/releases/download/v1.4.0/android-widget-v1.4.0.apk) · [Release page](https://github.com/serenejay/Device-control-homepage/releases/tag/v1.4.0)
🔒 **Privacy Policy:** [privacy.html](https://serenejay.github.io/Device-control-homepage/privacy.html) · [PRIVACY.md](PRIVACY.md)

Android Widget is a tiny native Android app (~234 KB) that puts a translucent assistant chat right on top of whatever you're doing. Swipe down, tap the **Android Widget** Quick Settings tile, ask a question about what's on your screen, and read the answer without switching apps.

<p align="center">
  <img src="assets/hero-overlay.png" alt="Translucent multi-turn assistant chat overlay over an app" width="210">
  <img src="assets/quick-settings-tile.png" alt="Android Quick Settings panel with the Android Widget tile" width="210">
  <img src="assets/setup-checklist.png" alt="Android Widget setup checklist with green checkmarks" width="210">
  <img src="assets/geofences-editor.png" alt="Android Widget Geofences map editor with circular radius and enter/leave actions" width="210">
</p>

*Illustrative mockups of the app experience.*

## Demo video

🎬 **[Watch the Android Widget v1.1.0 feature walkthrough (MP4)](https://raw.githubusercontent.com/serenejay/Device-control-homepage/main/assets/demo.mp4)** — Quick Settings launch, translucent glass chat with clickable links & corner resize, Highlight & Ask crop, and visual Geofences.

## How it works

1. **Swipe down & tap Android Widget.** Open the Android Quick Settings panel and tap the **Android Widget** tile over any app. The shade closes and the translucent chat card opens right over your current screen.
2. **Ask anything.** Type a question and press Send — or just press Send to ask “What is on my screen?”. Android Widget quietly captures on-demand screen context: no recording icon, no “share screen” pop-ups and no app switching.
3. **Keep chatting.** Your question appears as **You:**, followed by **Assistant: Thinking…**, then the answer. Follow-ups continue the same scrollable, multi-turn conversation in the glass overlay.

## Features

- 🏠 **Home-screen widget (v1.4.0)** — a native Android home-screen widget with your assistant's last reply and 1-tap **Ask**, **Mic** and **Bubble** buttons; no timed refreshes, so no background battery use.
- ♾️ **Unrestricted battery check (v1.4.0)** — the setup checklist shows a green ✓ when Android won't pause the background listener and opens the standard battery settings in one tap.
- 🪶 **~234 KB native Android app** — zero bloat, no heavy frameworks, installs in seconds.
- ⬇️ **Zero-clutter Quick Settings tile** — launch the chat from the swipe-down panel; closing the card leaves nothing on screen. An optional floating bot bubble is available as a switch.
- 🤫 **Silent on-demand screen awareness** — screen context is captured only when you ask, never in the background.
- 🔐 **End-to-end encrypted bridge** — screen context and questions travel over an end-to-end encrypted bridge secured by your device's private pairing; replies return straight to the overlay.
- 💬 **Multi-turn conversational overlay** — translucent, scrollable chat that keeps recent context, with proactive visual understanding and live web research when needed.
- ✅ **Guided setup & remote controls** — a 6-step setup checklist (including your own Webhook URL) lights up with green ✓ marks as each stage is completed, plus remote device controls such as silent mode.
- 🎯 **Highlight & Ask (Lens-style crop)** — tap the crop icon and drag a box over any part of your screen (no blur or dimming) so your assistant focuses on just that area.
- 📍 **Geofences (Location Macros)** — drop a pin on an interactive OpenStreetMap map, adjust the circular radius (100–2000 m), and run On Enter / On Leave actions (Silent, Volume, Notification, Send to Grok, or Run Macro) — set up visually in the app or from Grok Bot chat.
- 🖱️ **UI Clicking Macros** — record a series of app opens and UI clicks by demonstration, then replay them with one tap from a home-screen shortcut, a Geofence (*Run Macro*), or Grok Bot chat. Replays run 100% locally on your phone, with zero AI usage.
- 👀 **Smart Watchers (optional)** — on-device watchers that react when chosen text or buttons appear in an app you pick, and run a local action for you.
- 🔗 **Resizable overlay, clickable links & long-press copy** — drag the bottom-right grip to resize the chat card live, tap links straight into your browser, and long-press any reply to copy.

## Download v1.4.0 (universal release)

| | |
|---|---|
| **File** | [android-widget-v1.4.0.apk](https://github.com/serenejay/Device-control-homepage/releases/download/v1.4.0/android-widget-v1.4.0.apk) |
| **Version** | v1.4.0 (universal release) |
| **Size** | 239,126 bytes (~234 KB) |
| **SHA-256** | `c29742a51f7e25a1e415643c0763d5ccf6ac13bd25944615c6e1702407565283` |
| **Requires** | Android 8.0+ · Android 11+ recommended for silent on-demand screen context |

v1.4.0 is the universal release: it contains no built-in endpoint. Each user pastes their own assistant's **Webhook URL** (https://) in the app, taps Save, and shares their pairing code with their assistant. If Android 13+ blocks Accessibility after sideloading, the in-app **Restricted Settings?** button explains how to allow it.

## What's new in v1.1.0: Geofences (Location Macros)

- A **Geofences** screen in the app: drop a pin on an OpenStreetMap map, set the radius (100-2000 m) with a slider, and choose **On Enter** / **On Leave** actions: Silent On, Silent Off (ringer only, never Do Not Disturb), Set Volume, Show Notification, or Send to Grok.
- **Test Enter / Test Leave** buttons try the actions straight away.
- Set up from chat too: ask your Grok Bot "set up a trigger at Antrim Tesco..." and it creates the geofence on your phone; adjust it on the map in the app.
- Location permission is optional and only requested when you use Geofences. Saved places stay on your phone.

## What's new in v1.4.0: Home-screen widget & Unrestricted battery check

- **Native home-screen widget:** long-press your home screen, choose **Widgets**, and add **Android Widget**. The dark glass card shows your assistant's last reply with three 1-tap buttons: **Ask** (opens the glass chat card), **Mic** (opens the chat card and starts voice input) and **Bubble** (turns the floating bubble on or off).
- **Zero background polling:** the widget never refreshes on a timer. It only redraws when a new reply arrives, when the bubble is toggled, or when you add or resize it.
- **Unrestricted battery:** the setup checklist's battery step is now **Unrestricted battery**, with a green ✓ when Android won't pause the background listener. Tapping it opens Android's standard battery-optimisation list, which helps Samsung, Oppo and Xiaomi phones keep the listener and triggers alive.
- No new permissions. The v1.3.1 location/battery fix is unchanged. Upgrades cleanly over v1.3.1.

## What's new in v1.3.1: Location & battery fix

- **Fixed the constant location indicator and battery drain** some phones showed after v1.3.0. The Device Triggers monitor was re-reading the Wi-Fi network name (SSID) every time Wi-Fi signal details changed, and on Android 10+ reading the SSID counts as a location access, so Android kept showing the location indicator for Android Widget.
- The app now watches only real Wi-Fi connect/disconnect events, and reads the network name **only** when an enabled Wi-Fi trigger actually filters by network name, and only once per connect. Wi-Fi triggers without a network name never touch location-sensitive Wi-Fi info.
- The Geofences map's one-shot "locate me" request is now cancelled as soon as you leave the screen.
- Geofences still use Android's built-in proximity alerts, only while at least one geofence is enabled. No new permissions.

## What's new in v1.3.0

- **Mic button (voice input):** tap **Mic** next to the chat box and speak your question. Android's built-in speech recognition (on-device when available) fills the box; check it and tap **Send**. The microphone permission is optional and only asked the first time you tap Mic.
- **Share to Android Widget:** share a link, text or image from any app and pick **Ask Android Widget**. The chat card opens pre-filled, or with the shared image attached ready to ask about.
- **Clipboard bridge:** every assistant reply in the chat card has a **Copy** button, and your Grok Bot can copy a draft to your phone's clipboard (`device_clipboard_set`) for quick pasting into messages or posts.
- **Quick prompt chips:** **Explain**, **Summarize** and **Run Macro** (lists your saved macros to run one with a tap).
- **Backup & Restore:** **Export Backup** / **Import Backup** on the main screen save and restore geofences, UI macros, watchers, device triggers, Webhook URL and pairing in one JSON file using Android's file picker (no storage permission). The backup contains your pairing secret, so keep it private.
- **Device Triggers:** free on-device rules for **Wi-Fi connected/disconnected** (optional network name), **charger plugged in/unplugged** and **battery low** (choose the %), with an optional time window including overnight ranges such as 22:00–07:00. Actions: Silent On, Silent Off, Run Macro, Show Notification, or Ping Grok. Manage them in **Android Widget > Device Triggers** or from chat (`device_trigger_list`, `device_trigger_toggle`, `device_trigger_delete`). Triggers run while the Bridge Listener is active.
- The main screen now shows the real app version.

## What's new in v1.2.2: UI Clicking Macros

- **Record by demonstration:** in **Android Widget > Macros**, tap **+ Record Macro**, tap the recording notification to start, then open apps and click buttons as usual. The live step count shows in the notification; tap **Stop & Save** and give it a name. The notification panel, Quick Settings, keyboards and system screens are left out of recordings.
- **Replay anytime:** press **Run** in the Macros list, pin the macro to your **home screen** as a one-tap icon, choose **Run Macro** as a Geofence On Enter / On Leave action, or ask your Grok Bot ("run my morning macro").
- **Reliable playback:** on replay, the macro waits for each app to open and for each button to appear before clicking it.
- **Smart Watchers:** optional on-device watchers listed alongside your macros, which you can switch on or off in the app or from chat.
- **Private and free to run:** recordings, macros and watchers are stored and run only on your phone. Replaying a macro uses no AI.
- After updating, toggle the **Android Widget** Accessibility service **off and on once** so Android enables UI reading and taps.

## Grok Bot Plugin

This repository also serves as the installable **Grok Bot MCP plugin** for Android Widget: the local MCP server [`server.py`](server.py) (manifests [`.cursor-plugin/plugin.json`](.cursor-plugin/plugin.json) and [`mcp.json`](mcp.json)) plus the bundled setup skill [`skills/device-control/SKILL.md`](skills/device-control/SKILL.md). No separate bot template is needed. Reviewers: see [`REVIEWER_GUIDE.md`](REVIEWER_GUIDE.md). Test offline with `python3 server.py --self-test` (needs `pip install cryptography`).

The connector plugin files are MIT licensed (see [`LICENSE`](LICENSE)). The Android Widget Android app, homepage content and logo remain proprietary; see [`COPYRIGHT.md`](COPYRIGHT.md).

## Copyright

© 2026 Elliott Whiteside (Serenejay). All Rights Reserved.

Android Widget is proprietary software. See the [Privacy Policy](PRIVACY.md). See [COPYRIGHT.md](COPYRIGHT.md).
