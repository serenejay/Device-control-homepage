# Android Widget — Privacy Policy

**Last updated:** 27 December 2026

Android Widget is an Android app made by Elliott Whiteside (Serenejay). This policy explains what the app does with your data.

## Summary

- Screenshots are taken **only on demand**, when you tap **Send** in the chat card.
- Screenshots and questions are **encrypted end-to-end** (AES-256-GCM) with your own pairing secret.
- **No background tracking.** Screenshots are never taken in the background, and the app never reads keystrokes. Recorded UI macros and optional smart watchers read on-screen button labels only on your phone and never upload them.
- **No analytics, no ads, no tracking SDKs.** The developer runs no server that collects your data.
- You can delete everything by clearing the app's data or uninstalling it.

## What the app accesses

| Permission / feature | Why it is used |
|---|---|
| Accessibility service | Takes a single screenshot of the current screen when you tap Send. From v1.2.0 it also records your taps while you record a UI macro, clicks buttons when a macro is replayed, and lets optional smart watchers notice chosen on-screen text in the app you picked. This UI reading happens only on your phone. |
| Display over other apps | Shows the translucent chat card over the app you are using. |
| Do Not Disturb access (optional) | Lets you or your paired assistant switch silent mode on or off. |
| Internet | Sends your encrypted screenshot and question, and receives encrypted replies. |
| Notifications, foreground service, battery exemption | Keeps the small bridge that receives replies running reliably. |
| Location and background location (optional, v1.1.0) | Used only if you open or enable **Set Geo-fence locations**. Android's built-in proximity alerts detect when your phone enters or leaves a place you saved. The app asks for this permission only when you use Geofences. |
| Start at boot | Re-registers your saved places after the phone restarts, and reschedules automation times, countdowns and waits. |
| Microphone (optional, v1.3.0) | Used only when you tap the **Mic** button in the chat card to speak your question. Speech is turned into text by Android's built-in speech recognition service; Android Widget does not record or store audio. The permission is requested only the first time you tap Mic. |
| Shared text and images (v1.3.0) | When you share a link, text or image to **Ask Android Widget**, it is placed in the chat card. A shared image is sent to your paired assistant only when you tap Send. |
| Clipboard (v1.3.0) | The app writes to your clipboard only when you tap **Copy** on a reply (or long-press it), or when your paired assistant sends a signed copy-to-clipboard command. It never reads your clipboard. |
| Wi-Fi state and battery (v1.3.0) | Used only for optional Wi-Fi, charger and battery triggers in **Automations**. The app notices Wi-Fi connect/disconnect, charger plug/unplug and battery level on your phone to run your saved automations. Nothing is uploaded unless an automation uses Send to Grok. Since v1.3.1, a Wi-Fi trigger reads the Wi-Fi network name only when an enabled automation filters by network name, and only once when Wi-Fi connects or disconnects. |
| Backup files (v1.3.0) | **Export Backup** writes your settings to a file you choose, and **Import Backup** reads a file you choose, through Android's file picker. Backups include your pairing secret and Webhook URL, so keep them private. |
| Set alarm (`SET_ALARM`) | Lets an automation create an alarm in the phone's Clock app. |
| Exact alarms (`SCHEDULE_EXACT_ALARM`) | Lets time-of-day triggers, repeating intervals, named countdowns and longer waits fire at the chosen time. If exact alarms are not allowed, those schedules use approximate timing instead. |

## Geofences (optional)

Geofences are off until you create one. Saved places (name, coordinates and radius) are stored only in the app's private storage on your phone. Your coordinates are **never uploaded** by the geofence feature. The map editor loads map images from OpenStreetMap and the Leaflet library from the unpkg.com CDN, so those services see the map area you view and your IP address, like any map website. Place search sends the text you type to OpenStreetMap Nominatim. If an automation uses **Send to Grok** when you enter or leave a saved place, that sends a small signed message (the geofence name, enter or leave, and your chosen message) to the Webhook URL you entered yourself. Silent, volume, notification and Run Macro actions run entirely on the phone. Silent actions change the ringer only and never turn on Do Not Disturb.

## UI Clicking Macros and Smart Watchers (optional, v1.2.0)

Macros and watchers do nothing until you record, run or enable one. When you record a macro, the app saves the apps you open, the labels, descriptions and IDs of the buttons you click, tap positions and timing. Saved macros, pinned shortcuts and watchers (including the app and text each watcher looks for) are stored only in the app's private storage on your phone. Replaying a macro or running a watcher happens entirely on your phone. The Accessibility UI reading used for macros and watchers stays on your device and is **never uploaded**, unless you separately and explicitly use Screen & Ask by tapping Send. Macro and watcher commands from your paired assistant (list, run, delete, enable or disable) are encrypted with your pairing secret, like geofence commands.

## Voice Input, Sharing, Clipboard, Automations and Backup (optional)

- **Mic button:** speech-to-text uses Android's built-in speech recognition (on-device when your phone supports it). Audio is handled by that system service under its own privacy policy and is not stored by Android Widget. Only the recognised text goes into the chat box, and it is sent only when you tap Send.
- **Share sheet:** shared text, links or images stay on your phone until you tap Send.
- **Clipboard:** writing only; the app does not read your clipboard.
- **Automations:** automation rules, schedules, named countdowns and waits stay on your phone. An automation with the Send to Grok action sends its short message to your own Webhook URL, signed with your pairing secret. Clock alarm and clock timer actions ask the phone's Clock app to set the alarm or timer.
- **Backup:** backup files are saved wherever you choose and are never uploaded by the app.

## Where your data goes

1. When you tap **Send**, the app captures one screenshot, scales it down and encrypts it with AES-256-GCM using your pairing secret.
2. The encrypted screenshot is uploaded to a private, randomly named topic on the public relay **ntfy.sh**. Without your pairing secret it cannot be read.
3. The app then sends a small signed message (containing the encrypted question and the attachment link) to the **Webhook URL you entered yourself** in the app. This points to your own assistant routine.
4. Your assistant decrypts the screenshot and question with your pairing secret and sends an encrypted reply back to the chat card.

Your pairing code and webhook URL are stored only in the app's private storage on your phone. Android backup is disabled for the app.

## Third parties

The relay (ntfy.sh) and your chosen assistant provider process encrypted data in transit. Their own privacy policies apply to their services. Android Widget does not sell or share your data.

## Data retention and deletion

Encrypted screenshots on the relay expire automatically after a short time. To remove all local data (pairing code, webhook URL, saved places, automations, recorded macros, watchers and settings), go to **Settings → Apps → Android Widget → Storage → Clear data**, or uninstall the app.

## Children

Android Widget is not directed at children and does not knowingly collect personal information from anyone.

## Changes

If this policy changes, the updated version will be posted on this page with a new date.

## Contact

Questions can be raised through the [Device-control-homepage repository](https://github.com/serenejay/Device-control-homepage).

© 2026 Elliott Whiteside (Serenejay). All Rights Reserved.
