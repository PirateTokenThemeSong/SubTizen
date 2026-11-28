# Getting started

SubTizen is a web app for Samsung Tizen TVs, packaged as a `.wgt`. It needs a
Subsonic-compatible server (Navidrome, Airsonic, Gonic, Subsonic) on the same network.

## Install on the TV

**Apps2Samsung** — install [Apps2Samsung](https://github.com/Apps2Samsung/Apps2Samsung) on
your phone or PC and search for *SubTizen*.

**One command from a checkout** — builds, signs and installs with the Apps2Samsung CLI:

```bash
./tools/deploy.sh --launch
```

The TV needs Developer Mode on, with the machine running the script as the *Host PC IP*. The
address comes from `tools/tv.local` (gitignored) or `$SUBTIZEN_TV`; `./tools/deploy.sh --scan`
finds the TV.

**Developer mode + sdb** — TV → *Apps → Settings → Developer mode*, set the host PC's IP,
reboot, then:

```bash
sdb connect <TV_IP>:26101
sdb install dist/SubTizen.wgt
```

A TV can refuse an unsigned package (`install failed[118]`). Sign it with a certificate that
includes the TV's DUID — Tizen Studio's Certificate Manager, or the Apps2Samsung CLI does it for
you.

## Connect

On first launch: server URL (`http://192.168.1.10:4533`), username, password. The AirPlay bridge
address is optional (see [AirPlay](airplay.md)).

Everything is saved. Next launch goes straight to Home with a loading skeleton.

## Around the app

- [Remote control](remote.md) — every key, and what to do when one does nothing.
- [AirPlay](airplay.md) — casting from an iPhone or Mac.
- [Troubleshooting](troubleshooting.md) — when something is empty, silent or refuses to install.
