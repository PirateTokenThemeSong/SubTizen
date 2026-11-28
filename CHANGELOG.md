# Changelog

## Unreleased

### Added
- **Albums tab.** The whole library in its own tab, 100 rows a page; Enter opens the album and
  Back returns to the row you left.
- **Sort and view** on the Albums tab: A-Z, Artist, Recently added or Most played (the server does
  the sorting, so paging stays exact), in a list or a grid of covers. Both are remembered.
- **Libraries.** The settings screen lists every music folder the server exposes, each with an
  on/off switch, and everything that lists music obeys it: with a subset on, the app asks each
  library and merges (the album list keeps the sort order across them). The last one cannot be
  switched off.
- A settings screen behind the gear in the nav bar: **Theme** (Dark / Light) and **Show AirPlay
  tab**, for a TV that never casts.
- A home-shaped skeleton screen while a saved connection loads its library, so the connect form
  no longer flashes past with the stored server and credentials filled in.
- `tools/deploy.sh`: builds, signs and installs on the TV in one command through the
  Apps2Samsung CLI, retrying the SDB connection the TV tends to drop on first contact.

### Changed
- The nav bar is reordered: **Search** leads as a magnifier icon, **Home** is the default tab, and
  **Now Playing** moved out of the pill to sit next to the gear as a play triangle.
- The Channel Up/Down buttons can now be mapped, in the settings screen: Now Playing, Home or
  Albums tab, next/previous track, play/pause, next album sort, or nothing. Defaults: up opens
  Now Playing, down plays the next track. The app asks the TV for the keys (so they stop changing
  channel) and the key overlay (0×3) prints whether this TV exposes them at all — a set that keeps
  them for itself still shows its own pop-up, and nothing can be done about that from an app.
- The home rows are their own **Home** tab, and **Albums** is now the A–Z library instead of the
  home screen, so each tab holds what its name says. The highlighted tab now follows the screen.
- The Dark / Light button at the right of the nav bar is now a gear that opens the settings
  screen.
- `tools/package.sh` builds the `.wgt` with Python's `zipfile` when `zip` is not installed
  (a stock Windows Git Bash has none), instead of failing.

### Fixed
- Synced from upstream 1.2: the status bar is written with `textContent`, so a server-supplied title
  can no longer inject markup into the page; the track number in an album listing is escaped; the
  Now Playing backdrop tint now also works when the browser refuses to read a cross-origin cover (it
  is fetched again as a blob and sampled from there); and the right-hand column of the album, artist
  and playlist lists sits flush with the row edge instead of floating mid-row.
- Clicking (or pressing Enter on) a song in the **Favorites** row did nothing at all: the row was
  added without its click/Enter binding. Every home row is now bound from the DOM, so a new row
  cannot be forgotten the same way.
- Walking back up the home screen stopped with the first row's artwork at the top edge, so the
  "Recently Played" title above it could never be seen again. A reveal now brings the focused
  row's title back, and an album's, playlist's or artist's header when its first track or its
  Back button is focused, ending exactly where a fresh open starts instead of a few pixels short.
- The home screen is shown with whatever did load when one of its sections fails, instead of
  staying on the loading screen.
- The tab name under the focus ring vanished in dark mode (white text on the white focused
  pill), and on the Now Playing and AirPlay screens as well.

## 1.1

### Added
- **AirPlay receiver.** Cast from an iPhone, iPad or Mac to the TV. A small Node service in [`bridge/`](bridge/README.md) (shairport-sync
  + ffmpeg) runs on another machine on the network and the app plays its stream through Samsung's AVPlay player, with artwork, title,
  artist and progress. A new **AirPlay** tab, a bridge address field (editable later from the username icon), and a mini-player that
  also shows a cast. Pause, resume and disconnect are handled; the delay is about 3-4 seconds.
- **Favorites.** A heart on Now Playing stars the track on your server; a Favorites row on Home lists them.
- **Up Next.** See what plays next (in shuffled order too) and jump to any track.
- **Shuffle and repeat** (off / all / one) on Now Playing, remembered across launches.
- **Scrobbling.** Plays from the TV count on your server (Top Picks, play counts); a track that fails to play is skipped.
- **Token authentication.** The password no longer travels in URLs (older servers fall back to the plain login automatically).
- **Connection settings.** The username icon reopens the connect form to change the server or the AirPlay bridge.
- **Motion.** Covers fade in, rows rise in, the focused card grows, a card's art flies into the album page and back, and the
  Now Playing lyrics glide while the cover shrinks on pause. On a slow TV these switch themselves off ("lite mode").
- **Player bar.** Slimmer, hidden until something plays or is cast, with messages as a short-lived toast instead of permanent text.

### Fixed
- The tab bar could not be walked from Search, Artists and some other screens; Artists had no way to reach it at all.
- Accented artist names (Á, Ñ, É, Ø ...) sorted under "#" instead of their letter.
- Home rows: Down from the tab bar did nothing when Recently Played was empty; empty rows are now hidden.
- Moving between Home rows put focus on the same column instead of where you were in that row.
- The Now Playing screen's Back key skipped the tab bar.
- Walking down long track or artist lists, or along a row, could scroll forward, snap back and forward again.
- A dozen smaller things (lyrics client identity, a dead duplicate comparator, misleading "stalled" message, ...).

### Changed
- Cover art is requested at 300 px and rows load 12 items at a time, starting a few cards before the end of a row.
- The README, `HANDOVER.md` and `bridge/README.md` describe all of the above.

### Notes
- The widget now needs the `http://developer.samsung.com/privilege/avplay` privilege (for the AirPlay player).
- A TV rejects an unsigned package (`install failed[118]`); sign it with a certificate that includes the TV's DUID.
- Tested on a 2016 Samsung TV (UE32K5502, Tizen 2.4) with an iPhone and Navidrome.

## 1.0.1
Initial public release: Subsonic client with Home, Artists, Playlists, Search and Now Playing, synced lyrics, dark mode.
