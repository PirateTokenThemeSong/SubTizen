# AirPlay

A 2016 TV cannot advertise Bonjour, accept connections or decode AirPlay audio. So a small Node
service in [`bridge/`](../bridge/README.md) does that on another always-on machine on the same
network, and hands the result to the app over HTTP.

```
iPhone / Mac --AirPlay--> shairport-sync --PCM--> ffmpeg --MP3--> GET /stream.mp3
                                `--metadata--> GET /status, GET /cover
```

The bridge has nothing to do with your Subsonic server.

## Set it up

On the machine that will stay on (a Pi, a NAS, the Navidrome host):

```bash
# shairport-sync (stdout backend + metadata), ffmpeg with libmp3lame, Node.js 16+
node bridge/subtizen-bridge.js --name SubTizen
```

Then, in SubTizen:

1. Connect screen → **AirPlay bridge**: `http://192.168.0.10:5100` (the bridge's `--port`, not
   the AirPlay port). Left blank it assumes the Subsonic host, port 5100.
   Later: the username icon in the nav bar reopens these settings.
2. Open the **AirPlay** tab.
3. Choose **SubTizen** on the phone and play something. The app switches to the AirPlay tab, pauses
   the Subsonic queue and shows artwork, title and progress.

## What to expect

- Audio runs about **3–4 s behind** the phone. That is the TV player's own buffering.
- Play, pause, skip and volume belong to the phone. The TV remote's play/pause only mutes the
  stream, because an AirPlay 2 receiver gets no way to send commands back.
- Starting a Subsonic track takes playback back.
- The bridge has no authentication: keep it on your LAN.
- If the bridge machine has a firewall, allow the local network — AirPlay 2 uses random high ports
  and UDP 319/320, so opening single ports is not enough. See the
  [bridge README](../bridge/README.md#firewall).

Two AirPlay receivers on one machine need different device ids: `--device-id-offset` (default 7).
Without that a phone connects, shows metadata and delivers no audio.
