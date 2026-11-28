<div align="center">

<img src="app/res/icon.png" alt="SubTizen" width="128" height="128">

# SubTizen

**A Subsonic-compatible music client for Tizen 2.4 smart TVs** — 2016 Samsung models.

[![Tizen](https://img.shields.io/badge/Tizen-2.4-2596be?style=flat-square)](https://www.tizen.org/)
[![Platform](https://img.shields.io/badge/platform-Samsung%20TV-1428a0?style=flat-square)](https://developer.samsung.com/tv)
[![Status](https://img.shields.io/badge/status-working-brightgreen?style=flat-square)](#build)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)

</div>

---

A 10-foot music client driven entirely by the remote. Talks to Navidrome, Airsonic, Gonic or
Subsonic, and renders an Apple Music–style UI with synced lyrics.

**Fork of [therosaer/SubTizen](https://github.com/therosaer/SubTizen).** The app, its Tizen limits
and the AirPlay bridge are upstream's.

## Fork changes

- **Home and Albums are separate tabs.** Home = the card rows; Albums = the library, like Artists.
- **Albums has sort and view.** A-Z, Artist, Recently added, Most played — sorted by the server, so
  paging stays exact — as a list or a grid.
- **Per-library switches** in settings. With a subset on, the app queries each library and merges.
- **Settings behind the gear**: theme, AirPlay tab on/off, libraries, Channel button mapping.
- **Mappable Channel Up/Down**, if your TV hands the keys to apps.
- **Nav rework**: search magnifier first, Home default, Now Playing by the gear as a play icon.
- **No credential flash**: a skeleton shows while a saved connection loads.
- **`./tools/deploy.sh`**: build, sign and install on the TV in one command.
- Fixes: Favorites row activates, tab label readable in dark mode, scrolling up restores the title.

`CHANGELOG.md` has the detail.

## Screenshots

| Home (dark) | Home (light) |
|---|---|
| ![Home screen in dark mode](docs/screenshots/home-dark.png) | ![Home screen in light mode](docs/screenshots/home-light.png) |

| Artists | Search |
|---|---|
| ![Artists screen with A–Z letter strip](docs/screenshots/artists.png) | ![Search screen with on-screen keyboard](docs/screenshots/search.png) |

## Screens

| Screen | What it does |
|---|---|
| **Home** | Recently Played, Favorites, Recently Added, Top Picks as card rows |
| **Albums** | The library, with **Sort** and **View** (list / grid) above it |
| **Artists** | Every artist A–Z, with a letter strip |
| **Playlists** | Playlists from the server; Enter opens the track list |
| **Search** | On-screen keyboard, debounced |
| **Now Playing** | Art, lyrics, seeker, transport, shuffle/repeat, Favorite, Up Next |
| **AirPlay** | What is being cast, with artwork and progress |
| **Player bar** | Slim bar on every screen but Now Playing |

## Features

- Streams from any Subsonic server, transcoding FLAC/Ogg to MP3
- Full remote support: D-pad, media keys, number-pad track jumps
- Synced lyrics from LRCLIB, backdrop tinted from the album art
- Dark mode, remembered
- Motion that switches itself off on slow hardware ("lite mode")
- Shuffle, repeat, Favorites, Up Next, scrobbling
- Server playlists; search by on-screen keyboard
- AirPlay receiver through a small bridge on another machine (~3–4 s delay)

## Project layout

```
app/                 the widget (this is what gets packaged)
  config.xml         Tizen manifest, required_version="2.4"
  index.html         nav bar + all screens + transport bar
  css/style.css      the 10-foot UI
  js/subsonic.js     Subsonic REST client (XHR)
  js/lyrics.js       LRCLIB client (XHR)
  js/keys.js         remote key registration + codes
  js/airplay.js      AirPlay bridge client
  js/app.js          UI, playback, remote handling
  lib/md5.js         pure-JS MD5 (token auth)
bridge/              AirPlay bridge service (runs off the TV)
tools/package.sh     builds dist/SubTizen.wgt
tools/deploy.sh      builds, signs and installs on the TV
```

## Build

```bash
./tools/package.sh          # -> dist/SubTizen.wgt
```

Uses Tizen Studio if `~/tizen-studio` exists (set `TIZEN_PROFILE` to sign), else `zip`, else
Python's `zipfile`. An **unsigned** package may be refused (`install failed[118]`): sign it with a
certificate that includes the TV's DUID.

Package id must be exactly 10 alphanumerics: `SubTizen01`, app id `SubTizen01.SubTizen`.

## Install

Manual: TV → **Apps → Settings → Developer mode**, set the host PC's IP, reboot, then

```bash
sdb connect <TV_IP>:26101
sdb install dist/SubTizen.wgt
```

Or use [Apps2Samsung](https://github.com/Apps2Samsung/Apps2Samsung).

One command from a checkout:

```bash
./tools/deploy.sh --launch
```

Needs Developer Mode with this machine as the Host PC IP. The address comes from
`tools/tv.local` (gitignored) or `$SUBTIZEN_TV`; `--scan` finds it. Retries the SDB connection a TV
tends to drop.

## AirPlay (optional)

A 2016 TV can't advertise Bonjour or decode AirPlay, so [`bridge/`](bridge/README.md) does it on
another machine (shairport-sync + ffmpeg, Node 16+, no npm packages).

1. `node bridge/subtizen-bridge.js --name SubTizen` on that machine.
2. Set the **AirPlay bridge** address on the connect screen (default: server host, port 5100).
3. Pick **SubTizen** on your iPhone or Mac. The app switches to the AirPlay tab.

Audio runs ~3–4 s behind the phone (the TV player's own buffering). Transport is the phone's; the
remote's play/pause only mutes the stream. Firewall notes in the [bridge README](bridge/README.md#firewall).

## Remote control

| Key | Action |
|---|---|
| Up / Down / Left / Right | Move focus |
| Enter | Activate |
| Back / Return | Back one screen |
| MediaPlay / MediaPause / MediaPlayPause | Playback control |
| MediaStop | Stop, rewind to 0 |
| MediaRewind / MediaFastForward | Seek ∓10 s |
| MediaTrackNext / MediaTrackPrevious | Next / previous track |
| Number pad | Track N in the open album |
| Channel Up / Down | Whatever settings maps them to |

Media and number keys only arrive if the app registers them, which needs the
`tv.inputdevice` privilege in `config.xml`. Codes differ per model, so dispatch is on the key
*name*. A button doing nothing? Press `0` three times for the on-screen code overlay.

## Tizen 2.4 constraints

| Constraint | Consequence |
|---|---|
| No `fetch` | All API calls use `XMLHttpRequest` |
| No `crypto.subtle` | `lib/md5.js` for token auth |
| No FLAC / Ogg decoding | Streams request `format=mp3` |
| `maxBitRate` alone gives Ogg | Always send `format=mp3` |
| No modules, no build step | Plain ES5 scripts, IIFEs |
| Arrows don't move focus | D-pad navigation in JS |
| Keys aren't delivered unless registered | `keys.js` registers at startup |
| `<audio>` buffers ~20 s of a live stream | AirPlay plays through AVPlay |

## Security

- Token auth (`t=md5(password+salt)`) by default, with a one-time fallback to plaintext `p=` for old
  servers. The password still sits in `localStorage`, and stream/cover URLs carry a reusable token:
  a trusted home LAN, **not** the internet.
- **Lyrics leave the LAN.** Title, artist and album go to LRCLIB. Point `BASE` in
  `app/js/lyrics.js` at a self-hosted instance to avoid it.

## Known gaps

- The queue is the open album, playlist or search result (no add or reorder)
- No volume control
- AirPlay is ~3–4 s behind the phone and can't be controlled from the TV
- Servers that don't send `Access-Control-Allow-Origin` fail with `Network unreachable`

---

Engineering notes: [HANDOVER.md](HANDOVER.md).

## License

[MIT](LICENSE) © 2026 therosaer.
