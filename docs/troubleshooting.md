# Troubleshooting

## The TV refuses to install

`install failed[118]` means an **unsigned** package (or one signed for a different TV). Sign it
with a certificate that includes the TV's DUID — Tizen Studio's Certificate Manager, or let the
Apps2Samsung CLI do it: `./tools/deploy.sh` signs and installs in one step.

## `does not answer over SDB`

The TV accepts the debug port but closes the session. Check Developer Mode is on with *this*
machine as the Host PC IP, then power the TV off at the wall for 30 s. The monitor also changes IP
on DHCP sometimes: `./tools/deploy.sh --scan` finds it again.

## A remote button does nothing

Media and number keys must be registered, and keycodes differ per model. Press `0` three times for
the keycode overlay, then read [Remote control](remote.md).

## `Network unreachable`

The server is not sending `Access-Control-Allow-Origin`, so the app's XHR is blocked. Navidrome
sends permissive headers. Otherwise put a reverse proxy in front that adds the header.

## Playlists or albums are empty

Some servers answer `getPlaylists` with `{}` instead of an empty list (handled), and a library
turned off in the settings screen filters everything that lists music. Check the **Libraries** rows
under the gear.

## No lyrics

Lyrics come from LRCLIB, by title/artist/album. Instrumentals and obscure releases are missing, and
so is anything with a very different `duration` — the exact-match endpoint insists on close
agreement, then a search is tried. If a track has no lyrics, the Now Playing panel just shows the
art.

## The backdrop has no colour

The tint is sampled from the cover. Servers that refuse both the canvas read and the blob fetch
leave the default gradient — the app still works, the purple is just not from the album.

## The app feels slow

Motion switches itself off after it notices slow renders ("lite mode", `subtizen.lite` in
`localStorage`). To bring it back, remove that key and reload.

## AirPlay says "Bridge not reachable"

The bridge machine is off, the address/port is wrong, or a firewall is dropping the TV. See
[AirPlay](airplay.md) and the [bridge README](../bridge/README.md#firewall).
