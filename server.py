#!/usr/bin/env python3
"""Android Widget MCP server (stdio, JSON-RPC 2.0, newline-delimited).

Lets a Grok Bot check and control the user's own paired Android phone running the
Android Widget app:
  device_status        - read ringer / silent / overlay / accessibility state
  device_silent_mode   - switch the ringer between silent and normal (never DND)
  device_send_reply    - show a short text reply in the phone's chat overlay
  device_fetch_screen  - download + decrypt a Snap & Ask screenshot and question
  device_geofence_list   - list the phone's geofences (location macros)
  device_geofence_set    - create or update a named geofence on the phone
  device_geofence_delete - delete a geofence by name or id
  device_geofence_toggle - enable or disable a geofence by name or id
  device_macro_list      - list the phone's UI macros and smart watchers
  device_macro_run       - run a saved UI macro by name or id
  device_macro_delete    - delete a saved UI macro by name or id
  device_watcher_toggle  - enable or disable a smart watcher by name or id
  device_clipboard_set   - copy text to the phone's clipboard (v1.3.0)
  device_trigger_list    - list the phone's device triggers (Wi-Fi / charger / battery, v1.3.0)
  device_trigger_toggle  - enable or disable a device trigger by name or id
  device_trigger_delete  - delete a device trigger by name or id

Wire protocol (same as the Android app):
  * Pairing code  dc1:<topic>:<secret>  read from $DEVICE_CONTROL_PAIRING.
  * Commands are JSON {v, id, ts, cmd, payload?, sig} published over MQTT 3.1.1 + TLS
    to broker.emqx.io:8883 on "<topic>/cmd"; the phone answers on "<topic>/ack".
  * sig = hex HMAC-SHA256(secret, "v:id:ts:cmd[:payload]").
  * Text payloads and screenshots are AES-256-GCM with key = SHA-256("dc-aes-v1:" + secret),
    stored as 12-byte IV + ciphertext + 16-byte tag.

Requires Python 3.8+ and the 'cryptography' package (pip install cryptography).
Run  python3 server.py --self-test  for an offline test (no network traffic).

MIT License - (c) 2026 Elliott Whiteside (Serenejay). The Android Widget Android
app itself is proprietary; see LICENSE.
"""
import base64
import hashlib
import hmac
import json
import os
import re
import socket
import ssl
import struct
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

SERVER_NAME = "device-control"
SERVER_VERSION = "1.5.1"
SUPPORTED_PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")
MQTT_HOST = "broker.emqx.io"
MQTT_PORT = 8883
NTFY_HOST = "ntfy.sh"
MAX_DOWNLOAD_BYTES = 12 * 1024 * 1024
MAX_REPLY_CHARS = 1500
DEFAULT_SCREEN_PATH = os.path.join(tempfile.gettempdir(), "device-control-screen.jpg")

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.exceptions import InvalidTag
    _CRYPTO_ERR = None
except Exception as _e:  # pragma: no cover
    AESGCM = None
    InvalidTag = Exception
    _CRYPTO_ERR = type(_e).__name__


class ToolError(Exception):
    """User-facing error. Messages never contain the pairing code or secret."""


# ---------------------------------------------------------------- crypto
def hmac_hex(secret, data):
    return hmac.new(secret.encode("utf-8"), data.encode("utf-8"), hashlib.sha256).hexdigest()


def cmd_canonical(v, i, ts, cmd, payload=""):
    return f"{v}:{i}:{ts}:{cmd}:{payload}" if payload else f"{v}:{i}:{ts}:{cmd}"


def ack_canonical(v, i, ts, ok, state, error):
    return f"{v}:{i}:{ts}:{'true' if ok else 'false'}:{state}:{error}"


def webhook_signature(secret, ts, raw_json_body):
    """Header value the phone sends as X-Device-Control-Signature."""
    return f"t={ts},v1={hmac_hex(secret, f'{ts}.{raw_json_body}')}"


def derive_aes_key(secret):
    return hashlib.sha256(("dc-aes-v1:" + secret).encode("utf-8")).digest()


def _need_crypto():
    if AESGCM is None:
        raise ToolError("The Python 'cryptography' package is not installed on this computer. "
                        "Install it with: pip install cryptography")


def encrypt_aes_gcm(secret, plaintext):
    _need_crypto()
    iv = os.urandom(12)
    return iv + AESGCM(derive_aes_key(secret)).encrypt(iv, plaintext, None)


def decrypt_aes_gcm(secret, blob):
    _need_crypto()
    if len(blob) < 28:
        raise ToolError("Encrypted data is too short or incomplete.")
    try:
        return AESGCM(derive_aes_key(secret)).decrypt(blob[:12], blob[12:], None)
    except InvalidTag:
        raise ToolError("Decryption failed: the data was not encrypted with this phone's pairing "
                        "secret, or it is damaged. Check that DEVICE_CONTROL_PAIRING matches the "
                        "pairing code shown in the Android Widget app.")


def b64_decode_loose(value):
    value = (value or "").strip()
    value = value.replace("-", "+").replace("_", "/")
    value += "=" * (-len(value) % 4)
    try:
        return base64.b64decode(value, validate=True)
    except Exception:
        raise ToolError("Value is not valid base64.")


PAIRING_HELP = ("Save your phone's pairing code (shown in the Android Widget app, format "
                "dc1:<topic>:<secret>) as the secret DEVICE_CONTROL_PAIRING in Settings -> Vault, "
                "then reconnect the Android Widget plugin.")


