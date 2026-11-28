# Build and release

Everything runs from the repo root, in Git Bash or any POSIX shell.

## Build the widget

```bash
./tools/package.sh          # -> dist/SubTizen.wgt  (gitignored)
```

It uses Tizen Studio when `~/tizen-studio/tools/ide/bin/tizen` exists (set `TIZEN_PROFILE` to a
signing profile), else `zip`, else Python's `zipfile`. A `.wgt` is a zip with `config.xml` at the
root, so the last two produce an **unsigned** package — fine for a TV in developer mode that
accepts it, `install failed[118]` otherwise.

## Put it on the TV

```bash
./tools/deploy.sh            # build + sign + install
./tools/deploy.sh --launch   # ...and open it
./tools/deploy.sh --scan     # find the TV, then write tools/tv.local
```

The TV address is `$SUBTIZEN_TV` or the gitignored `tools/tv.local`; the CLI is `$APPS2SAMSUNG_CLI`
or `~/Desktop/apps2samsung-cli.exe`. The script retries three times, because a TV usually drops the
first SDB connection of a session.

## Checks

There is no test suite, linter or CI for the app. What exists:

```bash
node --check app/js/*.js     # parse/ES5 check on every file
node bridge/test.js          # the bridge's parser and state machine (plain assert)
./tools/package.sh           # a build that does not produce a .wgt is a broken commit
```

Anything in `app/` is verified in a desktop browser: serve `app/` over HTTP, point it at a server,
and drive it from the console through the `window.SubTizen` test hooks at the end of `app.js`.
`docs/fixture-server.py` is a stand-in Subsonic server with a curated library and generated cover
art — it is what the README screenshots were shot against:

```bash
python docs/fixture-server.py       # port 4594
python -m http.server 8765 -d app   # then open http://localhost:8765/
```

Tizen's own quirks are not observable there: the desktop engine accepts `let`, `fetch` and CSS
custom properties, a 2016 TV does not. `docs/internal/architecture.md` has the list.

## Release

1. Bump `version` in `app/config.xml` (and `package.json` in `bridge/`).
2. Move `## Unreleased` in `CHANGELOG.md` to the new version and date it.
3. `./tools/package.sh` and check the `.wgt`.
4. Commit and push.
5. Tag it (`v1.2`, `v1.3`, …) and publish a GitHub release named `SubTizen vX.Y` with that
   `CHANGELOG.md` section as the body and `dist/SubTizen.wgt` attached — that is what upstream's
   releases look like, and it is what `apps2samsung-cli catalog` and the install
   instructions point at.
