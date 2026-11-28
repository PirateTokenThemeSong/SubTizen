# Remote control

| Key | Action |
|---|---|
| Up / Down / Left / Right | Move focus |
| Enter | Activate the focused card, track or button |
| Back / Return | Back one screen |
| MediaPlay / MediaPause / MediaPlayPause | Playback control |
| MediaStop | Stop and rewind to 0 |
| MediaRewind / MediaFastForward | Seek back / forward 10 s |
| MediaTrackNext / MediaTrackPrevious | Next / previous track |
| Number pad | Jump to track N in the open album (digits buffer for 900 ms) |
| Channel Up / Down | Whatever the settings screen maps them to |

## Keys that do nothing

Media and number keys are not delivered to a web app unless it registers them, which also needs
the `tv.inputdevice` privilege in `config.xml`. Registration is attempted at startup and again
whenever the app comes back to the front.

Keycodes differ between models, so the app asks the TV what it supports and dispatches on the key
*name*, with hardcoded codes only as a fallback.

Still nothing? **Press `0` three times** for an overlay with the last twelve keycodes and the list
of keys the TV reports. A code that shows up there can be added to `app/js/keys.js`.

## Channel buttons

Channel Up/Down are asked for by name, so they stop changing channel inside the app. Some sets
keep them anyway and show their own popup; the overlay above says whether yours hands them over
(`ChannelUp(427)` or `ChannelUp:no`).

What they do is set in the settings screen (gear → *Channel up* / *Channel down*): Now Playing,
Home or Albums tab, next/previous track, play/pause, next album sort, or nothing.