def parse_pairing(value):
    value = (value or "").strip()
    if not value:
        raise ToolError("DEVICE_CONTROL_PAIRING is not set. " + PAIRING_HELP)
    parts = value.split(":")
    if (len(parts) != 3 or parts[0] != "dc1" or not parts[1] or not parts[2]
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", parts[1])):
        raise ToolError("DEVICE_CONTROL_PAIRING is malformed (expected dc1:<topic>:<secret>). " + PAIRING_HELP)
    return parts[1], parts[2]


def get_pairing():
    return parse_pairing(os.environ.get("DEVICE_CONTROL_PAIRING"))


# ---------------------------------------------------------------- minimal MQTT 3.1.1 over TLS
def _encode_rem_len(n):
    out = bytearray()
    while True:
        b = n % 128
        n //= 128
        if n > 0:
            b |= 0x80
        out.append(b)
        if n == 0:
            return bytes(out)


def _encode_str(s):
    b = s.encode("utf-8")
    return struct.pack("!H", len(b)) + b


def _read_exact(sock, n):
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise EOFError("MQTT socket closed")
        buf.extend(chunk)
    return bytes(buf)


def _read_packet(sock):
    hdr = _read_exact(sock, 1)[0]
    mult, rem = 1, 0
    for _ in range(4):
        b = _read_exact(sock, 1)[0]
        rem += (b & 0x7F) * mult
        if (b & 0x80) == 0:
            break
        mult *= 128
    return hdr, (_read_exact(sock, rem) if rem else b"")


def mqtt_connect(timeout=12):
    cid = "dc-plugin-" + os.urandom(4).hex()
    ctx = ssl.create_default_context()
    raw = socket.create_connection((MQTT_HOST, MQTT_PORT), timeout=timeout)
    s = ctx.wrap_socket(raw, server_hostname=MQTT_HOST)
    s.settimeout(timeout)
    vh = _encode_str("MQTT") + bytes([4, 0x02]) + struct.pack("!H", 30)
    pl = _encode_str(cid)
    s.sendall(bytes([0x10]) + _encode_rem_len(len(vh) + len(pl)) + vh + pl)
    hdr, body = _read_packet(s)
    if hdr != 0x20 or len(body) < 2 or body[1] != 0:
        s.close()
        raise ToolError("The message broker refused the connection.")
    return s


def mqtt_subscribe(sock, topic):
    body = struct.pack("!H", 1) + _encode_str(topic) + bytes([0])
    sock.sendall(bytes([0x82]) + _encode_rem_len(len(body)) + body)
    hdr, _ = _read_packet(sock)
    if (hdr & 0xF0) != 0x90:
        raise ToolError("The message broker did not confirm the subscription.")


def mqtt_publish(sock, topic, payload):
    body = _encode_str(topic) + payload
    sock.sendall(bytes([0x30]) + _encode_rem_len(len(body)) + body)


def mqtt_parse_publish(hdr, body):
    if (hdr & 0xF0) != 0x30 or len(body) < 2:
        return None, None
    qos = (hdr >> 1) & 0x03
    tlen = struct.unpack("!H", body[:2])[0]
    pos = 2 + tlen + (2 if qos > 0 else 0)
    if pos > len(body):
        return None, None
    return body[2:2 + tlen].decode("utf-8", errors="replace"), body[pos:].decode("utf-8", errors="replace")


def build_command(secret, cmd, payload_text=None):
    i, ts = str(uuid.uuid4()), int(time.time())
    body = {"v": 1, "id": i, "ts": ts, "cmd": cmd}
    payload_b64 = ""
    if payload_text is not None:
        payload_b64 = base64.b64encode(encrypt_aes_gcm(secret, payload_text.encode("utf-8"))).decode("ascii")
        body["payload"] = payload_b64
    body["sig"] = hmac_hex(secret, cmd_canonical(1, i, ts, cmd, payload_b64))
    return i, json.dumps(body).encode("utf-8")


def send_command(cmd, payload_text=None, wait=12.0):
    """Publish a signed command and wait for the phone's signed ACK."""
    topic, secret = get_pairing()
    i, raw = build_command(secret, cmd, payload_text)
    try:
        sock = mqtt_connect(timeout=wait + 5)
    except ToolError:
        raise
    except Exception as e:
        raise ToolError(f"Could not reach the Android Widget message broker ({MQTT_HOST}:{MQTT_PORT}): "
                        f"{type(e).__name__}. Check the internet connection.")
    try:
        mqtt_subscribe(sock, f"{topic}/ack")
        mqtt_publish(sock, f"{topic}/cmd", raw)
        deadline = time.time() + wait
        while time.time() < deadline:
            sock.settimeout(max(0.5, deadline - time.time()))
            try:
                hdr, pkt = _read_packet(sock)
            except (socket.timeout, EOFError, ssl.SSLError):
                break
            if hdr == 0xD0:  # PINGRESP
                continue
            _, msg = mqtt_parse_publish(hdr, pkt)
            if not msg:
                continue
            try:
                a = json.loads(msg)
            except ValueError:
                continue
            if not isinstance(a, dict) or a.get("id") != i:
                continue
            data = str(a.get("data", "") or "")
            canon = ack_canonical(a.get("v"), a.get("id"), a.get("ts"), bool(a.get("ok")),
                                  a.get("state", ""), a.get("error", ""))
            if data:  # v1.1.0: geofence replies carry encrypted data, signed as "...:error:data"
                canon = canon + ":" + data
            exp = hmac_hex(secret, canon)
            if not hmac.compare_digest(exp, str(a.get("sig", "")).lower()):
                raise ToolError("The phone's reply had an invalid signature and was ignored.")
            return {"ok": bool(a.get("ok")), "state": str(a.get("state", "")), "error": str(a.get("error", "")),
                    "data": data, "_secret": secret}
        raise ToolError("No reply from the phone within %d seconds. Make sure the phone is online and "
                        "the Android Widget bridge/listener is running (open the app and check its "
                        "setup checklist)." % int(wait))
    finally:
        try:
            sock.close()
        except Exception:
            pass


def parse_state(state):
    """'ringer=silent, dnd=off, overlay=on, snap=ready' -> dict (tolerant of spaces/commas)."""
    out = {}
    for tok in re.split(r"[,\s]+", state or ""):
        if "=" in tok:
            k, v = tok.split("=", 1)
            if k:
                out[k] = v
        elif tok:
            out.setdefault("flags", []).append(tok)
    return out


def _ack_result(cmd, ack):
    res = {"command": cmd, "ok": ack["ok"], "state": ack["state"], "parsed_state": parse_state(ack["state"])}
    if ack["error"]:
        res["error"] = ack["error"]
    return res


# ---------------------------------------------------------------- screenshots
def jpeg_dimensions(data):
    if len(data) < 4 or data[:3] != b"\xff\xd8\xff":
        return None
    i, n = 2, len(data)
    while i + 9 < n:
        if data[i] != 0xFF:
            i += 1
            continue
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
            continue
        if i + 2 > n:
            break
        seg_len = struct.unpack(">H", data[i:i + 2])[0]
        if seg_len < 2 or i + seg_len > n:
            break
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF) and seg_len >= 7:
            h, w = struct.unpack(">HH", data[i + 3:i + 7])
            return w, h
        i += seg_len
    return None


