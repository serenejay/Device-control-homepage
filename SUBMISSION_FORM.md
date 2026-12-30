# Directory submission: copy-paste answers

Form: https://x.ai/bot/marketplace/submit-a-plugin

## Before you submit (Option A: plugin lives in the existing homepage repo)

1. **Use the existing public repo** `serenejay/Device-control-homepage`. The plugin files (`server.py`, `mcp.json`, `.mcp.json`, `.cursor-plugin/plugin.json`, `skills/device-control/SKILL.md`) sit at its root, so no separate plugin repo is needed.
2. **After it is pushed**, check that these links open publicly:
   - https://github.com/serenejay/Device-control-homepage
   - https://raw.githubusercontent.com/serenejay/Device-control-homepage/main/.cursor-plugin/plugin.json
   - https://raw.githubusercontent.com/serenejay/Device-control-homepage/main/assets/logo-512.png
   - https://github.com/serenejay/Device-control-homepage/blob/main/PRIVACY.md
   - https://github.com/serenejay/Device-control-homepage/releases/latest (should offer `android-widget-v1.5.3.apk`)

## 01 You and your organization

| Field | Answer |
|---|---|
| Work email | *(your email address)* |
| Organization | `Serenejay` |
| Organization handle | `serenejay` |

## 02 The plugin

| Field | Answer |
|---|---|
| MCP server URL or public GitHub repository | `https://github.com/serenejay/Device-control-homepage` |
| Logo URL | `https://raw.githubusercontent.com/serenejay/Device-control-homepage/main/assets/logo-512.png` |
| Website (optional) | `https://serenejay.github.io/Device-control-homepage/` |
| Privacy Policy (if asked) | `https://github.com/serenejay/Device-control-homepage/blob/main/PRIVACY.md` |
| Where should it be listed? | **Grok Bot** (Cursor optional) |

**What it does:**

```
Android Widget connects your Android phone to your Grok Bot. Check your phone's status, switch the ringer to silent or back to normal, and use Snap & Ask: open the chat card over any app, ask about what is on your screen, and read the answer right there. Screenshots are taken only when you tap Send and are encrypted with your own pairing secret. On-device Automations combine triggers, actions and constraints, including clock alarms, timers, saved places and recorded UI clicks. Setup is a guided checklist and needs no separate bot template.
```

## 03 Review

**How to test it:**

```
Offline (no phone needed): clone https://github.com/serenejay/Device-control-homepage, install the dependency with "pip install cryptography", then run "python3 server.py --self-test". It checks the MCP JSON-RPC handshake, the plugin tools (including the geofence tools) and the AES-256-GCM / HMAC-SHA256 round-trips, and sends no network traffic.

End-to-end: install android-widget-v1.5.3.apk from https://github.com/serenejay/Device-control-homepage/releases/latest on an Android 11+ phone and complete the app's checklist. Save the pairing code shown in the app as the secret DEVICE_CONTROL_PAIRING. Ask the bot to set up Android Widget Snap & Ask; it creates a muted webhook routine and gives you its Webhook URL, which you paste into the app. Then ask the bot for the phone status or to turn silent mode on, and on the phone open the Android Widget chat card, ask a question and tap Send to see the answer in the card.

Accessibility takes one screenshot when the user taps Send, and also supports on-device UI macro recording, replay and optional watchers. There is no background screen recording. Full steps: REVIEWER_GUIDE.md in the repository.
```

Tick **"I've tested it locally and in the app, and it works as expected"** only after you have tried the v1.5.3 app with the plugin yourself, then submit. Every submission is reviewed before it is listed.
