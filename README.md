<p align="center">
  <img src="app/res/icon.png" width="104" alt="SubTizen">
</p>

<h1 align="center">SubTizen</h1>

<p align="center">Your music library, on the TV you already have.</p>

A Subsonic client for old Samsung Tizen TVs (2.4, 2016 models). Navidrome, Airsonic, Gonic or
Subsonic on your LAN, an Apple Music–style 10-foot UI, driven entirely by the remote.

Fork of [therosaer/SubTizen](https://github.com/therosaer/SubTizen). The app, its Tizen limits and
the AirPlay bridge are upstream's work.

## What it does

- **Home** — Recently Played, Favorites, Recently Added and Top Picks as card rows.
- **Albums** — the whole library, sorted A-Z / Artist / Recently added / Most played, as a list
  or a grid of covers.
- **Artists, Playlists** — as lists, with an A–Z strip on Artists.
- **Search** — on-screen keyboard, because a remote has no text input.
- **Now Playing** — synced lyrics, seeker, shuffle/repeat, Favorites, Up Next.
- **Libraries** — switch whole music folders on or off.
- **AirPlay** — cast from an iPhone or Mac through a small bridge on another machine.
- **No credential flash** — a skeleton while a saved connection loads.

## Fork changes

Sort and grid on Albums, the Home/Albums split, per-library switches, a settings screen, mappable
Channel buttons, the nav rework, `tools/deploy.sh`, and the fixes upstream 1.2 did not have.
`CHANGELOG.md` has the list.

## Get started

Download the latest [release](../../releases), install the `.wgt`, point it at your server.

→ [Getting started](docs/getting-started.md)

## Documentation

- [Getting started](docs/getting-started.md) — install, developer mode, first connection
- [Remote control](docs/remote.md) — every key, the keycode overlay, Channel buttons
- [AirPlay](docs/airplay.md) — the bridge, the delay, the firewall
- [Troubleshooting](docs/troubleshooting.md) — empty lists, silent keys, `install failed[118]`
- [Internal docs](docs/internal/architecture.md) — architecture, Tizen quirks, D-pad and scroll
  invariants, build and release ([build.md](docs/internal/build.md))

## Status

`v1.3`, Tizen 2.4 first. Tested on a 2022 Samsung monitor (Tizen 6) and on a 2016 TV. Releases
ship an unsigned `.wgt`; a TV that refuses it needs a signed package — see
[Getting started](docs/getting-started.md).

## Screenshots

| Home (dark) | Home (light) |
|---|---|
| ![Home screen in dark mode](docs/screenshots/home-dark.png) | ![Home screen in light mode](docs/screenshots/home-light.png) |

| Artists | Search |
|---|---|
| ![Artists screen with A–Z letter strip](docs/screenshots/artists.png) | ![Search screen with on-screen keyboard](docs/screenshots/search.png) |

## License

[MIT](LICENSE) © 2026 therosaer.