def check_attachment_url(url, topic):
    """Only allow the paired phone's own encrypted upload on ntfy.sh (prevents SSRF / cross-device fetches)."""
    try:
        u = urllib.parse.urlsplit((url or "").strip())
    except ValueError:
        raise ToolError("attachment_url is not a valid URL.")
    if u.scheme != "https" or (u.hostname or "").lower() != NTFY_HOST or u.port not in (None, 443) or u.username:
        raise ToolError("attachment_url must be an https://ntfy.sh/ link from the Snap & Ask webhook.")
    path = urllib.parse.unquote(u.path)
    if not path.startswith(f"/{topic}-screen/") or ".." in path:
        raise ToolError("attachment_url does not belong to this paired phone (expected the "
                        "https://ntfy.sh/<your-topic>-screen/... upload).")
    return urllib.parse.urlunsplit(u)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download(url):
    opener = urllib.request.build_opener(_NoRedirect)
    req = urllib.request.Request(url, headers={"User-Agent": f"{SERVER_NAME}-plugin/{SERVER_VERSION}"})
    try:
        with opener.open(req, timeout=25) as resp:
            data = resp.read(MAX_DOWNLOAD_BYTES + 1)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise ToolError("The encrypted screenshot is no longer available (ntfy.sh attachments "
                            "expire after a few hours). Ask the user to send the question again from the phone.")
        raise ToolError(f"Downloading the screenshot failed (HTTP {e.code}).")
    except Exception as e:
        raise ToolError(f"Downloading the screenshot failed ({type(e).__name__}).")
    if len(data) > MAX_DOWNLOAD_BYTES:
        raise ToolError("The screenshot download is unexpectedly large; refusing it.")
    return data


def write_private(path, data):
    path = os.path.abspath(path)
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, mode=0o700, exist_ok=True)
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)
    return path


def decrypt_question(secret, q_enc):
    if not q_enc:
        return None
    return decrypt_aes_gcm(secret, b64_decode_loose(q_enc)).decode("utf-8", errors="replace")


# ---------------------------------------------------------------- tools
def _bool_arg(args, name):
    v = args.get(name)
    if isinstance(v, bool):
        return v
    if isinstance(v, str) and v.strip().lower() in ("true", "false"):
        return v.strip().lower() == "true"
    raise ToolError(f"'{name}' must be true or false.")


def tool_device_status(args):
    return _ack_result("status", send_command("status"))


def tool_device_silent_mode(args):
    enabled = _bool_arg(args, "enabled")
    cmd = "silent_on" if enabled else "silent_off"
    res = _ack_result(cmd, send_command(cmd))
    res["silent_requested"] = enabled
    return res


def tool_device_send_reply(args):
    text = args.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ToolError("'text' must be a non-empty string.")
    text = text.strip()
    truncated = len(text) > MAX_REPLY_CHARS
    if truncated:
        text = text[:MAX_REPLY_CHARS - 1] + "…"
    res = _ack_result("advice", send_command("advice", text))
    res["delivered_chars"] = len(text)
    if truncated:
        res["note"] = f"Reply was shortened to {MAX_REPLY_CHARS} characters for the phone overlay."
    return res


def tool_device_fetch_screen(args):
    topic, secret = get_pairing()
    url = (args.get("attachment_url") or "").strip()
    img_enc = (args.get("img_enc") or "").strip()
    out = (args.get("output_path") or "").strip() or DEFAULT_SCREEN_PATH
    if img_enc:
        blob = b64_decode_loose(img_enc)
        source = "img_enc"
    elif url:
        blob = download(check_attachment_url(url, topic))
        source = "attachment_url"
    else:
        raise ToolError("Provide 'attachment_url' (from the Snap & Ask webhook) or 'img_enc'.")
    dec = decrypt_aes_gcm(secret, blob)
    if len(dec) < 4 or dec[:3] != b"\xff\xd8\xff":
        raise ToolError("The decrypted screenshot is not a valid JPEG.")
    path = write_private(out, dec)
    dims = jpeg_dimensions(dec)
    question = decrypt_question(secret, (args.get("q_enc") or "").strip())
    return {
        "saved_path": path,
        "bytes": len(dec),
        "width": dims[0] if dims else None,
        "height": dims[1] if dims else None,
        "source": source,
        "question": question,
        "note": "Open saved_path to view the screenshot. Delete it when finished if it may contain private content.",
    }, dec


# ---------------------------------------------------------------- geofences (v1.1.0)
GEOFENCE_ACTIONS = {
    "": "none", "none": "none", "do_nothing": "none", "nothing": "none",
    "silent_on": "silent_on", "silent": "silent_on",
    "silent_off": "silent_off", "normal": "silent_off",
    "volume": "volume", "set_volume": "volume",
    "notify": "notify", "notification": "notify", "show_notification": "notify",
    "grok": "grok", "send_to_grok": "grok", "webhook": "grok",
    "macro": "macro", "run_macro": "macro", "ui_macro": "macro",
}
GEOFENCE_ERRORS = {
    "geofence_not_found": "No geofence with that name or id exists on the phone.",
    "name_required": "A geofence name is required.",
    "lat_lon_required": "A new geofence needs lat and lon. Geocode the place/address first and pass the coordinates.",
    "bad_lat": "lat must be between -90 and 90.",
    "bad_lon": "lon must be between -180 and 180.",
    "bad_action": "Unknown action. Use none, silent_on, silent_off, volume, notify, grok or macro.",
    "decrypt_failed": "The phone could not decrypt the request. Check the pairing code.",
    "unknown_cmd": "The phone does not support geofences yet. Install Android Widget v1.1.0 or newer.",
}


def _geo_action(args, key):
    if key not in args or args.get(key) is None:
        return None
    v = str(args.get(key)).strip().lower().replace("-", "_").replace(" ", "_")
    if v not in GEOFENCE_ACTIONS:
        raise ToolError("'%s' must be one of: none, silent_on, silent_off, volume, notify, grok or macro." % key)
    return GEOFENCE_ACTIONS[v]


def _geo_number(args, key, lo, hi):
    if key not in args or args.get(key) is None or args.get(key) == "":
        return None
    try:
        v = float(args.get(key))
    except (TypeError, ValueError):
        raise ToolError("'%s' must be a number." % key)
    if not (lo <= v <= hi):
        raise ToolError("'%s' must be between %g and %g." % (key, lo, hi))
    return v


def _geo_target(args):
    name = args.get("name")
    gid = args.get("id")
    out = {}
    if isinstance(gid, str) and gid.strip():
        out["id"] = gid.strip()
    if isinstance(name, str) and name.strip():
        out["name"] = name.strip()
    if not out:
        raise ToolError("Give the geofence 'name' (or 'id').")
    return out


def _geo_send(cmd, payload_obj=None):
    ack = send_command(cmd, None if payload_obj is None else json.dumps(payload_obj))
    res = {"command": cmd, "ok": ack["ok"]}
    if ack["error"]:
        res["error"] = GEOFENCE_ERRORS.get(ack["error"], ack["error"])
    if ack.get("data"):
        try:
            res.update(json.loads(decrypt_aes_gcm(ack["_secret"], base64.b64decode(ack["data"])).decode("utf-8")))
        except ToolError:
            raise
        except Exception:
            raise ToolError("The phone's geofence reply could not be read.")
    return res


