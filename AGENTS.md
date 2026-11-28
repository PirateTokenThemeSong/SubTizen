# SubTizen — agent notes

Subsonic client for 2016 Samsung TVs (Tizen 2.4 WebKit); plus an optional off-TV Node
AirPlay bridge. Two independent halves, no shared build: `app/` is the packaged widget,
`bridge/` runs on another machine.

## Commands

- Build the widget: `./tools/package.sh` → `dist/SubTizen.wgt` (gitignored). It uses
  `~/tizen-studio/tools/ide/bin/tizen` + `$TIZEN_PROFILE` when present, else `zip`, else
  Python's `zipfile` (there is no `zip` in Git Bash on this checkout). The fallback is an
  **unsigned** zip, so a TV may reject it with `install failed[118]`.
- Bridge tests: `node bridge/test.js` (plain `assert`, no dependencies, Node 16+).
- Deploy to the TV: `./tools/deploy.sh [--launch]` — builds, signs and installs through the
  Apps2Samsung CLI (`$APPS2SAMSUNG_CLI`, else `~/Desktop/apps2samsung-cli.exe`). The address
  is `$SUBTIZEN_TV` or the gitignored `tools/tv.local` (`--scan` finds it). The TV usually
  drops the first SDB connection of a session; the script retries 3× before giving up.
- **No app test suite, linter, formatter, CI or root `package.json`.** Verification is
  `node --check app/js/*.js` (catches ES5 violations/parse errors) plus a manual run in a
  desktop browser: serve `app/` over HTTP, drive it from the console through
  `window.SubTizen` (test hooks exposed at the end of `app.js`).
- Bridge demo without an iPhone/TV: `node bridge/subtizen-bridge.js --demo` (test tone,
  fake metadata).

## Screenshots

`docs/screenshots/*.png` are captured at 1920x1080 from the app pointed at `docs/fixture-server.py`
(`python docs/fixture-server.py`, port 4594): a curated 24-album library whose cover art is generated
on the fly (diagonal gradient plus circles), so they can be re-shot without the real server. Seed
`subtizen.connection` with that URL plus a `subtizen.history` of six albums, serve `app/` over HTTP,
drive the UI, and screenshot; the four files are Home (light and dark), Artists and Search.

## Layout

- `app/js/*.js` are loaded in a fixed order by `app/index.html` (md5 → keys → subsonic →
  lyrics → airplay → app). No modules, no bundler: each file is an IIFE on `global`.
  A new file needs a `<script>` tag in the right slot, not an import.
- `app/js/app.js` is one ~4.7k-line IIFE holding all UI, playback and remote handling and
  sharing one `state` object. Change it in place; splitting it is a refactor, not a chore.
- `bridge/` is standalone (`metadata.js` = metadata-pipe parser + state machine,
  `subtizen-bridge.js` = HTTP/shairport/ffmpeg). Nothing couples it to `app/` at build time.
- Reference docs, in order of depth: `README.md` (users), `HANDOVER.md` (engineering
  reference — read the section for the area you touch **before** editing it).

## Style

- `app/`: **ES5 only** — `var`, `function`, no arrow/`let`/`const`/template literals, no
  `fetch`, no `crypto.subtle`. 4-space indent, single quotes, `'use strict'` in the IIFE.
- `bridge/`: modern JS is fine (classes, `const`), same 4-space/single-quote style.
- CSS: Tizen WebKit has no custom properties — dark mode is explicit `body.dark` override
  blocks; animations need both `-webkit-` and unprefixed declarations.

## Tizen 2.4 gotchas (each caused a real bug)

The test set is a 2022 Samsung monitor (newer Tizen), which accepts things a 2016 TV does
not. "It works on the monitor" proves nothing about `let`, `fetch`, CSS custom properties or
media keys — keep the ES5 and WebKit rules below regardless.

- Media/number keys are never delivered unless registered in `keys.js` **and**
  `http://tizen.org/privilege/tv.inputdevice` is in `app/config.xml`. Dispatch on the key
  *name* (`RemoteKeys.nameForCode`) — keycodes differ per TV model.
- `config.xml` package id must be exactly 10 alphanumerics (`SubTizen01`, app id
  `SubTizen01.SubTizen`). Changing it breaks store signing.
- WebKit doesn't move focus on arrows, so D-pad navigation is hand-rolled in `app.js`.
  Preserve the invariants in HANDOVER "Row-scoped horizontal scrolling" (scroll before
  focus, index-based row scroll, deferred `setTimeout(…, 0)` correction) and append rows
  with `insertAdjacentHTML` — `innerHTML +=` destroys the focused card.
- Stream URLs must pass `format=mp3` (no FLAC/Ogg decoding; `maxBitRate` alone yields Ogg).
- All API calls use `XMLHttpRequest`; only the AirPlay Web-Audio path feature-detects
  `fetch`.
- `body` carries independent state classes (`dark`, `now-active`, `connect-active`,
  `no-player`, `lite`). Edit them with `body.className = body.className.replace(…)`, never
  assign `body.className` wholesale.
- No console on the TV: triple-press `0` shows the keycode overlay; `SubTizen.lastKeys` in
  a browser console reports the same codes.
- `app/index.html` loads `$WEBAPIS/webapis/webapis.js`, which only resolves on a Samsung
  TV — the 404 in a desktop browser is expected.

## Persisted state

`localStorage` keys are prefixed `subtizen.`: `connection`, `theme`, `playmode`, `lite`,
`history`, `airplaytab`, `albumsort`, `albumview`, `libraries`, `channelkeys`. New settings follow that prefix; the bridge address lives in
`subtizen.connection.bridge`. The gear's settings screen
(`#screen-settings`, `app/js/app.js` "Settings screen") is where a new user-facing preference goes:
one row in `#settings-list`, a value span, a `togglePref()` case and a `renderPrefs()` line.

## Git workflow

**Commit and push at every change.** This is a standing instruction, not a per-task choice:
finish a change, commit it, push it, then report. Straight to `main` — no branches, no PRs.

- One commit per logical change. Subject in the style of the history: sentence case,
  imperative, no `feat:`/ticket prefixes; a short body when the *why* is not in the diff.
- Before committing: `node --check app/js/*.js`, plus `node bridge/test.js` if `bridge/`
  changed, plus `./tools/package.sh` if the widget is affected (a broken package is a
  broken commit).
- Never commit `dist/`, `tools/tv.local` (this machine's TV address) or media files;
  `.gitignore` covers them, so `git add -A` is safe.
- Push immediately after committing. If the push fails, say so plainly — do not leave
  commits sitting locally and do not rewrite pushed history.

## Reporting

Short answers. Bullets over paragraphs, no restating what the diff shows, no closing summary of
what was just said. The user reads two or three lines, not walls of text.

## Keeping docs honest

- Internal behaviour change → update `HANDOVER.md` (it records *why*, and regressions in
  it are what future sessions trust).
- User-visible change → `CHANGELOG.md`.
- Release → bump `version` in `app/config.xml` (and `bridge/package.json`, `1.1.0` style)
  and add a CHANGELOG section. Prose is hand-wrapped near 100 columns.
