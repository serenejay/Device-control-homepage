# Android Widget: reviewer guide

Thank you for reviewing **Android Widget**. This plugin is a small local MCP server (`server.py`) plus a setup skill. It connects a user's own Android phone (running the Android Widget app) to their Grok Bot.

## 1. Offline test (no phone, no account, no network)

Requirements: Python 3.8+ and `pip install cryptography`.

```bash
python3 server.py --self-test
```

Expected: ten `self-test OK` lines and `self-test PASSED ... no live MQTT or network traffic sent`.

It checks:
- the JSON-RPC `initialize`, `notifications/initialized`, `ping`, `tools/list` and `tools/call` flow over stdio;
- HMAC-SHA256 signature vectors and AES-256-GCM encrypt/decrypt round-trips, including rejection of tampered data and wrong keys;
- clear errors when `DEVICE_CONTROL_PAIRING` is missing or malformed, without revealing any secret;
- that `device_fetch_screen` only accepts the paired phone's own `https://ntfy.sh/<topic>-screen/...` upload.

You can also talk to the server by hand:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' | python3 server.py
```

Without a pairing code, calling a phone tool returns a helpful setup message and makes no network connection.

## 2. End-to-end test with the Android app (optional)

1. On an Android 11+ phone, install `android-widget-v1.5.3.apk` from https://github.com/serenejay/Device-control-homepage/releases/latest. If Android shows "Restricted settings" for the sideloaded app, open App info → ⋮ → Allow restricted settings.
2. Complete the app's six-step checklist: Pairing Connected, Webhook URL, Silent Snap (Accessibility), Overlay Permission, Unrestricted battery and Bridge Listener Ready. On Android 13+, Allow Notifications is a separate button.
3. Save the pairing code shown in the app as the secret `DEVICE_CONTROL_PAIRING`.
4. Ask the bot to "set up Android Widget Snap & Ask". Following the bundled skill, it creates a muted webhook routine and gives you a Webhook URL. Paste that URL into the app's **Webhook URL** field.
5. Ask the bot "What's my phone status?" → `device_status` returns the ringer and mode.
6. Ask the bot "Put my phone on silent" → `device_silent_mode` with `enabled: true`. The ringer goes silent; Do Not Disturb is unchanged.
7. On the phone, open the Android Widget chat card (Quick Settings tile), type a question about the screen and tap **Send**. The answer appears in the card.

## 3. Privacy and Accessibility

- The Accessibility service takes a single screenshot of the current screen when the user taps **Send** in the chat card. It also records taps while the user records a UI macro, clicks buttons when a macro is replayed, and lets optional smart watchers notice chosen on-screen text in the app the user picked. This UI reading happens only on the phone. There is no background screen recording or keystroke reading.
- Screenshots, questions and replies are encrypted with AES-256-GCM using the user's own pairing secret. Commands and acknowledgements are signed with HMAC-SHA256.
- The plugin controls only the phone paired with the user's own pairing code, and only when the user (or their routine, acting on the user's request) calls a tool.
- The plugin contains no secrets. Each user supplies their own pairing code through their vault.
- Privacy Policy: https://github.com/serenejay/Device-control-homepage/blob/main/PRIVACY.md

## 4. Licensing

The connector plugin in this repository is MIT licensed. The Android Widget Android app and logo are proprietary, © 2026 Elliott Whiteside (Serenejay). See [LICENSE](LICENSE).