def tool_device_geofence_list(args):
    return _geo_send("geofence_list")


def tool_device_geofence_set(args):
    payload = {}
    for k in ("name", "id"):
        v = args.get(k)
        if isinstance(v, str) and v.strip():
            payload[k] = v.strip()[:60]
    if "name" not in payload and "id" not in payload:
        raise ToolError("'name' is required (e.g. \"Home\").")
    lat = _geo_number(args, "lat", -90, 90)
    lon = _geo_number(args, "lon", -180, 180)
    if (lat is None) != (lon is None):
        raise ToolError("Pass both 'lat' and 'lon', or neither when updating an existing geofence.")
    if lat is not None:
        payload["lat"], payload["lon"] = lat, lon
    radius = _geo_number(args, "radius_meters", 1, 100000)
    if radius is not None:
        payload["radius"] = int(round(max(100, min(2000, radius))))
    for k in ("enter_action", "leave_action"):
        a = _geo_action(args, k)
        if a is not None:
            payload[k] = a
    for k in ("enter_value", "leave_value"):
        if k in args and args.get(k) is not None:
            payload[k] = str(args.get(k))[:500]
    if "enabled" in args and args.get("enabled") is not None:
        payload["enabled"] = _bool_arg(args, "enabled")
    res = _geo_send("geofence_upsert", payload)
    res["hint"] = "The user can review or adjust this place in Android Widget > Set Geo-fence locations. Enter or leave actions are automations."
    return res


def tool_device_geofence_delete(args):
    return _geo_send("geofence_delete", _geo_target(args))


def tool_device_geofence_toggle(args):
    payload = _geo_target(args)
    if "enabled" in args and args.get("enabled") is not None:
        payload["enabled"] = _bool_arg(args, "enabled")
    return _geo_send("geofence_toggle", payload)


# ---------------------------------------------------------------- UI macros & smart watchers (v1.2.0+)
MACRO_ERRORS = {
    "macro_not_found": "No UI macro with that name or id exists on the phone. Use device_macro_list to see saved macros.",
    "watcher_not_found": "No smart watcher with that name or id exists on the phone. Use device_macro_list to see watchers.",
    "accessibility_not_enabled": "The Android Widget Accessibility service is not running, so macros cannot tap. "
                                 "Turn it on in Settings > Accessibility (after an app update, toggle it off and on once).",
    "decrypt_failed": "The phone could not decrypt the request. Check the pairing code.",
    "unknown_cmd": "The phone does not support UI macros yet. Install Android Widget v1.2.0 or newer.",
}


def _macro_target(args, kind):
    out = {}
    v = args.get("name_or_id")
    if isinstance(v, str) and v.strip():
        v = v.strip()
        out["id" if v.startswith(("m_", "w_")) else "name"] = v
    for k in ("id", "name"):
        x = args.get(k)
        if isinstance(x, str) and x.strip():
            out[k] = x.strip()
    if not out:
        raise ToolError("Give the %s 'name_or_id' (its name, or its id from device_macro_list)." % kind)
    return out


def _macro_send(cmd, payload_obj=None):
    ack = send_command(cmd, None if payload_obj is None else json.dumps(payload_obj))
    res = {"command": cmd, "ok": ack["ok"]}
    if ack["error"]:
        res["error"] = MACRO_ERRORS.get(ack["error"], ack["error"])
    if ack.get("data"):
        try:
            res.update(json.loads(decrypt_aes_gcm(ack["_secret"], base64.b64decode(ack["data"])).decode("utf-8")))
        except ToolError:
            raise
        except Exception:
            raise ToolError("The phone's macro reply could not be read.")
    return res


def tool_device_macro_list(args):
    return _macro_send("macro_list")


def tool_device_macro_run(args):
    return _macro_send("macro_run", _macro_target(args, "macro"))


def tool_device_macro_delete(args):
    return _macro_send("macro_delete", _macro_target(args, "macro"))


def tool_device_watcher_toggle(args):
    payload = _macro_target(args, "watcher")
    if "enabled" in args and args.get("enabled") is not None:
        payload["enabled"] = _bool_arg(args, "enabled")
    return _macro_send("watcher_toggle", payload)


# ---------------------------------------------------------------- clipboard & device triggers (v1.3.0)
MAX_CLIPBOARD_CHARS = 20000
TRIGGER_ERRORS = {
    "trigger_not_found": "No device trigger with that name or id exists on the phone. Use device_trigger_list to see saved triggers.",
    "empty_text": "There was no text to copy.",
    "clipboard_failed": "The phone could not write to its clipboard.",
    "clipboard_unavailable": "The phone's clipboard is not available.",
    "decrypt_failed": "The phone could not decrypt the request. Check the pairing code.",
    "unknown_cmd": "The phone does not support this command yet. Install Android Widget v1.3.0 or newer.",
}


def _trigger_send(cmd, payload_obj=None):
    ack = send_command(cmd, None if payload_obj is None else json.dumps(payload_obj))
    res = {"command": cmd, "ok": ack["ok"]}
    if ack["error"]:
        res["error"] = TRIGGER_ERRORS.get(ack["error"], ack["error"])
    if ack.get("data"):
        try:
            res.update(json.loads(decrypt_aes_gcm(ack["_secret"], base64.b64decode(ack["data"])).decode("utf-8")))
        except ToolError:
            raise
        except Exception:
            raise ToolError("The phone's reply could not be read.")
    return res


def _trigger_target(args):
    out = {}
    v = args.get("name_or_id")
    if isinstance(v, str) and v.strip():
        v = v.strip()
        out["id" if v.startswith("dt_") else "name"] = v
    for k in ("id", "name"):
        x = args.get(k)
        if isinstance(x, str) and x.strip():
            out[k] = x.strip()
    if not out:
        raise ToolError("Give the trigger 'name_or_id' (its name, or its id from device_trigger_list).")
    return out


def tool_device_clipboard_set(args):
    text = args.get("text")
    if not isinstance(text, str) or not text:
        raise ToolError("'text' must be a non-empty string.")
    if len(text) > MAX_CLIPBOARD_CHARS:
        raise ToolError("'text' is too long (max %d characters)." % MAX_CLIPBOARD_CHARS)
    payload = {"text": text}
    label = args.get("label")
    if isinstance(label, str) and label.strip():
        payload["label"] = label.strip()[:80]
    return _trigger_send("clipboard_set", payload)


def tool_device_trigger_list(args):
    return _trigger_send("device_trigger_list")


def tool_device_trigger_toggle(args):
    payload = _trigger_target(args)
    if "enabled" in args and args.get("enabled") is not None:
        payload["enabled"] = _bool_arg(args, "enabled")
    return _trigger_send("device_trigger_toggle", payload)


