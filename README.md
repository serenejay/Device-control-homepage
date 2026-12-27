# Android Widget

<p align="center"><img src="assets/logo-512.png" alt="Android Widget logo" width="160"></p>

**Use your Grok Bot anywhere on Android — What's on your screen over any app / game, check phone status, toggle silent mode, (WIP device control)...**

🌐 **Live showcase:** https://serenejay.github.io/Device-control-homepage/
📦 **APK (v1.5.1, universal release):** [android-widget-v1.5.1.apk](https://github.com/serenejay/Device-control-homepage/releases/download/v1.5.1/android-widget-v1.5.1.apk) · [Release page](https://github.com/serenejay/Device-control-homepage/releases/tag/v1.5.1)
🔒 **Privacy Policy:** [privacy.html](https://serenejay.github.io/Device-control-homepage/privacy.html) · [PRIVACY.md](PRIVACY.md)

Android Widget is a tiny native Android app (~281 KB) that puts a translucent assistant chat right on top of whatever you're doing. Swipe down, tap the **Android Widget** Quick Settings tile, ask a question about what's on your screen, and read the answer without switching apps.

<p align="center">
  <img src="assets/hero-overlay.png" alt="Translucent multi-turn assistant chat overlay over an app" width="210">
  <img src="assets/quick-settings-tile.png" alt="Android Quick Settings panel with the Android Widget tile" width="210">
  <img src="assets/setup-checklist.png" alt="Android Widget setup checklist with green checkmarks" width="210">
  <img src="assets/automations-list.png" alt="Android Widget Automations list with triggers, actions and constraints" width="210">
  <img src="assets/automation-editor.png" alt="Android Widget automation editor with Triggers, ordered Actions and Constraints" width="210">
  <img src="assets/geofence-locations.png" alt="Android Widget Set Geo-fence locations screen with saved places" width="210">
</p>

*Illustrative mockups of the app experience.*

## How it works

1. **Swipe down & tap Android Widget.** Open the Android Quick Settings panel and tap the **Android Widget** tile over any app. The shade closes and the translucent chat card opens right over your current screen.
2. **Ask anything.** Type a question and press Send — or just press Send to ask “What is on my screen?”. Android Widget quietly captures on-demand screen context: no recording icon, no “share screen” pop-ups and no app switching.
3. **Keep chatting.** Your question appears as **You:**, followed by **Assistant: Thinking…**, then the answer. Follow-ups continue the same scrollable, multi-turn conversation in the glass overlay.

## Features

- 🎨 **Instant Light & Dark themes (v1.4.5)** — independent **App Theme** and **Widget UI Theme** settings (**Auto**, **Light** or **Dark**, both saved in backups) switch instantly across every app screen and the floating overlay and bubble. A 1-tap **☀ / ☾** button on the floating chat card's top bar flips the widget between frosted Light glass and Dark glass anytime, without leaving what you're doing. Auto follows your phone's light/dark setting.
- 🪶 **~281 KB native Android app** — zero bloat, no heavy frameworks, installs in seconds.
- ⬇️ **Zero-clutter Quick Settings tile** — launch the chat from the swipe-down panel; closing the card leaves nothing on screen. An optional floating bot bubble is available as a switch.
- 🤫 **Silent on-demand screen awareness** — screen context is captured only when you ask, never in the background.
- 🔐 **End-to-end encrypted bridge** — screen context and questions travel over an end-to-end encrypted bridge secured by your device's private pairing; replies return straight to the overlay.
- 💬 **Multi-turn conversational overlay** — translucent, scrollable chat that keeps recent context, with proactive visual understanding and live web research when needed.
- ✅ **Guided setup with green checkmarks** — the app guides you through setup step by step, lighting up a live green ✓ as each stage is completed, so nothing gets missed. The six checklist steps are **Pairing Connected**, **Webhook URL**, **Silent Snap (Accessibility)**, **Overlay Permission**, **Unrestricted battery** (so Android won't pause the background listener — one tap opens the standard battery settings, handy on Samsung, Oppo and Xiaomi phones) and **Bridge Listener Ready**. Notifications are separate: on Android 13+, **Allow Notifications** is its own button on the Bridge & Activity card. Remote device controls such as silent mode are built in.
- ⚙️ **Automations** — one screen with **Triggers**, ordered **Actions** and optional **Constraints**. Triggers include time of day, a repeating interval, a named countdown finishing, Wi-Fi, charger, battery, and entering or leaving a saved place. Actions can include **Set Clock Alarm**, **Start Clock Timer**, **Wait**, starting or cancelling a named countdown, silent mode, volume, a notification, Send to Grok, Open App and UI Click. Constraints can require a time window, certain days, charging state, battery level or screen state. Watchers and recorded tap macros are listed here too.
- 🎯 **Highlight & Ask (Lens-style crop)** — tap the crop icon and drag a box over any part of your screen (no blur or dimming) so your assistant focuses on just that area.
- 📍 **Set Geo-fence locations** — save named places such as Home or Work. Drop a pin on an interactive OpenStreetMap map and adjust the circular radius (100–2000 m). Entering or leaving a place is chosen later as a trigger in **Automations**.
- 🖱️ **UI Click** — recorded tap macros are listed in **Automations**. Add a **UI Click** action and choose **Record new UI clicks**, or reuse a saved recording. Leave the app, tap the notification to start, then tap **Stop & Save**. The app returns to that automation with the recording added; if it does not reopen, tap **Back to your automation**. Replays run locally on your phone, with zero AI usage.
- 👀 **Smart Watchers (optional)** — on-device watchers that react when chosen text or buttons appear in an app you pick, and run a local action for you.
- 🔗 **Resizable overlay, clickable links & long-press copy** — drag the bottom-right grip to resize the chat card live, tap links straight into your browser, and long-press any reply to copy.

## Download v1.5.1 (universal release)

| | |
|---|---|
| **File** | [android-widget-v1.5.1.apk](https://github.com/serenejay/Device-control-homepage/releases/download/v1.5.1/android-widget-v1.5.1.apk) |
| **Version** | v1.5.1 (universal release) |
| **Size** | 287,649 bytes (~281 KB) |
| **SHA-256** | `bb4696b3c91fe7d5bb9636944481c0407984e9acf1da18dc5c1933d08458c4db` |
| **Requires** | Android 8.0+ · Android 11+ recommended for silent on-demand screen context |

v1.5.1 is the universal release: it contains no built-in endpoint. Each user pastes their own assistant's **Webhook URL** (https://) in the app, taps Save, and shares their pairing code with their assistant. If Android 13+ blocks Accessibility after sideloading, the in-app **Restricted Settings?** button explains how to allow it.

## What's new in v1.5.1: Automations

- The main screen keeps **Automations** and **Set Geo-fence locations**. Watchers and recorded tap macros are listed inside Automations.
- **Automations** uses **Triggers** (any one starts the rule), ordered **Actions**, and optional **Constraints** (all must be true).
- Clock and timer actions: **Set Clock Alarm**, **Start Clock Timer**, **Wait**, and named countdowns that can chain one automation to another. Schedules include **Time of Day** and a **Repeating Interval**.
- **Set Geo-fence locations** saves a place name, pin and radius. Enter or leave is chosen as a trigger in Automations.
- **UI Click** can record new taps from a notification and return to the same automation when recording stops.
- Saved Wi-Fi, charger, battery and old geofence actions move into Automations once.
- Adds clock-alarm and exact-alarm permissions for clock alarms, timers and schedules.

## What's new in v1.1.0: Geofences (Location Macros)

- A places screen, now called **Set Geo-fence locations**: drop a pin on an OpenStreetMap map and set the radius (100-2000 m) with a slider. From v1.5.1, arriving or leaving actions are set in **Automations**, not on this screen.
- **Test Enter / Test Leave** buttons try the actions straight away.
- Set up from chat too: ask your Grok Bot "set up a trigger at Antrim Tesco..." and it creates the geofence on your phone; adjust it on the map in the app.
- Location permission is optional and only requested when you use Geofences. Saved places stay on your phone.

## What's new in v1.4.5: Widget Light mode fix

- **Fixed the floating chat card turning black when Widget UI Theme was set to Light on Android 17.** The floating card and bubble are drawn by a background service, which doesn't carry the app's theme, so Android 17's Force Dark still inverted the Light colours there even though the app screens were fixed in v1.4.4.
- The floating card, bubble and highlight overlay are now created with the app's theme (Force Dark off), so **Widget UI Theme → Light** shows the real frosted light glass with dark text.
- Crisper Light look for the widget: brighter frosted glass, and a blue **Send** button with white text.
- No new permissions. Upgrades cleanly over v1.4.4.

## What's new in v1.4.4: Light mode fix & separate Widget UI Theme

- **Fixed Light mode turning pitch black on Android 17.** Android 17's Expanded Dark Theme was inverting the Light palette (and the white checkmarks) to black. The app now always uses a dark base theme with Force Dark switched off, so Light mode shows the real light colours.
- **Separate App Theme and Widget UI Theme.** The main screen now has two rows, **App Theme** and **Widget UI Theme**, each with **Auto**, **Light** and **Dark**, so the app screens and the floating chat card can use different looks.
- **1-tap Light/Dark button on the floating chat card.** A sun / moon button in the card's top row switches the widget between Light and Dark on the spot, without leaving the app you're in.
- Dialogs follow the App Theme, and backups save both theme choices.
- No new permissions. Upgrades cleanly over v1.4.3.

## What's new in v1.4.3: Light & Dark theme for the whole app

- **Theme now switches the whole app, not just the floating overlay.** Choosing **Auto**, **Light** or **Dark** under **Theme** in the main screen instantly recolours every app screen (main screen and the other app screens of that release) including the status and navigation bars, plus the floating overlay and bubble.
- Switching is instant: no restart, force-close or cache clear needed, and the main screen keeps its scroll position.
- In **Auto**, the app and overlay follow your phone's light/dark setting, including when it changes while the app is open.
- Light mode uses a clean light background with white cards and dark text; Dark keeps the existing dark look.
- No new permissions. Upgrades cleanly over v1.4.2 / v1.4.1.

## What's new in v1.4.2: Overlay theme fix

- **Fixed Auto / Light / Dark not switching the floating overlay on some phones (including Android 16/17).** Android's automatic dark-theme adjustment (Force Dark) could recolour the overlay drawn from the app's light base theme, so choosing Light or Dark looked the same.
- The app now uses a dark base theme and tells Android never to auto-adjust the overlay card or bubble, so your chosen **Light** (frosted light glass, dark text) or **Dark** (deeper dark glass, white text) palette is shown exactly as designed.
- Changing the theme now recolours the open overlay directly, the overlay re-reads the saved theme every time it opens, and the choice is saved immediately.
- No new permissions. Upgrades cleanly over v1.4.1 / v1.4.0.

## What's new in v1.4.1: Overlay themes

- **Auto / Light / Dark overlay theme:** pick a theme under **Overlay Theme** in the main screen. **Auto** follows your phone's light/dark setting, **Light** is a frosted light glass chat card, and **Dark** is the dark translucent glass look. The change applies to the floating overlay straight away, and your choice is kept in backups.
- The floating overlay chat card, Quick Settings tile and all other features are unchanged.
- The **Unrestricted battery** setup step from v1.4.0 stays.
- No new permissions. Upgrades cleanly over v1.4.0.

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
- **Device Triggers:** free on-device rules for **Wi-Fi connected/disconnected** (optional network name), **charger plugged in/unplugged** and **battery low** (choose the %), with an optional time window including overnight ranges such as 22:00–07:00. Actions: Silent On, Silent Off, Run Macro, Show Notification, or Ping Grok. They are now managed in **Automations** (chat can still list, turn on or off, and delete the migrated rules) (`device_trigger_list`, `device_trigger_toggle`, `device_trigger_delete`). Triggers run while the Bridge Listener is active.
- The main screen now shows the real app version.

## What's new in v1.2.2: UI Clicking Macros

- **Record by demonstration:** in **Android Widget > Automations**, under **Recorded tap macros**, tap **+ Record**, tap the recording notification to start, then open apps and click buttons as usual. The live step count shows in the notification; tap **Stop & Save** and give it a name. The notification panel, Quick Settings, keyboards and system screens are left out of recordings.
- **Replay anytime:** press **Play** under Recorded tap macros in Automations, pin the macro to your **home screen** as a one-tap icon, choose **UI Click** as an automation action, or ask your Grok Bot ("run my morning macro").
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
