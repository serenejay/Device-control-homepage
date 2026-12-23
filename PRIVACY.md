# Android Widget — Privacy Policy

**Last updated:** 23 December 2026

Android Widget is an Android app made by Elliott Whiteside (Serenejay). This policy explains what the app does with your data.

## Summary

- Screenshots are taken **only on demand**, when you tap **Send** in the chat card.
- Screenshots and questions are **encrypted end-to-end** (AES-256-GCM) with your own pairing secret.
- **No background tracking.** The app never records, watches or monitors your screen in the background, and never reads keystrokes.
- **No analytics, no ads, no tracking SDKs.** The developer runs no server that collects your data.
- You can delete everything by clearing the app's data or uninstalling it.

## What the app accesses

| Permission / feature | Why it is used |
|---|---|
| Accessibility service (screenshot) | Takes a single screenshot of the current screen when you tap Send. Used for nothing else. |
| Display over other apps | Shows the translucent chat card over the app you are using. |
| Do Not Disturb access (optional) | Lets you or your paired assistant switch silent mode on or off. |
| Internet | Sends your encrypted screenshot and question, and receives encrypted replies. |
| Notifications, foreground service, battery exemption | Keeps the small bridge that receives replies running reliably. |
| Location and background location (optional, v1.1.0) | Used only if you open or enable **Geofences** (location macros). Android's built-in proximity alerts detect when your phone enters or leaves a place you saved. The app asks for this permission only when you use Geofences. |
| Start at boot | Re-registers your saved geofences after the phone restarts. |

## Geofences (optional)

Geofences are off until you create one. Saved places (name, coordinates, radius and actions) are stored only in the app's private storage on your phone. Your coordinates are **never uploaded** by the geofence feature. The map editor loads map images from OpenStreetMap and the Leaflet library from the unpkg.com CDN, so those services see the map area you view and your IP address, like any map website. Place search sends the text you type to OpenStreetMap Nominatim. If you choose the **Send to Grok** action, entering or leaving that place sends a small signed message (the geofence name, enter or leave, and your chosen message) to the Webhook URL you entered yourself. Silent, volume and notification actions run entirely on the phone. Silent actions change the ringer only and never turn on Do Not Disturb.

## Where your data goes

1. When you tap **Send**, the app captures one screenshot, scales it down and encrypts it with AES-256-GCM using your pairing secret.
2. The encrypted screenshot is uploaded to a private, randomly named topic on the public relay **ntfy.sh**. Without your pairing secret it cannot be read.
3. The app then sends a small signed message (containing the encrypted question and the attachment link) to the **Webhook URL you entered yourself** in the app. This points to your own assistant routine.
4. Your assistant decrypts the screenshot and question with your pairing secret and sends an encrypted reply back to the chat card.

Your pairing code and webhook URL are stored only in the app's private storage on your phone. Android backup is disabled for the app.

## Third parties

The relay (ntfy.sh) and your chosen assistant provider process encrypted data in transit. Their own privacy policies apply to their services. Android Widget does not sell or share your data.

## Data retention and deletion

Encrypted screenshots on the relay expire automatically after a short time. To remove all local data (pairing code, webhook URL, saved geofences and settings), go to **Settings → Apps → Android Widget → Storage → Clear data**, or uninstall the app.

## Children

Android Widget is not directed at children and does not knowingly collect personal information from anyone.

## Changes

If this policy changes, the updated version will be posted on this page with a new date.

## Contact

Questions can be raised through the [Device-control-homepage repository](https://github.com/serenejay/Device-control-homepage).

© 2026 Elliott Whiteside (Serenejay). All Rights Reserved.