def tool_device_trigger_delete(args):
    return _trigger_send("device_trigger_delete", _trigger_target(args))


_TRIGGER_TARGET_PROPS = {
    "name_or_id": {"type": "string", "description": "Trigger name, or its id (starts with dt_)"},
    "name": {"type": "string"}, "id": {"type": "string"}}

_GEO_ACTION_SCHEMA = {"type": "string", "enum": ["none", "silent_on", "silent_off", "volume", "notify", "grok", "macro"]}
_GEO_ACTION_DESC = ("none, silent_on (ringer silent, never DND), silent_off (ringer normal), volume (value = percent 0-100), "
                    "notify (value = notification text), grok (value = message/instruction sent to the user's webhook routine), "
                    "macro (value = name of a saved UI macro to run, v1.2.0+)")

TOOLS = [
    {
        "name": "device_status",
        "description": "Check the paired Android phone: ringer mode (normal/vibrate/silent), silent mode, Do Not "
                       "Disturb state, whether the Android Widget chat overlay is on, and whether Accessibility "
                       "(needed for Snap & Ask screenshots) is ready. Read-only; changes nothing.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"title": "Phone status", "readOnlyHint": True, "openWorldHint": True},
    },
    {
        "name": "device_silent_mode",
        "description": "Turn the paired Android phone's ringer silent mode on (enabled=true) or off "
                       "(enabled=false, back to normal ringer). Never changes Do Not Disturb. Returns the "
                       "phone's confirmed state.",
        "inputSchema": {
            "type": "object",
            "properties": {"enabled": {"type": "boolean", "description": "true = ringer silent, false = ringer normal"}},
            "required": ["enabled"],
            "additionalProperties": False,
        },
        "annotations": {"title": "Silent mode", "readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
    },
    {
        "name": "device_send_reply",
        "description": "Show a short text reply in the Android Widget translucent chat overlay on the paired "
                       "phone (for example the answer to a Snap & Ask question). Keep it concise and plain text.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string", "description": "Reply text to show on the phone (max 1500 characters)."}},
            "required": ["text"],
            "additionalProperties": False,
        },
        "annotations": {"title": "Send reply to phone overlay", "readOnlyHint": False, "destructiveHint": False,
                        "openWorldHint": True},
    },
    {
        "name": "device_fetch_screen",
        "description": "Download and decrypt the screenshot from an Android Widget Snap & Ask request and save it "
                       "as a JPEG on this computer so you can view it. Pass attachment_url and q_enc exactly as "
                       "received in the Snap & Ask webhook body {v, ts, attachment_url, q_enc}. Returns the saved "
                       "file path, image size, and the user's decrypted question.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "attachment_url": {"type": "string", "description": "Encrypted screenshot URL from the webhook (https://ntfy.sh/<topic>-screen/...)."},
                "q_enc": {"type": "string", "description": "Encrypted question (base64) from the webhook, optional."},
                "img_enc": {"type": "string", "description": "Optional: base64 inline encrypted image, if a webhook ever carries one instead of attachment_url."},
                "output_path": {"type": "string", "description": "Optional local path for the decrypted JPEG (default: temp dir/device-control-screen.jpg)."},
            },
            "additionalProperties": False,
        },
        "annotations": {"title": "Fetch Snap & Ask screenshot", "readOnlyHint": False, "destructiveHint": False,
                        "openWorldHint": True},
    },

    {
        "name": "device_geofence_list",
        "description": "List the geofences (location macros) saved on the paired Android phone: name, id, coordinates, "
                       "radius, enabled, and whether location permission is granted. Enter or leave actions are stored as automations.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"title": "List geofences", "readOnlyHint": True, "openWorldHint": True},
    },
    {
        "name": "device_geofence_set",
        "description": "Create or update a named geofence on the paired phone (matched by id or case-insensitive name). "
                       "If the user names a place or address, geocode it first (PlacesSearch, OpenStreetMap Nominatim or web) "
                       "and pass lat and lon. radius_meters is clamped to 100-2000 (default 150). Actions: " + _GEO_ACTION_DESC + ". "
                       "The user can amend it visually in the app.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Geofence / macro name, e.g. Home, Tesco, Gym"},
                "id": {"type": "string", "description": "Existing geofence id (optional)"},
                "lat": {"type": "number", "description": "Latitude (required for a new geofence)"},
                "lon": {"type": "number", "description": "Longitude (required for a new geofence)"},
                "radius_meters": {"type": "number", "description": "Radius in metres, 100-2000 (default 150)"},
                "enter_action": dict(_GEO_ACTION_SCHEMA, description="Action when entering: " + _GEO_ACTION_DESC),
                "enter_value": {"type": "string", "description": "Volume percent, notification text, or message for Grok"},
                "leave_action": dict(_GEO_ACTION_SCHEMA, description="Action when leaving: " + _GEO_ACTION_DESC),
                "leave_value": {"type": "string", "description": "Volume percent, notification text, or message for Grok"},
                "enabled": {"type": "boolean"},
            },
            "additionalProperties": False,
        },
        "annotations": {"title": "Create or update a geofence", "readOnlyHint": False, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": True},
    },
    {
        "name": "device_geofence_delete",
        "description": "Delete a geofence from the paired phone by name or id.",
        "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}, "id": {"type": "string"}},
                        "additionalProperties": False},
        "annotations": {"title": "Delete a geofence", "readOnlyHint": False, "destructiveHint": True, "openWorldHint": True},
    },
    {
        "name": "device_geofence_toggle",
        "description": "Enable or disable a geofence on the paired phone by name or id (omit enabled to flip it).",
        "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}, "id": {"type": "string"},
                                                          "enabled": {"type": "boolean"}},
                        "additionalProperties": False},
        "annotations": {"title": "Enable or disable a geofence", "readOnlyHint": False, "destructiveHint": False,
                        "openWorldHint": True},
    },
    {
        "name": "device_macro_list",
        "description": "List the UI macros (recorded app opens and clicks) and smart watchers saved on the paired "
                       "Android phone, with their ids, step counts and enabled state.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"title": "List UI macros and watchers", "readOnlyHint": True, "openWorldHint": True},
    },
    {
        "name": "device_macro_run",
        "description": "Run a saved UI macro on the paired phone by name or id. The phone replays it locally.",
        "inputSchema": {"type": "object", "properties": {
            "name_or_id": {"type": "string", "description": "Macro name, or its id (starts with m_)"},
            "name": {"type": "string"}, "id": {"type": "string"}},
                        "additionalProperties": False},
        "annotations": {"title": "Run a UI macro", "readOnlyHint": False, "destructiveHint": False, "openWorldHint": True},
    },
    {
        "name": "device_macro_delete",
        "description": "Delete a saved UI macro from the paired phone by name or id.",
        "inputSchema": {"type": "object", "properties": {
            "name_or_id": {"type": "string", "description": "Macro name, or its id (starts with m_)"},
            "name": {"type": "string"}, "id": {"type": "string"}},
                        "additionalProperties": False},
        "annotations": {"title": "Delete a UI macro", "readOnlyHint": False, "destructiveHint": True, "openWorldHint": True},
    },
    {
        "name": "device_watcher_toggle",
        "description": "Enable or disable a smart watcher on the paired phone by name or id (omit enabled to flip it).",
        "inputSchema": {"type": "object", "properties": {
            "name_or_id": {"type": "string", "description": "Watcher name, or its id (starts with w_)"},
            "name": {"type": "string"}, "id": {"type": "string"}, "enabled": {"type": "boolean"}},
                        "additionalProperties": False},
        "annotations": {"title": "Enable or disable a smart watcher", "readOnlyHint": False, "destructiveHint": False,
                        "openWorldHint": True},
    },
    {
        "name": "device_clipboard_set",
        "description": "Copy text (for example a draft reply, link or note) to the paired phone's clipboard so the user can "
                       "paste it into any app with one tap. The phone shows 'Copied to clipboard'.",
        "inputSchema": {"type": "object", "properties": {
            "text": {"type": "string", "description": "Text to put on the phone's clipboard"},
            "label": {"type": "string", "description": "Optional clipboard label"}},
                        "required": ["text"], "additionalProperties": False},
        "annotations": {"title": "Copy text to the phone clipboard", "readOnlyHint": False, "destructiveHint": False,
                        "openWorldHint": True},
    },
    {
        "name": "device_trigger_list",
        "description": "List the device triggers saved on the paired phone (Wi-Fi connected/disconnected, charger plugged in/"
                       "unplugged, battery low), with their ids, optional time windows, actions and enabled state.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"title": "List device triggers", "readOnlyHint": True, "openWorldHint": True},
    },
    {
        "name": "device_trigger_toggle",
        "description": "Enable or disable a device trigger on the paired phone by name or id (omit enabled to flip it).",
        "inputSchema": {"type": "object", "properties": dict(_TRIGGER_TARGET_PROPS, enabled={"type": "boolean"}),
                        "additionalProperties": False},
        "annotations": {"title": "Enable or disable a device trigger", "readOnlyHint": False, "destructiveHint": False,
                        "openWorldHint": True},
    },
    {
        "name": "device_trigger_delete",
        "description": "Delete a device trigger from the paired phone by name or id.",
        "inputSchema": {"type": "object", "properties": dict(_TRIGGER_TARGET_PROPS), "additionalProperties": False},
        "annotations": {"title": "Delete a device trigger", "readOnlyHint": False, "destructiveHint": True,
                        "openWorldHint": True},
    },
]
HANDLERS = {
    "device_geofence_list": tool_device_geofence_list,
    "device_geofence_set": tool_device_geofence_set,
    "device_geofence_delete": tool_device_geofence_delete,
    "device_geofence_toggle": tool_device_geofence_toggle,
    "device_macro_list": tool_device_macro_list,
    "device_macro_run": tool_device_macro_run,
    "device_macro_delete": tool_device_macro_delete,
    "device_watcher_toggle": tool_device_watcher_toggle,
    "device_clipboard_set": tool_device_clipboard_set,
    "device_trigger_list": tool_device_trigger_list,
    "device_trigger_toggle": tool_device_trigger_toggle,
    "device_trigger_delete": tool_device_trigger_delete,
    "device_status": tool_device_status,
    "device_silent_mode": tool_device_silent_mode,
    "device_send_reply": tool_device_send_reply,
    "device_fetch_screen": tool_device_fetch_screen,
}


