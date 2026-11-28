# AGENTS.md

## What this is

`SubTizen` — Subsonic client for old Samsung Tizen TVs (2.4 WebKit, 2016 models). A packaged
widget in `app/` plus an optional off-TV Node AirPlay bridge in `bridge/`. Two independent
halves, no shared build.

Fork of `therosaer/SubTizen`; upstream keeps the original app and bridge, the fork keeps the
browsing, settings and deploy work.

## Layout

- `app/` — the widget, loaded in a fixed order by `app/index.html` (md5 → keys → subsonic →
  lyrics → airplay → app). No modules, no bundler: each file is an IIFE on `global`, so a new
  file needs a `<script>` tag in the right slot, not an import.
- `app/js/app.js` — one ~5k-line IIFE with all UI, playback and remote handling, sharing one
  `state` object. Change it in place; splitting it is a refactor, not a chore.
- `app/js/keys.js` — remote key registration and name dispatch. `app/config.xml` — manifest,
  privileges, widget version.
- `bridge/` — standalone (`metadata.js` = metadata-pipe parser + state machine,
  `subtizen-bridge.js` = HTTP/shairport/ffmpeg). Nothing couples it to `app/`.
- `docs/` — user manual; `docs/internal/` — architecture and build; `docs/fixture-server.py` —
  the stand-in server the README screenshots are shot against.

## Build & deploy

```bash
./tools/package.sh            # -> dist/SubTizen.wgt (gitignored)
./tools/deploy.sh --launch    # build + sign + install on the TV
node bridge/test.js           # the bridge's tests
node --check app/js/*.js      # parse/ES5 check
```

`package.sh` uses Tizen Studio when `~/tizen-studio` exists (set `TIZEN_PROFILE`), else `zip`,
else Python's `zipfile` — the last two are unsigned, so a TV may answer `install failed[118]`.
`deploy.sh` goes through the Apps2Samsung CLI (`$APPS2SAMSUNG_CLI`), reads the TV address from
`$SUBTIZEN_TV` or the gitignored `tools/tv.local`, and retries the SDB connection a TV tends to
drop. Details in `docs/internal/build.md`.

## Conventions

- `app/`: **ES5 only** — `var`, `function`, no arrow/`let`/`const`/template literals, no `fetch`,
  no `crypto.subtle`. 4-space indent, single quotes, `'use strict'` in the IIFE. `bridge/`:
  modern JS is fine, same style.
- CSS: Tizen WebKit has no custom properties — dark mode is explicit `body.dark` blocks;
  animations need both `-webkit-` and unprefixed declarations.
- Keys: register by name, dispatch on the name (`RemoteKeys.nameForCode`), never a hardcoded
  code alone.
- A new user-facing preference goes on the settings screen: one row in `#settings-list`, a value
  span, a `togglePref()` case, a `renderPrefs()` line, and a `subtizen.*` key.
- Never commit `dist/`, `tools/tv.local`, media files, or anything with a password in it.
  `.gitignore` covers the first three, so `git add -A` is safe.

## Tizen 2.4 gotchas (each caused a real bug)

The test set is a 2022 Samsung monitor, which accepts things a 2016 TV does not — "it works on
the monitor" proves nothing.

- Media/number/channel keys are never delivered unless registered in `keys.js` **and**
  `tv.inputdevice` is in `config.xml`.
- Package id must be exactly 10 alphanumerics (`SubTizen01` / `SubTizen01.SubTizen`).
- WebKit doesn't move focus on arrows, so D-pad navigation is hand-rolled. Preserve the
  invariants in `docs/internal/architecture.md` "Row-scoped horizontal scrolling" and "List
  scrolling" (scroll before focus, index-based row scroll, deferred `setTimeout(…, 0)`
  correction); append rows with `insertAdjacentHTML` — `innerHTML +=` destroys the focused card.
- Stream URLs must pass `format=mp3`.
- `body` carries independent state classes (`dark`, `now-active`, `connect-active`, `no-player`,
  `lite`); edit them with `body.className = body.className.replace(…)`, never wholesale.
- No console on the TV: press `0` three times for the keycode overlay.
- `$WEBAPIS/webapis/webapis.js` only resolves on a Samsung TV; the 404 in a browser is expected.

## Documentation (keep it split)

- `README.md` is a landing page: what it is, features, links. No instructions, no build steps.
- `docs/` is the user manual (`getting-started`, `remote`, `airplay`, `troubleshooting`).
- `docs/internal/` is for contributors: `architecture.md` records **why** and is what future
  sessions trust; `build.md` has the build, deploy and release steps.
- `CHANGELOG.md` is the release history, one section per version.
- Behaviour change → the matching doc, in the same commit. Do not grow the README.

## Workflow (required)

**Commit and push at every change.** Finish, commit, push, then report. Straight to `main`, no
branches.

- One commit per logical change; sentence-case imperative subject, no `feat:` prefixes; a short
  body when the *why* is not in the diff.
- Before committing: `node --check app/js/*.js`, `node bridge/test.js` if `bridge/` changed,
  `./tools/package.sh` if the widget is affected.
- If a push fails, say so plainly. Never rewrite pushed history.
- Report short: bullets, no restating the diff, no closing summary.