# ---------------------------------------------------------------- JSON-RPC / MCP
def _result(rid, result):
    return {"jsonrpc": "2.0", "id": rid, "result": result}


def _error(rid, code, message):
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": message}}


def _tool_text(obj, is_error=False, image=None):
    content = [{"type": "text", "text": json.dumps(obj, ensure_ascii=False, indent=2)}]
    if image is not None and len(image) <= 3 * 1024 * 1024:
        content.append({"type": "image", "data": base64.b64encode(image).decode("ascii"), "mimeType": "image/jpeg"})
    return {"content": content, "isError": is_error}


def handle(msg):
    """Return a response dict, or None for notifications."""
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or "method" not in msg:
        rid = msg.get("id") if isinstance(msg, dict) else None
        return _error(rid, -32600, "Invalid Request")
    method = msg.get("method")
    rid = msg.get("id")
    is_notification = "id" not in msg
    params = msg.get("params") or {}
    if is_notification:
        return None  # notifications/initialized, notifications/cancelled, ...
    if method == "initialize":
        want = params.get("protocolVersion") if isinstance(params, dict) else None
        ver = want if want in SUPPORTED_PROTOCOLS else SUPPORTED_PROTOCOLS[0]
        return _result(rid, {
            "protocolVersion": ver,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            "instructions": "Android Widget tools talk only to the user's own paired Android phone. "
                            "Requires the DEVICE_CONTROL_PAIRING secret. See the device-control skill for setup.",
        })
    if method == "ping":
        return _result(rid, {})
    if method == "tools/list":
        return _result(rid, {"tools": TOOLS})
    if method == "tools/call":
        if not isinstance(params, dict):
            return _error(rid, -32602, "Invalid params")
        name = params.get("name")
        args = params.get("arguments") or {}
        if name not in HANDLERS:
            return _error(rid, -32602, f"Unknown tool: {name}")
        if not isinstance(args, dict):
            return _result(rid, _tool_text({"error": "arguments must be an object"}, True))
        try:
            out = HANDLERS[name](args)
            if isinstance(out, tuple):
                return _result(rid, _tool_text(out[0], False, out[1]))
            return _result(rid, _tool_text(out, not out.get("ok", True)))
        except ToolError as e:
            return _result(rid, _tool_text({"ok": False, "error": str(e)}, True))
        except Exception as e:  # never leak internals that might include secrets
            return _result(rid, _tool_text({"ok": False, "error": f"Unexpected error ({type(e).__name__})."}, True))
    return _error(rid, -32601, f"Method not found: {method}")


def serve():
    stdin = sys.stdin.buffer
    stdout = sys.stdout.buffer
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line.decode("utf-8"))
        except ValueError:
            resp = _error(None, -32700, "Parse error")
        else:
            if isinstance(msg, list):  # legacy batch
                resp = [r for r in (handle(m) for m in msg) if r is not None] or None
            else:
                resp = handle(msg)
        if resp is not None:
            stdout.write((json.dumps(resp, ensure_ascii=False) + "\n").encode("utf-8"))
            stdout.flush()


# ---------------------------------------------------------------- self-test (offline)
def self_test():
    import subprocess
    checks = []

    def ok(label):
        checks.append(label)
        print("self-test OK  " + label)

    secret = "00" * 32
    # 1. HMAC vectors (same canonical strings as the app)
    sig = hmac_hex(secret, cmd_canonical(1, "abc", 1700000000, "silent_on"))
    assert hmac.compare_digest(sig, hmac_hex(secret, "1:abc:1700000000:silent_on"))
    assert not hmac.compare_digest(sig, hmac_hex(secret, "1:abc:1700000000:silent_off"))
    adv = hmac_hex(secret, cmd_canonical(1, "abc", 1700000000, "advice", "cGF5bG9hZA=="))
    assert hmac.compare_digest(adv, hmac_hex(secret, "1:abc:1700000000:advice:cGF5bG9hZA=="))
    st = "ringer=silent, dnd=off, overlay=on"
    a = hmac_hex(secret, ack_canonical(1, "abc", 1700000001, True, st, ""))
    assert hmac.compare_digest(a, hmac_hex(secret, "1:abc:1700000001:true:" + st + ":"))
    wh = webhook_signature(secret, 1700000000, '{"v":1,"ts":1700000000}')
    assert wh.startswith("t=1700000000,v1=") and len(wh) == len("t=1700000000,v1=") + 64
    ok("HMAC-SHA256 command / advice / ACK / webhook signature vectors")

    # 2. AES-256-GCM round-trip, tamper and wrong-key rejection
    _need_crypto()
    msg = "Tap the green harvest icon at bottom-right! ✓"
    blob = encrypt_aes_gcm(secret, msg.encode("utf-8"))
    assert decrypt_aes_gcm(secret, blob).decode("utf-8") == msg
    bad = bytearray(blob)
    bad[-1] ^= 0xFF
    for label, key, data in (("tampered", secret, bytes(bad)), ("wrong key", "11" * 32, blob)):
        try:
            decrypt_aes_gcm(key, data)
            raise AssertionError(label + " ciphertext should fail")
        except ToolError:
            pass
    fake_jpeg = b"\xff\xd8\xff\xe0" + os.urandom(2048) + b"\xff\xd9"
    assert decrypt_aes_gcm(secret, encrypt_aes_gcm(secret, fake_jpeg)) == fake_jpeg
    ok("AES-256-GCM text + image round-trip, tamper and wrong-key rejection")

    # 3. Pairing parsing and non-leaking errors
    assert parse_pairing("dc1:dc-00:ff") == ("dc-00", "ff")
    for bad_pairing in ("", "nope", "dc1:only-topic", "dc2:a:b", "dc1::b", "dc1:a/b:c"):
        try:
            parse_pairing(bad_pairing)
            raise AssertionError("bad pairing accepted: " + bad_pairing)
        except ToolError as e:
            assert "dc1:only-topic" not in str(e)
    ok("pairing code parsing + clear errors for missing/malformed codes")

    # 4. Signed command construction
    i, raw = build_command(secret, "advice", "hello phone")
    body = json.loads(raw)
    assert body["cmd"] == "advice" and body["id"] == i
    assert hmac.compare_digest(body["sig"], hmac_hex(secret, cmd_canonical(1, i, body["ts"], "advice", body["payload"])))
    assert decrypt_aes_gcm(secret, base64.b64decode(body["payload"])).decode() == "hello phone"
    assert parse_state("ringer=silent, dnd=off overlay=on, snap=ready")["ringer"] == "silent"
    ok("signed command envelope builds and verifies")

    # 5. attachment_url allow-list
    t = "dc-abc123"
    assert check_attachment_url(f"https://ntfy.sh/{t}-screen/XyZ.jpg", t)
    for bad_url in ("http://ntfy.sh/dc-abc123-screen/x.jpg", "https://evil.example/dc-abc123-screen/x.jpg",
                    "https://ntfy.sh/dc-other-screen/x.jpg", "https://127.0.0.1/x", "file:///etc/passwd"):
        try:
            check_attachment_url(bad_url, t)
            raise AssertionError("bad url accepted: " + bad_url)
        except ToolError:
            pass
    ok("attachment_url restricted to this phone's ntfy.sh upload (no SSRF)")

    # 6. JSON-RPC over stdio in a subprocess, with a dummy pairing (no network calls are made)
    env = dict(os.environ)
    env["DEVICE_CONTROL_PAIRING"] = "dc1:dc-selftest:" + secret
    out_jpg = os.path.join(tempfile.gettempdir(), "device-control-selftest.jpg")
    q_enc = base64.b64encode(encrypt_aes_gcm(secret, b"What is on my screen?")).decode()
    img_enc = base64.b64encode(encrypt_aes_gcm(secret, fake_jpeg)).decode()
    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "self-test", "version": "0"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "device_fetch_screen", "arguments": {"img_enc": img_enc, "q_enc": q_enc, "output_path": out_jpg}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "device_fetch_screen", "arguments": {"attachment_url": "https://example.com/x.jpg"}}},
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "device_silent_mode", "arguments": {}}},
        {"jsonrpc": "2.0", "id": 7, "method": "no/such"},
        {"jsonrpc": "2.0", "id": 8, "method": "tools/call", "params": {"name": "no_such_tool", "arguments": {}}},
    ]
    inp = "\n".join(json.dumps(r) for r in reqs) + "\nnot json\n"
    p = subprocess.run([sys.executable, os.path.abspath(__file__)], input=inp.encode(), capture_output=True, env=env, timeout=60)
    assert p.returncode == 0, p.stderr.decode(errors="replace")
    resp = {r.get("id"): r for r in (json.loads(l) for l in p.stdout.decode().splitlines() if l.strip())}
    assert resp[1]["result"]["serverInfo"]["name"] == SERVER_NAME
    assert resp[1]["result"]["protocolVersion"] == "2025-06-18"
    assert resp[2]["result"] == {}
    names = [t["name"] for t in resp[3]["result"]["tools"]]
    assert names == ["device_status", "device_silent_mode", "device_send_reply", "device_fetch_screen",
                     "device_geofence_list", "device_geofence_set", "device_geofence_delete",
                     "device_geofence_toggle", "device_macro_list", "device_macro_run",
                     "device_macro_delete", "device_watcher_toggle",
                     "device_clipboard_set", "device_trigger_list", "device_trigger_toggle", "device_trigger_delete"], names
    r4 = resp[4]["result"]
    assert not r4["isError"], r4
    info = json.loads(r4["content"][0]["text"])
    assert info["question"] == "What is on my screen?" and info["saved_path"] == out_jpg
    with open(out_jpg, "rb") as f:
        assert f.read() == fake_jpeg
    assert (os.stat(out_jpg).st_mode & 0o077) == 0
    assert r4["content"][1]["type"] == "image" and r4["content"][1]["mimeType"] == "image/jpeg"
    os.remove(out_jpg)
    assert resp[5]["result"]["isError"] and "ntfy.sh" in resp[5]["result"]["content"][0]["text"]
    assert resp[6]["result"]["isError"] and "enabled" in resp[6]["result"]["content"][0]["text"]
    assert resp[7]["error"]["code"] == -32601 and resp[8]["error"]["code"] == -32602
    assert any(r.get("error", {}).get("code") == -32700 for r in resp.values())
    assert secret not in p.stdout.decode()
    ok("JSON-RPC initialize / initialized / ping / tools/list / tools/call (device_fetch_screen decrypt + question, validation errors)")

    # 6b. Geofence tools (v1.1.0): listed, argument validation offline, encrypted reply data round-trip
    for bad_args, tool in (({}, "device_geofence_set"), ({"name": "Home", "enter_action": "dnd_on"}, "device_geofence_set"),
                           ({"name": "Home", "lat": 95, "lon": 1}, "device_geofence_set"),
                           ({"name": "Home", "lat": 54.7}, "device_geofence_set"), ({}, "device_geofence_delete")):
        try:
            HANDLERS[tool](bad_args)
            raise AssertionError("bad geofence args accepted: %r" % (bad_args,))
        except ToolError:
            pass
    assert _geo_action({"enter_action": "Silent On"}, "enter_action") == "silent_on"
    assert _geo_action({"enter_action": "Send to Grok"}, "enter_action") == "grok"
    geo_json = json.dumps({"geofences": [{"name": "Home", "radiusMeters": 150}], "locationPermissionOk": True})
    geo_data = base64.b64encode(encrypt_aes_gcm(secret, geo_json.encode())).decode()
    geo_canon = ack_canonical(1, "g1", 1700000002, True, st, "") + ":" + geo_data
    assert hmac_hex(secret, geo_canon) != hmac_hex(secret, ack_canonical(1, "g1", 1700000002, True, st, ""))
    assert json.loads(decrypt_aes_gcm(secret, base64.b64decode(geo_data)).decode())["geofences"][0]["name"] == "Home"
    i2, raw2 = build_command(secret, "geofence_upsert", json.dumps({"name": "Home", "lat": 54.7, "lon": -6.2}))
    assert json.loads(decrypt_aes_gcm(secret, base64.b64decode(json.loads(raw2)["payload"])).decode())["name"] == "Home"
    ok("geofence tools listed, argument validation, encrypted + signed geofence payload/reply data")

    # 6c. UI macro / watcher tools (v1.2.2): argument handling offline, encrypted payload round-trip
    assert _macro_target({"name_or_id": "Morning routine"}, "macro") == {"name": "Morning routine"}
    assert _macro_target({"name_or_id": "m_1234"}, "macro") == {"id": "m_1234"}
    assert _macro_target({"name": "Shop", "id": "w_9"}, "watcher") == {"id": "w_9", "name": "Shop"}
    for bad_args, tool in (({}, "device_macro_run"), ({"name_or_id": "  "}, "device_macro_delete"),
                           ({}, "device_watcher_toggle")):
        try:
            HANDLERS[tool](bad_args)
            raise AssertionError("bad macro args accepted: %r" % (bad_args,))
        except ToolError:
            pass
    assert _geo_action({"enter_action": "Run Macro"}, "enter_action") == "macro"
    i3, raw3 = build_command(secret, "watcher_toggle", json.dumps({"name": "W", "enabled": False}))
    assert json.loads(decrypt_aes_gcm(secret, base64.b64decode(json.loads(raw3)["payload"])).decode())["enabled"] is False
    ok("UI macro / watcher tools listed, name_or_id handling, argument validation, encrypted macro payload")

    # 6d. Clipboard / device trigger tools (v1.3.0): listed, argument validation offline, encrypted payload round-trip
    assert SERVER_VERSION == "1.5.1"
    for t in ("device_clipboard_set", "device_trigger_list", "device_trigger_toggle", "device_trigger_delete"):
        assert t in HANDLERS and any(x["name"] == t for x in TOOLS), t
    assert _trigger_target({"name_or_id": "Bedtime silent"}) == {"name": "Bedtime silent"}
    assert _trigger_target({"name_or_id": "dt_12ab"}) == {"id": "dt_12ab"}
    for bad_args, tool in (({}, "device_clipboard_set"), ({"text": ""}, "device_clipboard_set"),
                           ({"text": 5}, "device_clipboard_set"), ({"text": "x" * (MAX_CLIPBOARD_CHARS + 1)}, "device_clipboard_set"),
                           ({}, "device_trigger_toggle"), ({"name_or_id": " "}, "device_trigger_delete")):
        try:
            HANDLERS[tool](bad_args)
            raise AssertionError("bad v1.3.0 args accepted: %r" % (bad_args,))
        except ToolError:
            pass
    i4, raw4 = build_command(secret, "clipboard_set", json.dumps({"text": "Draft reply", "label": "Grok"}))
    dec4 = json.loads(decrypt_aes_gcm(secret, base64.b64decode(json.loads(raw4)["payload"])).decode())
    assert dec4["text"] == "Draft reply" and dec4["label"] == "Grok"
    ok("clipboard + device trigger tools listed, argument validation, encrypted clipboard payload")

    # 7. Missing pairing gives a helpful error without leaking anything
    env2 = dict(os.environ)
    env2.pop("DEVICE_CONTROL_PAIRING", None)
    inp2 = json.dumps({"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {"name": "device_status", "arguments": {}}}) + "\n"
    p2 = subprocess.run([sys.executable, os.path.abspath(__file__)], input=inp2.encode(), capture_output=True, env=env2, timeout=60)
    r9 = json.loads(p2.stdout.decode().splitlines()[0])
    assert r9["result"]["isError"] and "DEVICE_CONTROL_PAIRING is not set" in r9["result"]["content"][0]["text"]
    ok("missing DEVICE_CONTROL_PAIRING -> helpful setup error (no network)")

    print(f"self-test PASSED  {len(checks)} checks, no live MQTT or network traffic sent")
    return 0


def main() -> None:
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(self_test())
    if sys.argv[1:] in (["-h"], ["--help"]):
        print(__doc__)
        sys.exit(0)
    if sys.argv[1:] == ["--version"]:
        print(SERVER_VERSION)
        sys.exit(0)
    serve()


if __name__ == "__main__":
    main()
