# Changelog

Versions are `<Element Web version>-lattice.<n>`: the upstream release Lattice is based on,
followed by Lattice's revision. They read `-intercom.<n>` up to 1.12.36-intercom.20, and each
release since 1.12.36-lattice.21 also goes out under that label as a bridge for the installs
from before ([docs/UPDATES.md](docs/UPDATES.md#the-version-label)). The app was called InterCom
up to 1.12.35-intercom.14; the entries below say what the app was called when they were written.

## 1.12.36-lattice.26

### Highlights

- Improved · **A chat opens at its newest message.** Opening a chat takes you to the newest message, scrolled all the way down, also when you left it scrolled up, so you no longer have to click *Jump to present* to see what came since.
- New · **Remember where I was in each chat.** For the old way, turn this on in Settings → Preferences → Timeline (it is off by default), and a chat you left scrolled up opens where you left it.
- Improved · **Paste and drop anywhere in a room.** With nothing focused, Ctrl+V (Cmd+V on macOS) goes to the message box as on Discord, text after what you have written and pictures and files to the attachments, and files dropped anywhere in the window go to the open room.
- Improved · **The side panel's header lines up with the room's.** Threads, room info, people, pinned messages and the other cards of the side panel have a header as high as the room's, so the line under both runs across the window in one.
- Fixed · **Moving text in the message box.** Selected text in the message box can be dragged to another place in it again.

### Details

Based on Element Web 1.12.36 and Element Call 0.29.0, as 1.12.36-lattice.25; the call is
Lattice's package of it, 0.29.0-intercom.6, unchanged since .25. Installs up to
1.12.36-intercom.20 get it through its bridge, `v1.12.36-intercom.26`, as they got .25
([how](https://github.com/c4g7-dev/Lattice/blob/v1.12.36-lattice.26/docs/UPDATES.md#the-version-label)).

**Still to be tried on real devices:** none of this was tried in the installed app, only in tests
and in a browser: what other apps put on the clipboard, files dragged from a file manager on
Windows, macOS and Linux, a paste with nothing focused in Firefox and Safari, and how a chat opens
on screen. The list is at the end of these notes.

#### A chat opens at its newest message

- **Always at the bottom.** Opening a chat from the channel list, a notification, the spaces bar
  or a keyboard shortcut shows its newest message, scrolled all the way down, also a chat you left
  scrolled up. Until .25 such a chat opened where you had left it.
- **What still opens at a message:** a link to a message, a search result, a reply's quote, a
  pinned message and a thread, as before.
- **Unread messages** above still show the bar at the top (*12 new messages since 14:32*), which
  takes you to the first of them, and the line where you stopped reading stays in the timeline.
  Opening a chat at the bottom marks it read up to the newest message, as for a chat you had never
  opened.
- **No jump.** A chat you come back to is drawn as a new one is, the newest messages first and
  kept at the bottom (from .23). Before, a chat left scrolled up drew all its messages at once and
  then jumped to the old place.
- **The old way:** Settings → Preferences → Timeline → *Remember where I was in each chat*, off by
  default. On, a chat opens where you left it, as in Element.
- **Android** already opened every chat at its newest message, and is unchanged.

Checked: new unit tests open a chat, scroll it up, open another and come back. The chat comes back
at the bottom (this test failed before the change), and with the setting on at the old message and
offset; a link to a message still opens at it, and the unread bar still shows with its count. The
picture the tests keep of Settings → Preferences was taken again with the new switch. No browser
test was added, as the app's browser tests cannot load a Matrix client; the chat is drawn as on a
first visit, which was checked frame by frame in .23.

#### Paste and drop anywhere

- **A paste with nothing focused** (Ctrl+V, Cmd+V on macOS) goes to the room's message box, or to
  the thread's when a thread is open and has the focus or the last click. Text goes after what you
  have written, pictures and files to the attachments above the box, cleaned up as a paste in the
  box itself is, in the classic box and in the rich text editor. Typing with nothing focused goes
  to the same box. Before, a paste did nothing unless something in the room had the focus, and then
  its text went to the start of the message.
- **Left where it is.** A paste in a text field stays there: the search, a dialog, the call's own
  fields. Nothing is redirected while a dialog or menu is open, while text is selected in the
  messages (so that you can copy it), or where you cannot write (no permission, an upgraded room).
  The call's picture is the call's own page: a paste or a drop there is the call's, as before.
- **Files dropped anywhere in the window** go to the open room's attachments: on the header, the
  messages, the message box, the side panel, the chat beside a call or the room list (where they go
  to the open room, not to the room under the pointer). Files dropped on an open thread go to the
  thread's reply. *Drop file here to upload* covers the whole room while files are dragged, and
  reordering rooms by dragging them is unaffected.
- **A missed drop**, on a dialog, a notice, a room you cannot write in or with no room open, is
  ignored: the window no longer opens the file in place of the app.
- **Moving text.** Selected text in the message box can be dragged to another place in it again.
  Before, the room refused the drag, as it was not a file.

Checked in headless Chromium, in a frame laid out like a room with the app's style sheets: a real
Ctrl+C and Ctrl+V, with the messages focused and with nothing focused, adds the text once, at the
end of the draft; a paste in the search stays there; a picture, and a paste with a dialog open,
behave as above; files dropped on the header, the messages, the message box, the room list and the
side panel reach the room's attachments, and on a thread the thread's; the hint covers the room; a
real drag of text moves it within the box. Without the change the text landed at the start of the
draft and the drag of text did nothing. Unit tests hand the paste to the real classic message box,
the real rich text editor and the real attachment tray.

#### The side panel's header

- **One line across the window.** The header of every card of the side panel (a thread, threads,
  room info, people, a profile, pinned messages, files, notifications, extensions, a widget, the
  chat beside a call) is as high as the room's header beside it, 48 px instead of 64 px, with the
  same hairline in the theme's colour. The two lines meet at the panel's border without a step,
  also while the panel is dragged wider or narrower and beside a call in a voice channel.
- **What is in it** (the back button, the title, a card's "…" or the room info's search, the close
  button) stays centred in the lower header. The cards' content starts 16 px higher; nothing else
  moves.

Checked in headless Chromium against a made-up homeserver, in Lattice Midnight, Lattice Dark and
Lattice Light: the line under every card's header is on the same rows as the room header's, 0 px
apart (16 px before), beside a call and while the panel is resized. A new browser test draws each
card's header beside the room's with the app's style sheets and checks the height, the line's
place, width and colour (a custom theme's too), where the two lines meet, and the contents centred;
against the old style sheets 82 of its 124 checks fail.

#### The whole release

Checked on the final code: Element Web's unit tests (9,704, 23 skipped, in 893 files) and browser
tests (154, 12 skipped, in 5 files), the desktop app's (747, 2 skipped, in 43 files) and the shared
components' (1,426, 6 skipped, in 151 files); the type checks of the web app, its browser tests and
its Playwright tests, the desktop app and the shared components; knip (both passes, the strict one
too), oxlint and oxfmt on the whole repository, Stylelint, the strings, and the check for unused
settings. Element Call has not changed since .25, and its checks of .25 stand. Two problems were
found and fixed. The web app's type check failed with 7 errors in two older tests: the new paste
browser test, whose name ends in `.tsx`, was taken into the unit tests' type check, which left out
only the browser tests ending in `.ts`, and brought the browser's types with it, Electron's among
them; it is now checked with the browser tests, whose own check had not looked at it. And the
browser tests failed twice on this machine's fresh cache before passing: the test runner found
what the paste test loads only while it ran, prepared it and reloaded the page. It is now prepared
before they run, and from an empty cache they pass the first time. The Windows installer and the
Linux build were then made as for a release and looked into, with the web app built for .25
(`--skip-web`): they hold only the app, as .25's did (175 and 190 MB), its version reads
1.12.36-lattice.26, koffi's Windows binaries are in the installer, and nothing of koffi is in the
Linux build.

Not checked: the desktop app was not started (the Windows installer and the Linux build were
made only to look inside them). To be tried on real devices:

- **Pasting** in the installed app what other apps put on the clipboard: a screenshot tool, a
  picture copied from a browser, a file copied in a file manager; and the plain text mode of the
  rich text editor, whose paste the browser inserts (checked against a stand-in).
- **Dropping** files dragged from the file manager on Windows, macOS and Linux (X11 and Wayland),
  and a file dropped on the call itself.
- **The web app in Firefox and Safari**, where a paste with nothing focused may not reach the page
  at all.
- **Opening a chat** at its newest message on screen, from the channel list, a notification and
  the spaces bar, and with *Remember where I was in each chat* on.
- **The side panel's header** in the desktop app's own window (checked in Chromium).

## Android 26.11.1-lattice.26

### Highlights

- Improved · **In a call, the settings button opens the settings at once.** The gear at the top right of the call screen opens the call's Preferences straight away, upright and held sideways, instead of a small menu with a single *Preferences* entry to tap first.
- New · **Notifications through your server's own push server first.** Where your Lattice server runs its own push server, a new sign-in on the phone gets its notifications through the built-in connection to it, even with the ntfy app or Google services installed, while a provider you already use is kept.
- Fixed · **People's pictures in the channel list.** In the Lattice home layout, a conversation with a person shows their profile picture, as the desktop and their profile do, instead of the first letter of their name.

### Details

`android-v26.11.1-lattice.26`, based on Element X Android 26.11.1, version code 2026110146. Call
library 0.1.2-intercom.17, which opens Preferences from the gear, and RTC core 0.5.0-intercom.7
(26.11.1-lattice.25 had the call library 0.1.2-intercom.16 and the same core). Installs up to
26.11.1-intercom.20 get it through its bridge, `android-v26.11.1-intercom.26`, as they got .25.

**Not tried on a phone yet:** the gear in a real call, a new sign-in against a real Lattice server
that runs its own push server, an install updating from .25, and the pictures in the channel list
with a real account. The list is at the end of these notes.

#### The call's settings button

- **One tap.** The gear at the top right of the call screen opens Preferences at once, upright and
  held sideways. It used to open a menu with a single *Preferences* entry, and *Developer options*
  in developer mode.
- **Developer options** (developer mode only) is now the last row of Preferences, with a chevron,
  and opens in Preferences' place.
- A rotation keeps Preferences or Developer options open. Picture-in-picture closes them, as
  before, and back in the app one tap on the gear opens Preferences again.

#### Your server's push server first

- **A new sign-in** asks your server for its push server (`io.lattice.push` in its
  `.well-known/matrix/client`, as Lattice Server publishes it). If there is one and it is not known
  to be unusable, the built-in connection to it is chosen, ahead of Google (Play Store build) and of
  an installed ntfy app. Otherwise the order is as before: Google, then a UnifiedPush app such as
  ntfy, then the built-in connection with ntfy.sh; the same when your server cannot be reached at
  that moment.
- **Who is not moved.** A sign-in that already has a provider keeps it, whether you picked it or
  the phone did before this version. When the provider in use loses its app (ntfy uninstalled, for
  one), the phone chooses again as for a new sign-in, your server's connection first.
- **In the settings** (Notifications → Advanced settings → Push notification provider), the
  built-in connection is marked *Recommended: your server runs its own push server*, and while
  another provider is in use its row says *Recommended by your server: Built-in connection*.
  Nothing switches until you choose it.
- **The troubleshooter's** *Current push provider* says whether the connection in use is the one
  your server recommends, or which one it does and where to switch, without turning a working
  provider into a failure. Its quick fix when no UnifiedPush app is installed moves to the
  connection a new sign-in would get, and no longer says "built-in" when that is Google.

#### Pictures in the channel list

- **A person's picture.** In the Lattice home layout (new in .24), a conversation with one person
  shows its own picture if it has one, and the person's otherwise, as Element X's room list and the
  desktop do. It showed only its own, which such a conversation rarely has, so almost every
  conversation under *People* showed a letter.
- **Unchanged:** your own picture at the top of the rail, the people in a voice channel, the
  pictures beside messages and the member list.

#### Checks and limitations

- **Not tested on a phone.** No phone, tablet or emulator was used, and nothing was tried against
  a real server from the app. To be tried on real devices: the gear in a real call, upright,
  sideways and on a tablet, Developer options opening in Preferences' place, and back from
  picture-in-picture; a new sign-in against a Lattice server with `io.lattice.push`, on the F-Droid
  and the Play Store builds, with and without the ntfy app, the notifications arriving through the
  built-in connection, and a sign-in while the server cannot be reached; an install updating from
  .25 and keeping its provider; the channel list with people who have a picture and who have none,
  and a conversation with a picture of its own.
  What was checked:
  - *The settings button,* in the call library: one tap opens Preferences, upright and sideways,
    with and without developer mode, and the sheet appears; Developer options is Preferences' last
    row only in developer mode, and opens in its place; Preferences closes in picture-in-picture
    and opens again with one tap.
  - *Push:* a new sign-in with your server's push server gets the built-in connection ahead of
    Google and ntfy, and without one Google or ntfy as before; a provider already chosen, ntfy or
    Google, is kept; a provider that loses its app moves to your server's connection first, or
    without one to the first other provider; a server known to be unusable is not recommended; the
    recommendation in the settings and the troubleshooter, and none when the server has no push
    server; the quick fix's target and its button.
  - *Pictures:* new tests record which pictures the views ask to load. A conversation with no
    picture of its own asks for the person's (this test failed before the fix: no picture was asked
    for at all), one with its own asks for that, and the rail asks for your picture as soon as your
    profile brings it.
  - Paparazzi pictures of the call screen upright and sideways with Preferences over it and the
    Developer options row, of the notification settings' row and choice, day and night, and of the
    rail and the Home list with made-up people and a placeholder photo, looked at.
  - *The whole release, on the final code:* the unit tests of every module changed since
    26.11.1-lattice.25 (the home screen 205, the notification settings 310, the push service 372,
    the built-in connection 101, UnifiedPush 85) and of those that use what changed (the native call
    34, the app's navigation 114, the troubleshooter 26), Lattice's render tests through Paparazzi
    (309 pictures), the call library's (329 for its screens, 597 for the rest), both projects'
    Konsist rules (50 and 49), ktlint and detekt on the app's changed modules, and the F-Droid build
    compiles. Nothing failed.
  - No screenshot golden was recorded again (their files need git-lfs), and the pictures above are
    not committed.
- Known limitations: those of 26.11.1-lattice.25 remain.

## 1.12.36-lattice.25

### Highlights

- New · **Change a stream's quality while it runs.** Edit stream has a Quality section, Text, Motion or Low bandwidth with the resolution and the frame rate as in the share dialog, and a change applies at once to the stream that is on while the people watching it keep watching.
- New · **Zoom into a shared screen.** On a stream you focused or put in full screen, scroll or pinch to zoom up to 4× where the pointer is, drag to move around, and double-click or press 0 to see the whole screen again.
- Improved · **No mini player popping up on its own.** Leaving a chat pauses a video playing in its card instead of sending it to the mini player, and coming back you find it where it stopped, ready to go on from the same moment.
- New · **A pop-out button on every video card.** Beside the full screen button, it sends the video on to the mini player from the same moment, which keeps it across chats, while the card shows its picture dimmed with *Bring back*.
- New · **The old way, if you liked it.** Settings → Preferences → Chat → *Pop out a playing video when I leave the chat* (off by default) sends a video that is playing when you leave its chat on to the mini player, as before.
- New · **Stay on top for pop-outs.** In the desktop app a tile's pop-out window has *Stay on top*, so that a stream floats over your other windows, and Lattice remembers it for the next pop-out.
- Fixed · **Menus and dialogs open in their place.** The menus of the app and of the call, and the call's settings, share dialog and Edit stream, fade in where they belong instead of sliding in, or showing first far to the left of their button or in the middle of the call.
- Fixed · **Call controls on a narrow screen.** On a phone-sized screen the call's controls get smaller and the least needed give way instead of running off the edge, and the stream floating over the grid stays inside the window.

### Details

Based on Element Web 1.12.36 and Element Call 0.29.0, as 1.12.36-lattice.24; the call is
Lattice's package of it, 0.29.0-intercom.6. Installs up to 1.12.36-intercom.20 get it through
its bridge, `v1.12.36-intercom.25`, as they got .24
([how](https://github.com/c4g7-dev/Lattice/blob/v1.12.36-lattice.25/docs/UPDATES.md#the-version-label)).

**Still to be tried on real devices:** a stream's quality changed while it runs, against a real
LiveKit server and with real windows and screens (it was measured in a real browser over a direct
connection), Stay on top in the installed app, zoom with a touchpad or a touch screen, the
controls on a real phone, and YouTube's and Vimeo's own players in the packaged app. The list is
at the end of these notes.

#### Quality while you stream

- **Quality in Edit stream.** Each of your streams has a *Quality* section in its own Edit
  stream: *Text / sharp*, *Motion / smooth* or *Low bandwidth*, and the resolution and the frame
  rate, as in the share dialog. The change applies at once to that stream, which keeps its window
  or screen, its sound and its viewers, who keep watching. The share dialog keeps its own choices
  for your next stream.
- **What changes** is only how the stream is captured and sent: the capture's size and frame
  rate, the bitrate, and what a slow connection takes first (Text and Low bandwidth keep the
  picture sharp and give up frames, Motion gives up a little of both). The server's budget per
  viewer is worked out again with the new settings. If a change fails, the stream goes on as it
  was and Edit stream says so.
- **When the capture can't follow.** A window or screen gives at most its own size and frame
  rate. If it gives less than you asked for (30 fps when you asked for 60, say), the desktop app
  captures the same window or screen again without the picker, on Windows and on Linux with X11.
  Where it can't (Wayland, a browser), Edit stream says what the stream is sent at, and sharing it
  again gives more.
- **What you picked goes with the stream.** The desktop app captures a stream's window or screen
  again without the picker only while that stream is on: once it stops, or the call ends or
  reloads, the app forgets what you picked for it. Before, it remembered the pick (used for a
  share's sound) for as long as it ran.

Checked: in a real Chromium, over a direct WebRTC connection with the call's own capture and
encoding code, one stream was changed three times while it was watched, and each change arrived
on the same received track, with no new negotiation and nothing holding it back: *Low bandwidth*
at 1280 × 720 and 15 fps (1.5 Mbit/s), *Motion* with 1080p and 60 fps at the source's own
1600 × 900 and 60 fps (8.3 Mbit/s), *Text* with 720p and 30 fps at 1280 × 720 and 30 fps
(4.6 Mbit/s). A real LiveKit server could not be used this round (its Docker service was off
after the machine restarted). New unit tests cover the publisher changing a running stream's
encodings (bitrate, frame rate, scale and what gives way), the Quality section, a change reaching
the stream that is on with the budget worked out again, a change that fails, and in the desktop
app the capture again without the picker, armed only for a stream that is on and forgotten when it
stops, when the call ends and when the page reloads. Pictures of Edit stream with its Quality
section, and with a stream sent at less than asked, were looked at.

#### Zoom, Stay on top and narrow screens

- **Zoom.** On a stream that is focused (clicked) or in full screen, scroll or pinch to zoom from
  1× to 4× where the pointer is, drag to move around, and double-click or press 0 to see the whole
  screen again; + and − zoom around the middle. The picture never shows past the screen's edge,
  and a small "2×" with *Reset zoom* sits at the foot of the tile. While you are zoomed in, a click
  or a drag moves the picture and doesn't unfocus it; *Reset zoom* and Escape leave the zoom too,
  and so does leaving the focus or full screen. Streams only, not cameras. Only the picture is
  enlarged: nothing more is downloaded.
- **Pop-outs.** Each of someone's streams has its own pop-out window (screen 2's used to replace
  screen 1's). In the desktop app the pop-out's bar has *Stay on top*, which keeps the window above
  your other windows, and Lattice remembers it for the next pop-out. It is offered only where the
  app can keep a window on top: not on Wayland (unless Lattice runs on X11 there), and not in a
  browser. The app does it only for the pop-out windows of its own call.
- **Narrow screens.** The call's controls are measured as they are drawn. When they don't fit,
  they first get smaller and closer together, then who is watching beside the share button gives
  way (your stream's tile still shows it), then raising a hand, then the layout switch, and last
  the share button. Element's own narrow rules stay (no raising a hand under 320 px); the share
  button, which Element hides under 370 px, stays where it fits, down to 320 px. The stream
  floating over the grid shrinks to fit a phone held upright instead of being cut off at the side.

Checked: tests of the zoom (1× to 4×, around the pointer and around the middle, never past the
edge, the keys, a click while zoomed in, leaving the focus) and, in a real browser, a focused
stream zoomed with the wheel and the keys and moved with the mouse; *Stay on top* offered only
when the app says it can and remembered, and the desktop app's answer (the call's own pop-outs
only, not on Wayland); the controls in a real browser at 320, 360, 390 and 430 px wide, upright
and on the side, with nothing past the window's edge and the floating stream inside it. Pictures
of the controls at 320, 360 and 390 px, a zoomed stream and a pop-out with Stay on top were
looked at.

#### The mini player

- **Nothing pops out on its own.** Leaving a chat no longer sends its video to the mini player. A
  video playing in its card pauses and keeps its place; a paused one is left as it is. Coming back,
  the card shows the video where it stopped, still paused, and ▶ goes on from the same moment. A
  card scrolled out of view keeps its video playing, and the settings, which cover the chat
  without leaving it, change nothing.
- **Pop-out, by hand.** A button beside the full screen button, in the card's corner when you
  point at it, sends the video on to the mini player from the same moment. The card then shows its
  picture dimmed with "Playing in the mini player" and *Bring back*, so that there is never a
  second player for the same video. The mini player stays across chats until you close it or bring
  the video back. A video sent in the room has the same button over its player, and a Short pops
  out into the upright mini player.
- **The time kept.** Closing the mini player, or playing another video, keeps where the video
  stopped: the card shows that time in its corner with a thin bar of how far it got, and ▶ starts
  there (YouTube's `start=`, Vimeo's `#t=`, the time of a file). The last 50 are kept while the app
  runs, none under 1 s or in the last 2 s, so a video played to its end starts again from the
  beginning; signing out forgets them.
- **The old way**, for those who liked it: Settings → Preferences → Chat → *Pop out a playing video
  when I leave the chat*, after the link preview switches, off by default and kept on this device.
  On, a video playing when you leave its chat goes on in the mini player; a paused one never pops
  out. It stays available with link previews off, as a video sent in the room plays in its card
  too.
- **What counts as playing** is what YouTube's player tells the app (its state, time and length,
  in the messages that have told the end of a video since .22), and the app's own player for a
  video sent in the room. A player that tells nothing, any Vimeo video or a YouTube video whose
  messages something blocks, is never popped out: leaving its chat stops it, keeping the last time
  known, as it could be neither paused nor seen.
- **The same player throughout.** The video's frame is never moved: it is hidden while its chat is
  out of view, and drawn over the card, or in the mini player, when it is seen again. Pausing,
  coming back, the pop-out and *Bring back* keep the very same moment, without loading anything
  again. A chat counts as left once the timeline has stopped showing the card for 0.3 s (another
  chat, home, a space's home), and a video far up a long chat counts as left when the timeline lets
  go of it.
- **Other cases.** Two videos never play at once: playing another stops the first and keeps its
  time. A thread showing the same message takes the video over from the timeline, and gives it
  back. Leaving a room, or being removed from it, closes its video.

Checked: the web app's tests of the embeds, the link cards' view model and the settings (460 in 35
files): leaving a chat with a video playing (paused through YouTube's player, or the app's own
player paused, with no pop-out), with one paused (nothing sent to it) and with a player that tells
nothing (stopped); the setting both ways, the pop-out and *Bring back*, closing the mini player,
the times kept and the start times, a thread, a removal, signing out. The shared components' link
cards and mini player (30): the pop-out button beside full screen, shown when pointed at and on
focus, the dimmed picture with *Bring back*, the time and its bar. Then the whole flow in headless
Chromium, with the app's real cards, store, player and mini player and a stand-in page that
answers as YouTube's player does: a video played in its card and the chat left (paused, no mini
player; back, the same player at the same time), left while paused (nothing sent to the player),
popped out (it stays through another chat, and *Bring back* returns the same player to the card),
the mini player closed (the card shows the time, and ▶ asks for `start=` at it), the setting on (a
playing video pops out on leaving, a paused one does not), a player that tells nothing (never
popped out, stopped on leaving), and a second video replacing the first, which keeps its time.
Pictures of that run, with made-up people and pictures, were looked at.

#### Menus and dialogs in their place

- **No slide.** Compound, the design system of the app and the call, slides every menu 12 px
  towards its place while it fades in (0.18 s). Lattice keeps the fade and drops the slide, in the
  app (a room's menu, the user menu, a space's menu, a room's right-click menu) and in the call
  (the arrow beside the share button, the microphone and camera menus, a tile's menu). Tooltips, a
  message's options, a space's right-click menu and the reaction picker were already drawn in their
  place.
- **No jump in the call.** When a menu of the call opens, the app gives the call its whole window
  for a moment, so that a long menu can reach past the call, as for its dialogs. The menu was drawn
  for one picture as far to the left and up from its button as the call is from the window's
  corner. The call's menus and tooltips now float in a layer kept in place with the call, so they
  never leave their button; a dialog's menus stay with the dialog.
- **The call's dialogs** (settings, sharing your screen, Edit stream) were shown before the call
  had the window: for a picture or two in the middle of the call, then in the middle of the window
  (160 px to the left and 24 px up for a call beside the room list). A dialog now stays hidden
  until the call has the window, a few hundredths of a second, and zooms in there. Closing, the call
  keeps the window until the dialog has faded out, where it used to jump back to the middle of the
  call.
- **The microphone menu without a microphone** opens at the size it keeps. With no microphone, or
  no permission to use it, a line saying so took the level meter's place a moment after the menu
  opened; it is taller, so the menu's top moved up 15 px. The meter keeps room for that line from
  the start, so with a working microphone its row is a little taller than before.

Checked in headless Chromium, recording where each menu and dialog is drawn in every picture
after it opens: the share menu alone and with the call given the whole window as the app does,
the microphone menu without a microphone, settings and the share dialog opening and closing, a
tile's menu and right-click menu, a tooltip, and in the web app the user menu, a room's menu and
right-click menu, a tooltip, a message's options, a space's right-click menu and the reaction
picker. New browser tests open the share menu, the microphone menu without a microphone and the
share dialog (each alone and with the call given the window), and a menu of the app with motion
not reduced: each is in the same place from its first visible picture until 0.3 s later, and the
share dialog in the middle of the window until it is gone. The stories of the meter, the device
buttons, the share dialog, the call's footer and the window given to the call (55) pass.

#### The whole release

Checked on the final code of both forks: Element Web's unit tests (9,654, 23 skipped, in 891
files) and browser tests (15, 12 skipped), the desktop app's (747, 2 skipped, in 43 files) and the
shared components' (1,426, 6 skipped, in 151 files); Element Call's unit tests (2,031, 7 skipped,
in 184 files) and browser tests (65 in 9 files); the type checks of the web app, the desktop app,
the shared components and Element Call, knip (both passes, the strict one too), oxlint and oxfmt
(in Element Web on the whole repository), Stylelint, the strings of both, and Element Call's check
of what its library builds leave to the app around them. One test failed, and is fixed: the
picture the tests keep of Settings → Preferences had not been taken again when Chat gained *Pop
out a playing video when I leave the chat*, and the new switch is the only change in it. The
shared components' first run stopped before any test ran, as the test runner met the pop-out
button's new icon, prepared it and reloaded its page (a cache of this machine, not the code); run
again, every test passed. The Windows installer and the Linux build were then made as for a
release and looked into, with the web app built for .24 (`--skip-web`): they hold only the app,
as .24's did (175 and 190 MB), its version reads 1.12.36-lattice.25, koffi's Windows binaries are
in the installer, and nothing of koffi is in the Linux build.

Not checked: the desktop app was not started (the Windows installer and the Linux build were
made only to look inside them). To be tried on real devices, in the installed app:

- **Quality while you stream:** a real window and a real screen changed in Edit stream, against
  a real LiveKit server and on a home connection; the capture again without the picker on Windows
  and on Linux with X11, and Edit stream's line on Wayland.
- **Stay on top** on Windows and on Linux with X11, and that it is not offered on Wayland.
- **Zoom** with a touchpad's pinch and a touch screen (the tests used the wheel, the keys and a
  mouse).
- **The controls on a real phone**, in a phone's browser (checked in a browser at 320, 360, 390
  and 430 px).
- **The videos' own players in the packaged app:** YouTube's messages while an ad plays, its pause
  when you leave a chat, and `start=` after the mini player is closed; Vimeo's, which tells nothing,
  so leaving its chat should stop it; and a long chat that lets go of a card while you scroll far
  away.
- **Menus and dialogs** where the app itself gives the call its window (the tests grew the call's
  frame as the app does).

## Android 26.11.1-lattice.25

### Highlights

- New · **Videos play in their card.** A YouTube, Vimeo or video file link now plays right in its card instead of opening the mini player, pauses when you leave the chat, and goes on later from where it stopped, which the card shows in its corner.
- New · **A pop-out button on every video card.** Beside the full screen button, it sends the video on to the mini player from the same moment, which keeps it across chats, while the card shows its picture dimmed with *Bring back*.
- New · **The old way, if you liked it.** Settings → Chat → *Pop out a playing video when I leave the chat* (off by default) sends a video that is playing when you leave its chat on to the mini player instead of pausing it.
- New · **Change your stream's quality without stopping it.** While you share your screen its sheet is *Edit stream*, where Text, Motion or Low bandwidth, the resolution, the frame rate and your phone's sound change at once and the people watching keep watching.
- Improved · **Your share follows the call's bandwidth.** Where your server sets a budget for calls, the phone divides it between your screen, your camera and your screen's sound as the desktop does, and adjusts them while you share instead of working it out once at the start.
- New · **A sound when someone starts sharing.** The desktop's short sound plays when someone else in the call starts sharing their screen, at the call's sound level and not while you are deafened.
- Fixed · **Held sideways, the controls no longer cover the people beside a share.** On a small phone, or with push to talk beside the controls, the column of people next to a shared screen or a focused tile stops above the controls, and the settings button and *Stop watching* keep clear of the tiles and the other buttons.

### Details

`android-v26.11.1-lattice.25`, based on Element X Android 26.11.1, version code 2026110145. Call
library 0.1.2-intercom.16, RTC core 0.5.0-intercom.7, which changes a stream's bitrate and frame
rate while it is sent (26.11.1-lattice.24 had the call library 0.1.2-intercom.15 and the core
0.5.0-intercom.6). Installs up to 26.11.1-intercom.20 get it through its bridge,
`android-v26.11.1-intercom.25`, as they got .24.

**Not tried on a phone yet:** the videos in their cards with YouTube's and Vimeo's real pages, a
share's quality changed in a real call, the budget with real viewers, the sound of a new share,
and the column held sideways on real phones and tablets. The list is at the end of these notes.

#### Videos in their card

- **In the card.** A link's video plays in the card's own frame; a linked video file plays there
  with the app's player and its controls. A video you sent or received, opened from the media
  viewer and minimised, still plays in the mini player alone.
- **Leaving the chat** (another chat, home, the settings, a thread, a picture opened full screen)
  pauses a playing video and keeps its time; a paused one is left alone. The card shows the time in
  its corner with a thin bar of how far it got, and ▶ goes on from there. The app going to the
  background pauses the video where it is. A card scrolled out of the timeline stops its video,
  keeping the time, as the timeline lets go of what it doesn't show.
- **Pop-out and Bring back.** The pop-out button, beside full screen in the frame's corner, plays
  the video on in the mini player from the time it had reached; *Bring back*, or *Back to the
  message* in the mini player, plays it on in its card. A web player can't move between the two,
  so the video loads again in the other place at that time. The mini player stays across chats
  until you bring the video back or close it, which leaves the card at the time it reached.
- **One at a time.** Playing another video, in its card or in the mini player, stops the one that
  played and keeps its time. A video that reaches its end shows its picture and ▶ again, from the
  start. The last 50 times are kept until the app is closed.
- **What tells "playing"** is the player's own `<video>`, which the app reads every half second
  with a script it runs itself; nothing of the app is handed to the page. While YouTube shows an
  ad, or before the video has loaded, there is no answer, and a video in that state never pops
  out: it stops where it was last known to be.
- **The setting** sits last under Settings → Chat → Link previews and is greyed out while link
  previews are off. On, only leaving the chat pops a video out, never scrolling.

#### Sharing your screen

- **Edit stream.** While you share, the share sheet is *Edit stream*: *Text / sharp*, *Motion /
  smooth* or *Low bandwidth*, the resolution, the frame rate and your phone's sound, changed at
  once. *Edit* on the "You're sharing your screen" banner, a long press on the share button, or
  More opens it; its Stop button ends the share. The size and frame rate change on the capture you
  already allowed, and the bitrate on the same stream, so viewers see it change without a gap.
  Your phone's sound is a stream of its own: turning it on or off starts or stops it, and a new
  quality starts it again, which viewers hear as a short gap.
- **The server's budget, live.** Where the server sets a budget for calls, the phone uses the
  desktop's own sums: what each viewer can be sent goes first to your screen's sound, and your
  screen and camera divide the rest in proportion to what each would be sent at, neither below the
  minimum that keeps it watchable nor above what you chose. It is worked out again as people join
  or leave and your camera goes on or off, and only ever lowers what you send. Both count everyone
  in the call, watching or not, as the desktop counts them. The sheet's line *Limited by the
  server to …* says what your running share is held to.
- **The sound of a new share** is Element Call's own, the file the desktop plays. It plays when
  someone else starts sharing, once for several starting together, at the call's sound level; not
  while you are deafened, and not for your own share. Neither app plays one when a share stops.

#### Held sideways

- **The column beside a share** or a focused tile keeps its usual tiles where the controls are
  beside it, as on most phones and tablets. Where they would reach under it (a small phone, push
  to talk beside them), its tiles get slightly smaller and the top of the next one shows, so you
  can see there is more to scroll; where they still would, the column ends above them, shown or
  not, and a tile scrolled past disappears there instead of showing through them.
- **The top bar** ends beside the column where its settings button would sit on the first tile,
  which centres the room's name over the shared screen, and a shared screen's buttons at its top
  left (who is watching, *Stop watching*, a raised hand) move right of the minimise button. Upright,
  and sideways without a share or focus, nothing changes.

#### Checks and limitations

- **Not tested on a phone.** No phone, tablet or emulator was used for any of this, and nothing was
  tried against a real server from the app. To be tried on real devices: YouTube's and Vimeo's real
  pages in the web view (their `<video>` found and read, the pause when you leave, the start time
  after a pop-out and after *Bring back*, the ad check, YouTube's own full screen button in a card),
  the order in which a phone's screens stop and the timeline lets go of a card when you leave a
  chat, on a phone and a tablet, and the sound after the app goes to the background with a video in
  its card; a share's bitrate and frame rate changed on a real media server and kept after the
  connection is renegotiated, the capture resized and the phone's sound started again on the same
  permission, and what viewers see and hear during a change; the budget with real viewers, the same
  as the desktop sends for the same call, and how often it changes in a large call; the moment and
  loudness of the sound of a new share; the column, the top bar and *Stop watching* on real phones
  and tablets, with real controls, push to talk, system bars, display cutouts and right to left.
  What was checked:
  - *Videos in their card:* the mini player's tests (48: leaving a chat while a video plays, is
    paused or its state is unknown, the setting both ways, the pop-out, *Bring back*, closing, the
    end of a video, another video, leaving the room, the 50 times kept, the page's answers read,
    the start times for YouTube and Vimeo), the timeline and link cards (790, 1 skipped as before:
    the card's state from the player and the times written), the settings (306, with the new
    switch), the preferences store (15) and the media viewer (164). Paparazzi pictures of the cards
    and the Chat settings, day and night, looked at.
  - *Sharing your screen:* the budget against every case of the desktop's own tests, with the same
    results to the bit per second (16); applying it again (14: people coming and going, the camera
    on and off, the sound, a change of the share, only what changed sent again); what a change of
    the share does (8: a new size, a new bitrate, the sound on, off or at another quality,
    nothing); the sound's rules (5) and its file, byte for byte the desktop's (1). The call
    controller (a running share following new choices without stopping, the sheet's line, the share
    counted for everyone, the sound for others only, once, and not while deafened) and the call
    screen (Edit stream, its Stop button and how it opens). In the core, 7 new tests of changing a
    running stream's encoding, beside its 69 others; those that need the media engine are compiled
    for the phone only, as there is none for this computer.
  - *Held sideways:* 5 new tests of the column (the controls beside it on a 915 × 412 phone and a
    1280 × 800 tablet, under whole tiles only at 915 × 412 with push to talk, and under it at
    640 × 360 with push to talk, at 600 × 360 and on the tablet with push to talk) and 2 on the
    call screen (the controls as wide as the column is told; the settings button and *Stop
    watching* clear of the column and the minimise button). Paparazzi pictures with made-up people,
    before and after, on the phone, the tablet and a 640 × 360 phone with push to talk, with and
    without a focused tile, and of the Edit stream sheet and the banner with its Edit button,
    looked at.
  - *The whole release, on the final code:* the unit tests of every module changed since
    26.11.1-lattice.24 (the messages 790 with 1 skipped, the settings 306, the mini player 38 and
    its API 10, the preferences store 15) and of those that use what changed (the media viewer 164,
    the call 34), Lattice's render tests through Paparazzi (309 pictures), the call library's (324
    for its screens, 597 for the rest), both projects' Konsist rules (50 and 49), ktlint and detekt
    on those modules and the UI tests, and the F-Droid build compiles. Nothing failed.
  - No screenshot golden was recorded again (their files need git-lfs), and the pictures above are
    not committed.
- Known limitations: your share's budget counts everyone in the call, watching or not, as the
  desktop's does; counting only those who watch, which would let a share few people watch go at a
  higher quality, is built into the call library but off, for both apps to turn on together. Those
  of 26.11.1-lattice.24 remain, except that a card's video now plays in its card: some of the
  desktop's room list is not on Android yet (its own sections, reordering by dragging, the People
  section inside a space, subspaces in the rail); *Strong* noise suppression is not offered; read
  receipts stay at the right edge; a link pasted and sent at once goes without a card of its own;
  with the phone sideways in split screen the call's bar can overlap the lowest names; a space's
  welcome screen cannot be set up and its invite links cannot be listed or revoked on Android;
  replies, edits and messages in threads are sent without link previews; and a role is moved with
  up and down buttons, not dragged.

## 1.12.36-lattice.24

### Highlights

- New · **Share more than one screen or window at once.** While you share, *Share another screen or window* under the share button's arrow adds a second or a third (both monitors, say, or a game and its map), and everyone sees each as a stream of its own, "Ada: screen 2", with its own Watch stream, viewers, volume, focus, full screen and pop-out.
- New · **Your streams in one bar.** With two or three running, a bar above the call's controls lists them with who watches each, *Edit* and *Stop*, and a stream that nobody watches is not sent at all.
- Improved · **Bigger Shorts.** A YouTube Short's card shows it 560 px high instead of 340 (less in a short window), and the card is only as wide as the clip, its title wrapping above it, instead of leaving an empty band beside it.
- New · **Full screen on every video card.** Pointing at a video's card shows a full screen button in its top right corner that plays the video over the whole screen, Shorts included, and Escape brings it back still playing.
- Improved · **An upright mini player for upright videos.** A Short, or a video you filmed upright with your phone, goes on in an upright mini player (180 × 320) instead of a narrow strip inside a wide one, made lower where the window is too low for it.
- Improved · **Smoother with many rooms.** The room list's direct messages and two rules of the settings no longer use a kind of style rule that the browser checked again each time anything was added to the page, a message, a menu or a tooltip.

### Details

Based on Element Web 1.12.36 and Element Call 0.29.0, as 1.12.36-lattice.23; the call is
Lattice's package of it, 0.29.0-intercom.5. Installs up to 1.12.36-intercom.20 get it through
its bridge, `v1.12.36-intercom.24`, as they got .23
([how](https://github.com/c4g7-dev/Lattice/blob/v1.12.36-lattice.24/docs/UPDATES.md#the-version-label)).

**Still to be tried on real devices:** two or three screens shared at once from a real computer
(they were tested against a real LiveKit server, with made-up screens in a browser), their upload
on a home connection, and YouTube's player in full screen inside the packaged app. The list is at
the end of these notes.

#### Several screens at once

- **Share another.** While you share, the arrow beside the share button has *Share another
  screen or window*: up to three at once, say both monitors, or a game and its map. Each one asks
  the picker on its own and remembers what it shares. The share button still stops everything at
  once, and one stream works exactly as before.
- **Your streams.** With two or three on, a bar above the call's controls lists them, "Screen
  1", "Screen 2" (with the monitor or window where the desktop app knows it), each with who is
  watching it, *Edit* and *Stop*. It has a row of its own, so nothing of the call goes under it.
  The eye beside the share button counts the people watching any of your streams.
- **Edit stream, per stream.** The arrow's menu has *Edit screen 1*, *Edit screen 2*: each one
  changes window or screen, and turns a sideways screen, on its own.
- **Sound.** Your first stream keeps its sound as before: the system's, or the sources and apps
  you chose, mixed. A further stream can send the system's sound only while no other stream does,
  so that nothing is heard twice; in its Edit stream, *Send the sound of this screen or window*
  turns it on or off (in the desktop app on Windows). Chosen sources and apps stay with your first
  stream, so on Linux, where a share's sound is the sources you choose, a further stream has none.
- **Watching.** Everyone sees each of your streams as its own, "Ada: screen 2", with its own
  *Watch stream*, viewer count, volume, focus, full screen and pop-out. Each is watched on its
  own: *Watch stream* on screen 2 receives screen 2 only, and a stream nobody watches costs
  nothing, as its sender sends nothing for it. Who is watching is told per stream.
- **Bandwidth.** The server's budget for each viewer is divided between your streams and your
  camera, each in proportion to what it would be sent at and never below what keeps text sharp,
  as one stream and the camera already divided it.
- **Older apps.** Lattice before this version, Element Call and Element X see one stream of
  someone who sends several, the first; their watching counts for that one. Lattice for Android
  shows each of them from 26.11.1-lattice.24 on.
- **The desktop app.** The system's sound and an app's sound are armed for the stream they
  belong to only, and only for the call built into the app. On Wayland one portal picker opens
  at a time; on Hyprland each stream knows its monitor, for a screen that is turned.

Checked: against a real LiveKit server (1.13.11) in headless Chromium, Ada published a camera
and two 1080p screens through the call's own publisher (the second named `screen:2`), and Bo,
joining as the app does, saw two shares, each a tile of its own. With nobody watching, both
screens sent 0 kbit/s. Bo watching screen 2 only: subscribed in about 0.1 s, its first picture
in 0.2 s; screen 2 sent its small layer (960 wide for a 960 × 540 tile, about 1.2 Mbit/s) while
screen 1 stayed at 0 kbit/s with every layer off. Ada stopping screen 1 left screen 2 going,
still number 2 and still watched; once Bo stopped watching, screen 2 sent nothing again. New
unit tests cover the share numbers and track names, the watching message in both forms both ways
(with its limits), who watches which screen, the budget divided between several screens,
starting and stopping further screens and their sound, two screens of one person as two tiles
with one stopping alone, and the desktop app's grants, arming, pickers and Hyprland monitors per
share. Every test from before passes unchanged, and one screen is sent and received exactly as
in .23. Pictures of the call with made-up people (the bar with two screens, each with what it
shows and who watches it; the share menu; someone else's two screens in the spotlight and in the
equal grid, one of them watched) were looked at.

#### Shorts, full screen and the mini player

- **Bigger Shorts.** A YouTube Short's card shows it 560 px high instead of 340, and at most 70 %
  of the window's height in a short window. The card is only as wide as the clip, its title
  wrapping above it, instead of leaving an empty band beside it.
- **A full screen button on every video card**, in its top right corner when you point at the
  card or reach it with the keyboard. The video starts, or goes on, over the whole screen; Escape
  brings it back, still playing. YouTube's own upright player for Shorts has no full screen
  button, so this one is Lattice's: real full screen, not a lightbox, so that Escape works even
  while YouTube's frame has the keys, and the player is not moved, so it goes on playing. It sits
  in the card's corner and not over the video because the playing video's frame covers the
  video. The player's frame allows YouTube's own full screen button as before (nothing changed
  there since .22; a test now checks it).
- **The upright mini player.** A Short, or an upright video sent as a file, goes on in an
  upright mini player: the wide one turned on its side, 180 × 320 (the 320 px side kept), at
  least as wide as its bar needs for its buttons. If the app's window is too low for it under the
  call's window and above the bottom bar, its picture is made lower (down to 160 px) and the clip
  gets bars at its sides, rather than the mini player going out of view.

Checked: the web app's tests of the embeds, the link cards' and the mini player's view models,
the settings layer and the floating window (532 then, in 31 files), among them the frame's full
screen attributes, the card's full screen button (it plays the video, or makes the one playing
full screen, once its frame is there), an upright video's window and its height in a low window,
and an upright uploaded video. In the shared components, the link cards' and the mini player's
views (26): the Short's frame 560 px high and the card as wide as it, the button shown when
pointed at and on focus, the upright window 180 × 320 and lowered. The pictures before and after
were looked at.

#### Smoother with many rooms

- **Rules the browser had to check again.** A style rule with `:has()` in it can make the browser
  check it again across the page each time anything is added to it: a message, a menu, a
  tooltip. The face of a direct message's row is now sized on the face itself, and two rules for
  the settings and the floating call window that asked for `:root:has(…)` now ask for a class
  the app puts on the page (`mx_SettingsLayer_rootPresent`, `mx_PictureInPictureDragger_shown`).
- **What it saves.** The direct messages' rule alone cost 1.7 ms each time anything was added (8
  to 9 ms on a computer four times slower). Leaving Element's own rules aside, adding an element
  now costs 1.3 ms instead of 2.8 (6 ms instead of 16). One rule of Element's, in the message
  action bar, costs more (3 to 6 ms, 18 to 22 ms) and is left as it is, so in a room with
  messages the gain is smaller.

Checked: the room list was drawn in the release build with the old and the new rules: the same
pixels and row heights (direct messages 44 px, channels 36), with and without the pointer on a
direct message. The settings layer's and the floating window's tests check the classes on the
page.

#### The whole release

Checked on the final code of both forks: Element Web's unit tests (9,615, 23 skipped, in 890
files) and browser tests (13, 12 skipped), the desktop app's (735, 2 skipped, in 42 files) and the
shared components' (1,422, 6 skipped, in 151 files); Element Call's unit tests (1,996, 7 skipped,
in 182 files) and browser tests (47 in 7 files); the type checks of the web app, the desktop app,
the shared components and Element Call, knip, oxlint and oxfmt (in Element Web this time on the
whole repository, not only on what changed), Stylelint, the strings of both, and Element Call's
check of what its library builds leave to the app around them. Nothing that the branches of this
round did failed. What failed had already failed before this round, and is fixed without changing
anything the app does: in Element Web, four files that were not formatted, a variable marked as
changing that never changes, and knip's list of what is unused (`pactl`, which the share's sound
runs on Linux, is part of the system and not a package; upstream's call tiles, which Lattice's own
replace, are kept as upstream has them; eight functions that only tests use are marked as such);
in Element Call, a part of the Matrix SDK that upstream's code imports was missing from the list
of what its component and SDK builds leave to the app around them (the build that Lattice ships
does not use that list). The tests of what these fixes touched were run again after them. The
Windows installer and the Linux build were then made as for a release and looked into, with the
web app built for .23 (`--skip-web`): they hold only the app, as .23's did (175 and 190 MB),
koffi's Windows binaries are in the installer, and nothing of koffi is in the Linux build.

Not checked: the desktop app was not started (the Windows installer and the Linux build were
made only to look inside them). To be tried on real devices, in the installed app:

- **Two or three screens at once** on real computers: Wayland's portal picker for each and
  Hyprland's monitor for each (a turned screen), the sound of a second screen on Windows, and the
  upload of three screens on a home connection.
- **A phone in the call** (Lattice for Android 26.11.1-lattice.24): each of the desktop's screens
  a tile of its own there, and the counts of each screen agreeing on both sides.
- **YouTube's player in the packaged app:** its own full screen button on a normal video, and
  full screen from the card while a Short plays.

## Android 26.11.1-lattice.24

### Highlights

- New · **The desktop's message layout.** Messages look as they do on the desktop: everyone's on the left, a group starts with the sender's avatar, their name in their role's colour and the time, and the text sits under it across the whole width without bubbles; Settings → *Message layout* → *Bubbles* brings Element's back.
- New · **Your spaces down the side.** The home screen is the desktop's: a rail of your spaces on the left, each with a badge for what is new in it, and beside it the channels of the space you pick, in categories that fold with a tap; Settings → *Home layout* → *Classic* brings Element's list back.
- New · **Voice channels on by default.** Call rooms are voice channels without a trip to Labs, as on the desktop: a speaker and the people in their call under them, one tap to join, and nobody rung.
- New · **Push to talk.** Settings → Calls → *Voice* and the call's Preferences offer push to talk, as on the desktop: your voice goes out while you hold a wide Talk button on the call screen, or a volume key you choose.
- New · **Voice activity with a level meter.** In voice activity, the default, your voice is sent only while you speak and the room's noise is not, with a sensitivity set by itself or by hand on a meter that shows your level live.
- New · **Several screens from one person.** When someone on the desktop shares two or three screens at once, each one has a tile of its own on your phone, "Ada: screen 2", which you watch, stop watching and turn up or down on its own.
- Improved · **Full screen for videos.** YouTube's own full screen button now works in the app, and every video's card has a button that plays the video over the whole screen at once.
- Improved · **Shorts fit the phone.** A Short's card is only as wide as its upright frame, its title wrapping above it, and the mini player plays it upright instead of in a wide window with bars at its sides.

### Details

`android-v26.11.1-lattice.24`, based on Element X Android 26.11.1, version code 2026110144. Call
library 0.1.2-intercom.15, RTC core 0.5.0-intercom.6 (26.11.1-lattice.23 had the call library
0.1.2-intercom.13 and the core 0.5.0-intercom.5). Installs up to 26.11.1-intercom.20 get it
through its bridge, `android-v26.11.1-intercom.24`, as they got .23.

**Not tried on a phone yet:** the message layout and the rail under a thumb (a long room, a long
list of spaces), push to talk with a real volume key and the phone's own noise suppression, a
desktop sharing two or three screens to a phone in a real call, and YouTube's player in full
screen. The list is at the end of these notes.

#### The message layout

- **As on the desktop.** Everyone's messages are on the left, yours too. A group of messages
  starts with the sender's avatar, then their name in their role's colour and the time on one
  line, and the text under it across the whole width, without bubbles. Further messages from the
  same person go straight under it.
- **Settings → Message layout**, under the theme and the dark style, chooses between Lattice (the
  default) and Bubbles, Element's layout with your own messages on the right, unchanged. The
  change shows at once in every room.
- **Groups follow the desktop's rules.** A message joins the one above it when it comes from the
  same person, with the same name and avatar, at most five minutes after the message above (not
  after the first of the group). Both must be removed messages, or neither, and of the same kind:
  text, pictures, videos, files, voice messages and stickers count as one kind; polls and messages
  that can't be decrypted are others. A date line ends a group, and so does a room change or a
  call; the "New" line does not. When threads are on, a thread's summary ends the group around
  its first message. In Pinned messages, every message shows who sent it.
- **The time** of a message inside a group appears in the avatars' column while you press the
  message, as the desktop shows it when you point at it. A long press still opens the actions,
  with the full date. "Edited", a failed send and the encryption shield come after the text and
  open their details, as before. A pinned message has a small pin.
- **Replies** show the quoted message behind a thin line in the colour of whoever wrote it; tap it
  to go to that message. Link cards, reactions and a thread's summary sit under the text, on the
  left.
- **Pictures and videos** are up to 360 dp wide, with rounded corners and no time drawn over them.
  Voice messages, files and polls sit on a card with a thin border, as on the desktop. Your own
  pictures that are still sending show their progress and a retry button, as before.
- **Room changes** are small grey lines with a small avatar, in line with the text, and a run of
  them still folds into "N room changes". The date sits between two thin lines. The "New" line
  is a line in the accent colour with a small "NEW" at its end.
- **What stays.** Swipe right to reply, long-press for the actions, selecting several messages and
  TalkBack work as before. Read receipts stay at the right edge under the message: a column of
  their own, as on the desktop, would take a quarter of a phone's width from every message.

#### Spaces down the side

- **The rail.** The home screen is the desktop's: your account at the top (tap for the settings,
  swipe for another account), then Home, your top-level spaces, and "+" to create a space or join
  one with an invite link. The open space is a rounded square with a long marker beside it. Home
  has your direct messages and the rooms that are in no space; a subspace's rooms are listed with
  its parent's.
- **The channels** of the space you pick are beside the rail, in the desktop's categories:
  Invites, Favourites, People (your direct messages), Text channels, Voice channels and Low
  priority. Tap a category's title to fold it; a folded category with something new in it shows a
  dot. Each space remembers which categories you folded while the app runs. Tap a channel to open
  it; Back brings you to the same place in the list, and Back from a space goes to Home.
- **The bar over the channels** has the space's name: tap it for the space's own screen, with its
  settings, its invite link and the channels you have not joined yet. Search and the filter chips
  are there as before, and *Start a chat* is on Home.
- **What is new at a glance.** Each space's icon has a badge with the number of notifications in
  its rooms, red when someone mentioned or invited you, and a short marker at the rail's edge.
  Unread channels are brighter and bolder, with a marker at the list's edge; mentions show an "@"
  and their number. Badges are counted as on the desktop: a muted room adds nothing, a room its
  notifications, an invite one, and a low-priority room's new messages without notifications
  nothing. They come from the room list the app already keeps, so nothing more is synced.
- **Switching spaces** never shows the previous space's rooms, not even for a frame: until the new
  space's list arrives, its rooms are taken at once from the list of all your rooms the app
  already has.
- **Its colours.** In Midnight and Dark the rail is the darkest surface, a step under the channel
  list, with a thin line between them; in Light it is the desktop's light grey.
- **Settings → Home layout**, next to Message layout, chooses between Lattice (the default) and
  Classic, Element's single list of chats with spaces in their own tab.
- **Voice channels are on by default**, as on the desktop: call rooms have their own category,
  with a speaker and the people in their call (who is speaking, muted or sharing their screen),
  one tap joins, and their calls ring nobody. They are in both home layouts and on a space's
  screen, with *New voice channel* in a space's menu. Labs → *Voice channels* still turns them
  off; then call rooms are listed with the text channels.

#### Push to talk, voice activity and noise suppression

- **Where.** Settings → Calls → *Voice*, and the call's Preferences sheet, offer *Voice activity*
  (the default) or *Push to talk*, as on the desktop. The settings are kept in one place: a change
  on the settings page shows in the call's sheet and applies at once to a call that is on.
- **Voice activity.** Your voice is sent only while you speak: below the threshold the call sends
  digital silence, so the room's noise is not heard, and the ring around your tile, for you and
  for everyone, follows what is actually sent. The microphone opens within 2 ms when you reach the
  threshold, stays open 220 ms after the last loud moment and fades out over 40 ms, the same
  numbers as the desktop's. The threshold sits 14 dB above the noise around you, by itself, or is
  set by hand on a meter that shows your level live, turns green while you are heard and marks the
  threshold with a line.
- **Push to talk.** The call screen has a wide *Talk* button above the control bar (beside it
  with the phone sideways): your voice goes out while you hold it and for the release delay after
  (200 ms by default, 0 to 1000 ms). A volume key (*None* by default, or *Volume up* or *Volume
  down*) does the same, only while the call screen is in front and not in picture in picture;
  everywhere else the volume keys change the volume as usual. Muted or deafened, holding sends
  nothing, and the button says so. Two short sounds, the desktop's rising and falling glides, say
  when the microphone opens and closes; they can be turned off.
- **The level meter** in Settings → Calls → *Voice* opens the microphone only while that page is
  shown, and only if Lattice may use it; otherwise the page offers to ask. During a call it shows
  the call's own microphone.
- **Noise suppression**: *Standard* (the default) is the phone's own noise suppression for calls,
  as the desktop's Standard is the browser's, or *Off*; some phones keep their own on even then.
  The desktop's *Strong* (RNNoise) is not offered on the phone: it would add about 3.5 MB to the
  app and its cost to every call, and phones already run their own suppression on call audio.
  Echo cancellation and automatic gain control can be turned off in the call's Developer options.

#### Several screens from one person

- **A tile each.** When someone on the desktop shares two or three screens or windows at once, each
  has a tile of its own, "Ada: screen 1", "Ada: screen 2". Before, the phone showed only one of
  them. Someone sharing a single screen looks exactly as before. In a small tile the person's name
  is shortened rather than the number ("Ada Mo…: screen 2").
- **Watched on its own.** *Watch stream*, *Stop watching*, the eye with its count, the list of who
  is watching and the volume all belong to one screen: you can watch Ada's game and leave her
  second monitor paused. A screen you do not watch is paused on the call's server, its picture and
  its sound, from before it starts; her other screens are not affected.
- **When a screen is watched by itself**: the same rules as for one, applied to each, with *Watch
  streams automatically* on, in a call with one other person, and when the same screen comes back
  within a minute after you watched it. That minute follows the screen's number: if Ada's screen 2
  stops and starts again, your choice for it is kept; a screen 3 you have never seen starts
  paused.
- **Stopping one screen** leaves the others as they are. A screen you stop watching leaves full
  screen and closes its volume sheet; the others' stay open.
- **Volume.** Each screen's sound has its own volume, kept on the phone; the first screen keeps the
  volume you had set for that person's screen.
- **Who is watching** is counted per screen, the same as on the desktop. Lattice from the previous
  version, which shows one screen per person, is counted for the screen it shows (the person's
  first running screen); Element and Element X, which say nothing, receive everything and are
  counted for every screen, marked *Older app*.
- **Up to three screens per person**, as many as the desktop sends. A fourth screen, or a second
  one under a number already shown, is ignored as on the desktop: no tile, no sound, nothing
  received for it, until the first one ends. The phone itself still shares one screen.
- **Voice channels** show someone as sharing when any of their screens runs, a second or third
  alone included.

#### Shorts and full screen

- **YouTube's full screen button works.** In a YouTube or Vimeo video playing in the app, the
  player's own full screen button now shows the video over the whole screen; Back, or the button
  again, puts the mini player back as it was. Before, the button did nothing.
- **A full screen button on every video card**, in the top right corner of its picture, plays the
  video over the whole screen at once.
- **Shorts fit the phone.** A Short's card is only as wide as its upright frame, its title wrapping
  above it, instead of a wide card with an empty band beside the clip; on a small phone the frame
  is lower (at most 45 % of the screen's height, 340 dp on most phones).
- **The upright mini player.** A Short plays upright in the mini player, the wide window turned on
  its side but at least as wide as its bar needs for its three buttons: about 152 × 270 dp, with
  its bar under it. It stays clear of the message field and the top bar, and is made lower when
  the keyboard leaves too little room.

#### Checks and limitations

- **Not tested on a phone.** No phone, tablet or emulator was used for any of this, and nothing was
  tried against a real server from the app. To be tried on real devices: the message layout in a
  long room (how scrolling feels, the time on a press, swipe to reply and selecting messages,
  TalkBack reading a group); the rail and the channel list under a thumb (a long list of spaces,
  the account swipe, the insets with a notch or a gesture bar, switching layout with a real
  account); push to talk with a real volume key and the Talk button under a thumb, the phone's own
  noise suppression, echo cancellation and gain control (which differ by maker), the meter against
  a real microphone, the loudness of the two sounds and the speaking ring as others see it; a
  desktop sharing two or three screens to a phone in a real call, how much data a paused second
  screen saves, and the counts of each screen agreeing on both; YouTube's player in the web view
  in full screen. What was checked:
  - *The message layout:* 12 tests of the desktop's grouping rules, two of them ported from the
    desktop's own (three messages from Ada, Ada and Ben give "starts, goes on, starts"; a thread's
    first message ends the group only where its summary shows); the others cover exactly five
    minutes and one millisecond more, removed messages, which kinds count as one, room changes, a
    new name or avatar starting a group and a profile still loading not starting one, the date and
    "New" lines, collapsed runs and the start of the room, and items copied only when their group
    changes. The timeline's real pipeline (a group going on across the "New" line and stopping at
    a date; Element's bubbles keeping their own grouping), the timeline following the setting, the
    settings screen and the stored choice. Paparazzi pictures of one made-up conversation in
    Bubbles and in Lattice, in Midnight, Dark and Light, and of the setting, looked at.
  - *The rail:* the rail's presenter (the layouts, the top-level spaces and their badges, choosing
    a space and Home, a space that goes away, folding per space, switching layout while running),
    the badges (8), the categories (6), the room list beside the rail (its rooms in categories with
    a voice channel, nothing listed before the rail knows its rooms, no row of the previous space
    in any state after a switch, Classic unchanged) and the setting. Paparazzi pictures of Home
    and of a space with its categories, a voice channel with two people in it and a folded
    category with news, in Light, Midnight and Dark, looked at.
  - *Voice:* the voice gate against the desktop's numbers (12: the attack, the 220 ms hold and 40
    ms fade frame by frame, the automatic threshold for a -60 dB room and its limits, digital
    silence, push to talk), push to talk's states (9), the settings, the store, the volume keys,
    the call screen, the Talk button and the settings sheet, the controller (settings applied to a
    running call, sounds only on a real change, the own tile's speaking ring following the gate),
    and in the app the settings bridge (a change reaching the call, the meter read only while
    shown, nothing with native calls off), the Voice page and its row in Settings. The two sounds
    are checked against their hashes. Paparazzi pictures of the Talk button in its four states, the
    call screen in push to talk upright and sideways, the voice settings, the meter, and the
    Settings → Calls → *Voice* page, looked at.
  - *Several screens:* 51 new tests in the call library (the message with its new list of screens,
    what an older app is told, reading the new and the old form, screen numbers 1 to 16 only, the
    32-entry cap, junk and duplicates; watching one screen of two, one ending while the other
    runs, the minute per screen number, a sharer leaving, a call with one other person; who is
    watching each screen from this version, the previous one and silent older apps; each screen's
    sound and volume; the call screen with two screens from one person) and 19 in the call core
    (telling a second and third screen from the first, their tiles and order, the second ending
    without the first, and what is ignored as on the desktop: `screen:4` and `screen:12`, two
    tracks numbered 2, a second unnamed share and its sound). The message was checked field by
    field against the desktop's, so both count the same viewers for each screen. Paparazzi
    pictures of Ada sharing two screens, both watched, one watched, and paged in the spotlight
    ("1 of 2"), looked at, which found and fixed one thing: in a small tile the name was cut off
    before the screen's number.
  - *Shorts and full screen:* the mini player's tests (a video started over the whole screen, a
    Short upright and others not, the upright window's size, as wide as its bar and lowered to
    fit; the page's full screen shown and ended from either side, and the window put back as it
    was) and the messages module's (the card's full screen button, the Short's frame on a small
    phone). The card and the mini player drawn with Paparazzi before and after, dark and light,
    and looked at.
  - *The whole release, on the final code:* the unit tests of every module changed since
    26.11.1-lattice.23 (the messages 787 with 1 skipped, the settings 305, home 202, spaces 109,
    the design system 80, the call 34, the mini player 18 and its API 9, preferences 15, Compound
    13), Lattice's render tests through Paparazzi (307 pictures), the call library's (311 for its
    screens, 558 for the rest), both projects' Konsist rules (50 and 49), ktlint and detekt on
    those modules and the UI tests, and the F-Droid build compiles. Nothing failed.
  - No screenshot golden was recorded again (their files need git-lfs), and the pictures above are
    not committed.
- Known limitations: some of the desktop's room list is not on Android yet: its own sections,
  dragging spaces, sections or rooms to reorder them (Element X cannot read those settings), the
  People section inside a space, and subspaces in the rail. The desktop's *Strong* noise
  suppression is not offered. Read receipts stay at the right edge rather than in a column of
  their own. The known limitations of 26.11.1-lattice.23 remain: a link pasted and sent at once
  goes without a card of its own; with the phone sideways in split screen the call's bar can
  overlap the lowest names; a space's welcome screen cannot be set up and its invite links cannot
  be listed or revoked on Android; replies, edits and messages in threads are sent without link
  previews; a card's video plays in the mini player or over the whole screen, not in the card; and
  a role is moved with up and down buttons, not dragged.

## 1.12.36-lattice.23

### Highlights

- New · **Watch streams when you choose to.** A screen share in a call now shows who is streaming and a *Watch stream* button, and nothing of it is downloaded until you press it; with one other person in the call it shows at once, and *Watch streams automatically* in the call's Preferences brings the old way back.
- New · **See who is watching.** An eye and a count in the corner of every stream, and beside the share button while you share, show by name who watches, people on older apps (which receive every stream) included and marked as such.
- New · **Share single apps' sound on Windows.** *Chosen sources* in the share's sound now lists the apps with open windows, and only the sound of those you tick is sent, with the app of the shared window first and ticked by default, so sharing a game or a video sends just its sound.
- Improved · **Lattice Midnight, the new default.** If you used Lattice Dark or never chose a theme you now have Midnight, near-black like Discord's darkest theme: the chat and the room list one surface, the rail a shade darker, and the message box, your profile card and menus a quiet step lighter.
- New · **Lattice Dark, in steps.** For a window in layers, the theme now called Lattice Dark has the rail darkest, the room list a visible step brighter and the chat between them; pick it in Settings → Appearance, next to Lattice Midnight and Lattice Light.
- Improved · **Rooms answer the click at once.** The room list's highlight moves and the new room's name and picture replace the room you left in the click's own frame, about 25 ms after it instead of 180 to 200 ms, and the messages follow sooner than before.
- Fixed · **Nothing jumps as a room fills in.** Voice messages show their full-size player while the file loads, reply quotes hold their height until the quoted message is in, and link cards sent with a message are drawn with it, so the messages below them stay where they are.
- Improved · **Quieter link cards, Shorts upright.** A link's card has a thin line all round instead of a bright bar down its side, a YouTube Short stands in a tall 9:16 frame, and links that only got an empty TikTok or Instagram card show just the link.

### Details

Based on Element Web 1.12.36 and Element Call 0.29.0, as 1.12.36-lattice.22; the call is
Lattice's package of it, 0.29.0-intercom.4. Installs up to 1.12.36-intercom.20 get it through
its bridge, `v1.12.36-intercom.23`, as they got .22
([how](https://github.com/c4g7-dev/Lattice/blob/v1.12.36-lattice.23/docs/UPDATES.md#the-version-label)).

**Still to be tried on real devices:** an app's sound shared from a Windows PC (it could only be
tested against made-up processes here), and watching in a call with a phone and a computer
together (the counts on both sides, and an older app marked as one). The list is at the end of
these notes.

#### Screen share: watching when you choose

- **A share waits for you.** Someone else's screen share shows their picture on the tile's
  background, "… is streaming" with their name in the middle, and a **Watch stream** button.
  Nothing of it is received until you press it: no picture, no sound, and no volume, full screen
  or pop-out for it. Watch stream shows the screen within a third of a second; **Stop watching**
  (in the share's hover bar, the eye with a line through it) gives the bandwidth back at once.
- **What not watching saves.** A share you do not watch is not subscribed to at all, and when
  nobody watches, the sharer's computer stops sending it to the server too. Measured with a 1080p
  share: about 1 Mbit/s less for each viewer who does not watch it at a medium-sized tile (more for
  a big one), and nothing at all sent by the sharer while nobody watches, as long as nobody in the
  call is on an older app, which takes every stream.
- **When a share is watched by itself.** With **Watch streams automatically** on (the call's
  Settings → Preferences, off by default, kept on the device); in a call of two, whatever the
  setting; and when the same person starts sharing again within a minute of a share you were
  watching. Stop watching is remembered over that minute too: a share you stopped does not come
  back by itself. Leaving full screen, the spotlight or a pop-out does not stop watching.
- **Who is watching.** An eye and a count sit in the corner of every stream that someone watches,
  and on your own share always, 0 included, and beside the share button while you share. Pointing
  at it lists the names under *Watching*, "You" first. The count includes you when you watch,
  never the sharer, and each person once however many devices they have in the call.
- **How it is told.** Each device tells the call's other devices which shares it watches, in an
  end-to-end encrypted to-device message (`io.intercom.watching`) sent only to the devices in the
  call: nothing goes into the room, and people in the room but not in the call learn nothing.
  Lattice for Android does the same, so the counts agree across both.
- **Older apps.** A device that has said nothing ten seconds after it was seen is taken for an
  older app (Lattice before this version, Element, Element X): it receives every share, so it is
  counted, with "Older app: sees every stream" under its name.

Checked: Element Call's unit tests (1,897 then, 7 skipped, in 180 files), with new tests of the
message (what is written, 17 kinds of broken envelope dropped, bad entries skipped, duplicates, the
32-entry cap, fields that try to name another sender), the watching rules (Watch stream, Stop
watching, the setting turned on and off, a call of two, a late join, a share started again within
and after the minute, the sharer leaving), the count (people once, you, the sharer's own devices
left out, older apps after 10 s, messages before the membership, members that leave and come back,
a device that names another's), the sending (nothing before the join, everyone at the join even
when empty, newcomers together, quick changes as one, a failed send) and the receiving
(unencrypted, junk, one user speaking for another); the SDK's subscription (joined without
subscribing everything, everything but the share subscribed on publish, connect and reconnect),
the share's view model and the tiles. In headless Chromium, a call of four: the share neither
asked for nor drawn until Watch stream, the count following what the others say, Stop watching.
Against a real LiveKit server (1.13.11) through the SDK: an unwatched share is not subscribed and
costs a viewer nothing, the sharer sends nothing for it while nobody watches, and Watch stream
shows it in 0.27 s. In Element Web, the widget driver's tests (45) of the new message type the
call may send and receive.

#### Screen share: single apps' sound on Windows

- **Which apps.** *Chosen sources* under *Share audio* lists every app with a window, with its
  icon and window title, Lattice itself left out, and changes as apps open and close. Tick one or
  several: only their sound is sent, never the call's or the other apps'. An app's sound includes
  that of the programs it starts, as for a browser's tabs or a game started from its launcher.
  Windows 10 version 2004 or later is needed; on older versions the dialog says so, and System
  audio and the input devices are still offered.
- **App of the shared window** comes first and is ticked by default. It follows the share: change
  the window in Edit stream and the sound changes with it. While a whole screen is shared it has
  nothing to give, and its row says so; the other apps go on.
- **Several apps.** Each ticked app is captured on its own and mixed with the other sources in
  stereo, each with its own volume and mute, as the outputs and input devices already are. An app
  that closes is left out and marked; the others go on. All of it can be changed in Edit stream
  while you share.
- **Safety.** Only the call built into the app can ask for an app's sound, only while you share,
  and only for an app it names from the list: the desktop app finds the process itself every time
  and never takes one from the page.
- **The installer** carries one new part for this, koffi (a small, widely used library to call
  Windows, MIT), and only its Windows binaries; the Linux build leaves it out.

Checked: Element Call's unit tests (1,820 then, 7 skipped, in 177 files), with the app choices,
the host's app list and arming (what is trusted from it, an older desktop app without them), the
capture of one app (armed then captured, one capture at a time with System audio, refusals, the
share ending first), the mix with app sources (several at once, the shared window's app during a
screen share and on a change of window, closing), Edit stream's follow-up on a change of source,
and the dialog on Windows (the list, the shared window's app ticked first, an older Windows, an
older desktop app). The desktop app's tests (729 then, 2 skipped, in 42 files), with the process
lookup against a made-up machine (the app of a window, launchers, Store apps, process ids reused,
the app's own processes), the grant's device id, the arming and its refusals, and the channel to
the call. The Windows installer was built as for a release and holds koffi's Windows binary only;
the Linux build holds none of koffi. Not testable here: the capture itself on a Windows PC, and
whether Windows 10 gives an app's sound to Chromium (which itself uses it only from Windows 11).

#### Lattice Midnight and Lattice Dark

- **Who gets what.** If you used Lattice Dark or never chose a theme, you now have Lattice
  Midnight. The theme called Lattice Dark from this version on is the new stepped one; choose it
  in Settings → Appearance → Theme. Lattice Light and Element's own themes look as they did.
- **Lattice Midnight.** The chat and the room list are `#070708`, the rail `#040405`, thin lines
  `#1d1d21` between them. The message box, your profile card at the foot of the room list and the
  room search are a step up (`#131316`), menus and the suggestions over the message box one more
  (`#141417`), link cards and code a quiet step under the message box (`#0d0d10`). The open room
  and the open settings tab are `#222227`.
- **Lattice Dark.** The rail is `#060608`, the room list `#141417`, the chat `#0a0a0c`. On the room
  list, a room pointed at and the filter chips are a step brighter (`#1b1b1f`) and your profile
  card and the search sit a step darker (`#0e0e11`); on the chat the message box and link cards are
  `#121215`, menus `#1d1d22`, the open room `#232328`.
- **Calls follow.** A call takes the greys of the theme you use, Midnight's near-black or Lattice
  Dark's, with the tiles a step up, and changes with the theme while it is open.
- **Match system theme** now picks Lattice's themes, not Element's: Lattice Midnight (or Lattice
  Dark, if that is the dark theme you chose) when your system is dark, Lattice Light when it is
  light. A system that asks for more contrast in light mode still gets the high-contrast theme.
- **The theme picker** lists Lattice's themes first, Midnight leading, then Element's, and draws
  Lattice Midnight and Lattice Dark dark, as they are; they were drawn light before.
- **The bars at the foot are one line.** The card with your name and the message box are as high
  as each other (52 px at the default text size, growing with it) and as far from the window's
  bottom (8 px); the message box was 57 px high and 20 px up, so neither their tops nor their
  bottoms met. The message box grows upwards from that line, and during a call the call's strip
  sits on top of the card while the row with your name stays level with the message box.
- **The thin lines** between surfaces take the theme's own colour; they were the same grey before,
  whatever the theme said. **No more grey flash at start:** the window opens in near-black instead
  of the blue-grey of the very first theme.
- **Readability.** Every text colour has a contrast of at least 4.5:1 on every surface of both
  themes (the lowest, secondary text on the selected grey, 4.8:1).

Checked: in the real web app, in Playwright against a made-up homeserver with made-up people,
every surface measured in both themes: Midnight's rail `#040405`, room list and header `#070708`,
search, user panel and message box `#131316`, link card, code block and inline code `#0d0d10`,
hairline `#1d1d21`; Lattice Dark's rail `#060608`, room list `#141417`, header `#0a0a0c`, search
and user panel `#0e0e11`, message box, link card and code `#121215`, hairline `#202025`; Lattice
Light as before. With Match system theme on and a dark system, Midnight, or Lattice Dark when that
was chosen. The bars at the foot level in both, at rest and during a call, at three text sizes and
in the compact layout (8 browser tests, which all fail against the old style sheets). The call,
in Element Call's browser tests with its style sheets: canvas and tiles `#070708`/`#131316` in
Midnight and `#0a0a0c`/`#121215` in Dark. The tests of the theme, the picker, the theme watcher,
the quick theme switcher and role colours (219 in 12 files), with new ones for the names, Match
system theme and the picker's order; the link card and user panel views (55); the call's theme
hook (9).

#### Switching rooms

- **The click's own frame.** A click in the room list answers in its own frame: the highlight
  moves, and the new room's header (its picture and name, where the room's own header puts them)
  covers the room you left, over an empty timeline. The room takes longer to draw, so it is drawn
  just after that frame is painted, and it replaces the cover in a single frame without the header
  moving. When drawing takes longer than a quarter of a second (a slow computer), a faint outline
  of a few messages comes up under the header. Rooms asked for faster than they can be drawn (an
  arrow key held down) move the cover along, and only the last of them is drawn.
- **Newest messages first.** A room opened at its newest messages draws the last 12 of them first
  (more if they leave the top of the view empty), and the older ones it already has above them
  once that frame is painted, while the view stays at the bottom. Older messages are asked from
  the server only after that. A room opened at a given message (a link, a search result, *Jump to
  first unread*) still draws everything at once.
- **A short fade.** The messages of the new room fade in over 120 ms from 40 % opacity. It adds no
  wait, and it is off when the system asks for reduced motion.
- **Voice messages** are drawn as they will look while the file downloads: the play button (not
  yet usable), the waveform the sender's app put in the message and its length, all at their final
  size. Before, a small spinner came first and the bigger player then pushed the messages below
  it down.
- **Reply quotes.** The quoted message is looked up in what the room already has when the reply is
  first drawn, so most quotes are there in the same frame. A quote that has to be fetched holds the
  height of a one-line quote, in the classic timeline as well, with a skeleton instead of a
  spinner.
- **Link cards** that came in the message itself (as Lattice sends them) are in the message's first
  frame. Cards for links whose message has none (sent by other apps) are still fetched from the
  server the first time and come in under the message a moment later; once fetched they are drawn
  at once.

A room switch in the web app, in Chromium, against a made-up server: nine rooms with pictures,
voice messages, replies, threads, link cards and an encrypted room, each opened once for the first
time and twice more. Times are from the click, medians, on a fast desktop processor (CPU ×1) and
slowed down four times (CPU ×4); each cell is first visit / visited before.

| | Before | After |
|---|---|---|
| Click → highlight in the room list | 15 / 14 ms | 27 / 22 ms |
| Click → the room you left gone, the new room's header in place | 181 / 207 ms | 27 / 22 ms |
| Click → messages | 181 / 207 ms | 167 / 144 ms |
| Click → highlight, CPU ×4 | 47 / 54 ms | 103 / 113 ms |
| Click → the room you left gone and the header, CPU ×4 | 881 / 1065 ms | 103 / 113 ms |
| Click → messages, CPU ×4 | 881 / 1065 ms | 697 / 790 ms |
| Frames painted with the room you left after the click | 1 per switch | none |
| Messages in view moving once drawn | 5 frames, 1139 px / 7 frames, 334 px | 2 frames, 972 px (link cards fetched from the server) / none |
| Dropped frames per switch, from the click to 2 s after (median) | 13 / 12 | 12 / 9 |
| The same at CPU ×4 | 73 / 78 | 74 / 66 |
| Longest task, CPU ×1 / CPU ×4 | 241 / 1419 ms | 140 / 881 ms |

Chromium's layout shift API counts one shift per switch now, as the older messages are put in
above the view while it stays at its bottom; no painted frame shows anything moving there (checked
frame by frame and on film). Checked besides: unit tests of the cover (the room's header at once,
following a held key, gone as the room is drawn, none for the room already shown, gone when
another page is asked for), of drawing the room after the paint and only the last of rooms asked
for quickly, of the newest messages first and older ones asked for only after, of the voice
message's player while it downloads, of reply quotes drawn at once and the skeleton's height, of
link cards sent with the message in the first frame, and of thread summaries.

#### Link cards

- **The card.** A link's card no longer has a bright bar down its left side. It sits on the theme's
  card surface with a thin line all round and rounded corners: the site's name small and grey, the
  title as a link, the description in grey, the picture below. A bar shows only when the preview
  carries the site's own colour; the homeserver never passes one on, so that is only for previews
  bundled in some messages. Themes without Lattice's card colours fall back to Compound's.
- **Videos.** Video cards leave out the video's description, as Discord does, and the provider's
  badge on the thumbnail is gone; the site's name is already above it. Before it plays, a video
  shows its picture and one play button, nothing else. A YouTube video that has played to its end
  shows its picture and play button again, instead of YouTube's end screen.
- **Shorts.** Any `youtube.com/shorts/…` link gets an upright 9:16 frame, 340 px high, at the
  card's start; YouTube's 4:3 picture of a Short is cut to its upright middle. The mini player is
  still 16:9, so a Short plays there with bars at its sides.
- **Empty cards hidden.** TikTok gives a server that asks for any of its links a generic page, so
  the homeserver's preview was "TikTok - Make Your Day" and nothing else, and no server setting can
  do better; Instagram gives "Instagram" and its logo for posts behind its login. A card with no
  description, no video, no large picture and a title that is just the site's name, alone or with
  a slogan of up to six words, is now left out, and the link shows alone. A page's own title next
  to the site's name is longer, and stays. A site's name that only repeats the title is shown once.
- **Privacy is unchanged.** Nothing is loaded from YouTube, Vimeo or TikTok before you press play;
  YouTube still plays from youtube-nocookie.com. To know when a video ends, its player is asked for
  its events, and only messages from that player's own frame and address are read.

Checked: the embeds' and link cards' tests (269 in 12 files), with fixtures made from what Synapse
1.166's own parser makes of TikTok's and Instagram's pages: TikTok's short and full links and
Instagram's login page give no card; a public Instagram post, a news article and a site with only
a picture keep theirs; the generic rule's titles and hosts, the Short's frame, YouTube's end
messages (and those from another frame or address, ignored). The card's view in the shared
components (14): no bar, a bar in a site's colour, one play button with nothing loaded before
play, the upright frame. The cards before and after, dark and light, were looked at.

#### Fixed along the way

- **No room name over the settings.** Opening the settings showed the room's name and picture
  above them for a moment: the room header's transition faded its visibility for 0.2 s after the
  settings went over the app. While the settings are open the app under them has no transitions
  (the floating call window keeps its own); checked in headless Chromium, the header is hidden two
  frames after opening and the floating window stays visible.
- **Snappier everywhere.** A style rule for the settings made the app restyle itself each time
  anything appeared on screen; the settings now mark the page instead, which saves up to about
  80 ms per change on a slow computer.

#### The whole release

Checked on the final code of both forks: Element Web's unit tests (9,599, 23 skipped, in 890
files) and browser tests (13, 12 skipped), the desktop app's (729, 2 skipped, in 42 files) and the
shared components' (1,414, 6 skipped, in 151 files); Element Call's unit tests (1,929, 7 skipped,
in 181 files) and browser tests (47 in 7 files); the type checks of the web app, the desktop app,
the shared components and Element Call, knip, oxlint and oxfmt (in Element Web on what changed
since .22), Stylelint, and Element Call's translations. The full run found two things the branches
had left behind, both fixed: a test that expected a link card whose title is only the site's name,
which the cards' new rule leaves out (the test now gives the page a title of its own); and the
rule that keeps koffi to the Windows installer, which as it was written made both builds take in
the whole of the desktop app's folder, its sources and earlier builds included (the Windows
installer came to 505 MB); it now sits with the installer's other exclusions. The Windows
installer and the Linux build were then made again as for a release and looked into: they hold
only the app, as .22's did (175 and 190 MB), koffi's Windows binaries are in the installer, and
nothing of koffi is in the Linux build.

Not checked: the desktop app was not started (the Windows installer and the Linux build were
made only to look inside them). To be tried on real devices, in the installed app:

- **An app's sound on Windows**, on a real PC with Windows 11 and with Windows 10 (2004 or later):
  a game or a video shared with the app of its window, two apps at once, an app closed while
  shared, a change of window in Edit stream.
- **Watching with a phone and a computer in one call**, through real homeservers: the share
  waiting for Watch stream on each, the counts and names agreeing on both sides, and Element X or
  an older Lattice in the call counted and marked as an older app.
- That YouTube's player answers inside the packaged app at the end of a video (if it does not, the
  end screen simply stays as before), and a room switch on a slow computer.

## Android 26.11.1-lattice.23

### Highlights

- New · **Watch streams when you choose to.** Someone else's screen share in a call now shows their picture and a *Watch stream* button, and nothing of it reaches your phone until you press it; with one other person in the call it shows at once, and *Watch streams automatically* in the call's Preferences brings the old way back.
- New · **See who is watching.** An eye and a number on every stream someone watches, and in the "You're sharing your screen" banner while you share, open the list of who watches with a tap, people on older apps (which receive every stream) included, counted the same as on the desktop.
- New · **Two dark styles, Midnight and Dark.** In Settings → *Dark style*, Midnight, the new default, is near-black as the desktop's Lattice Midnight, and Dark has the chat list a step brighter than the chat as the desktop's Lattice Dark, the call screen included.
- New · **Roles made on the phone.** A space's settings, and those of a room in no space, have a *Roles* screen to create, rename, recolour, reorder and delete roles and to give them to members, writing the same events as the desktop, so a change made on one shows on the other.
- New · **Roles on a member's profile.** When you may give roles, a member's profile has a checkbox for each role, ticked at once and dimmed until the homeserver has it, and the names' colours and the member list's groups follow straight away.
- Improved · **Quieter link cards.** A link's card has a thin line all round on a darker surface instead of a bright bar down its side, as on the desktop.
- Improved · **YouTube Shorts stand upright.** A Short's card shows it in a tall 9:16 frame instead of a wide box with the clip in a thin strip down its middle.
- Fixed · **No empty TikTok cards.** Links that only got a card reading "TikTok - Make Your Day" (or Instagram's "Instagram" for posts behind its login) show just the link, on your messages and others'.

### Details

`android-v26.11.1-lattice.23`, based on Element X Android 26.11.1, version code 2026110143. Call
library 0.1.2-intercom.13, RTC core 0.5.0-intercom.5 (26.11.1-lattice.22 had the call library
0.1.2-intercom.12). Installs up to 26.11.1-intercom.20 get it through its bridge,
`android-v26.11.1-intercom.23`, as they got .22.

**Not tried on a phone yet:** watching between a phone and a computer, or two phones, in one call
(the counts on each, the data saved), and roles written to a real homeserver and seen on the
desktop. The list is at the end of these notes.

#### Watching streams

- **A share waits for you.** Someone else's screen share in a call shows their profile picture,
  "… is streaming" with their name, and a **Watch stream** button. Nothing of it reaches your phone
  until you press it: the share is set to paused on the call's server before it starts, so no
  picture and no sound of it are sent to you while you decide, and it starts at once when you press
  Watch stream. Stop watching gives the data back at once.
- **When a share is watched by itself.** With **Watch streams automatically** on (the call's
  Preferences sheet, off by default, kept on the phone); in a call with one other person, whatever
  the setting; and when the same person shares again within a minute of a share you were watching.
  Stop watching is remembered over that minute too, so a share you stopped does not come back by
  itself.
- **Stop watching** is on the stream's tile (the eye with a line through it, with its words on the
  large tile), in full screen while the controls show, and in the menu a long press on the stream
  opens. Leaving full screen, the large tile or picture in picture does not stop watching; a stream
  you stop watching leaves full screen, since there is nothing left to show.
- **A stream you do not watch** has no volume and no full screen. Picture in picture and the small
  call window show the sharer's profile picture for it rather than an empty frame.
- **Who is watching.** An eye and a number sit in the corner of every stream someone watches, and
  your own share's count is in the "You're sharing your screen" banner, 0 included. A tap opens the
  list: *Watching*, you first, then the names in alphabetical order. The count includes you when
  you watch, never the sharer, and each person once however many devices they have in the call.
- **How it is told.** Each device tells the call's other devices which streams it watches, in an
  end-to-end encrypted message sent directly to those devices: nothing goes into the room, and
  people in the room but not in the call learn nothing. The desktop app does the same, with the
  same message, so the counts agree across both.
- **Older apps.** A device that has said nothing ten seconds after it joined is taken for an older
  app (Lattice before this version, Element, Element X): it receives every stream, so it is
  counted, with "Older app: sees every stream" under its name.

#### Midnight and Dark

- **Midnight, the default.** The chat list and the chat are one near-black surface (`#070708`), a
  little darker than before. The message box, the jump bars and fields are a step up (`#131316`);
  other people's messages, link cards and reactions are a quieter step (`#0d0d10`); your own
  messages and what is chosen are the selected grey (`#222227`); the lines between surfaces sit
  just under it (`#1d1d21`).
- **Dark, to choose.** The chat list is a step brighter (`#141417`) than the chat (`#0a0a0c`); its
  search field, filters and menus a step brighter still. In the chat, the message box, other
  people's messages and link cards are `#121215`, your own messages `#232328`, the lines `#202025`.
- **Settings → Dark style** chooses between them. Either applies whenever Lattice is dark, also
  when it follows the phone's setting. The values are those of the desktop's two dark themes.
- **The call** sits on the chat's colour, its tiles a step up, the control bar's pill the selected
  grey, in the style chosen: `#070708`, `#131316`, `#222227` in Midnight, `#0a0a0c`, `#121215`,
  `#232328` in Dark.
- **Readability.** Every text colour keeps a contrast of at least 4.5:1 on every surface of both
  styles (the lowest, secondary text on the selected grey, 4.8:1), and greyed-out text at least
  3:1. Only the dark theme changes; the light theme looks as it did.

#### Roles

- **The Roles screen**, in a space's settings and in the settings of a room that belongs to no
  space and is not a direct chat (where the desktop has its Roles tab), for those whose power level
  lets them send roles: the roles in rank order, each with its colour, its name, whether it is
  displayed separately, and how many members have it (not counting those who left or were
  banned). Up and down buttons move a role; moves made in a row are sent as one change, 400 ms
  after the last, as on the desktop. If the order cannot be sent, the list goes back and says so.
- **The role editor:** a name of 1 to 32 characters, one of the desktop's 12 colours, a colour of
  your own as `#rrggbb`, or none, and *Display separately*. A new role is added at the lowest rank
  and stays open, so you can give it to members straight away. Deleting asks first and says how
  many members have the role; a role deleted on another device closes its editor.
- **Members of a role:** who has it, a button to take it from each, and *Add members*, which
  searches the joined members who do not have it yet. Members it could not be given to stay
  selected, to try again.
- **A member's profile** has a *Roles* section with a checkbox for each role of the room or its
  space, when you may give roles. A tick shows at once, dimmed until the homeserver has it, and is
  sent to the room that holds the roles; if it cannot be sent, it goes back.
- **At once.** After a change on the phone, the names' colours in the timeline, the groups in the
  member list and the roles on profiles follow straight away, without waiting for the next sync.
- **The same events and rules as the desktop:** `io.lattice.roles` (state key `""`) and
  `io.lattice.member_roles` (state key `_` and the user ID). The current content is read just
  before each write, and fields that neither app knows are kept. Who may do what comes from the
  power levels of the room that holds the roles: sending `io.lattice.roles` allows editing roles,
  sending `io.lattice.member_roles` giving them. Everyone else sees the roles as before, without
  the controls.

#### Link cards

- **The card** takes the style's card colour and hairline, the same as the desktop's: `#0d0d10`
  with a `#1d1d21` line in Midnight, barely raised from the chat; `#121215` with a `#202025` line
  in Dark. A bar down its side shows only when the preview carries the site's own colour; the
  homeserver never passes one on, so that is only for previews bundled in some messages.
- **Videos.** Video cards leave out the video's description, as Discord does, and the provider's
  badge on the thumbnail is gone; the site's name is already above it. A site's name that only
  repeats the title is shown once.
- **Shorts.** Any `youtube.com/shorts/…` link gets the upright frame, 340 dp high, at the card's
  start; YouTube's 4:3 picture of a Short is cut to its upright middle. The mini player is still
  16:9, so a Short plays there with bars at its sides.
- **Empty cards hidden,** with the same rule as the desktop's: a preview with no description, no
  video, no large picture and a title that is just the site's name, alone or with a slogan of up to
  six words, is left out, and such a preview is not bundled in the messages you send either.
  Nothing is loaded from YouTube, Vimeo or TikTok before you press play.

#### Checks and limitations

- **Not tested on a phone.** No phone, tablet or emulator was used for any of this, and nothing was
  tried against a real server from the app. To be tried on real devices: watching in a call with
  two phones, and with a phone and the desktop (the counts and names agreeing on both sides, an
  older app marked as one, how much data not watching saves, and whether any of a share arrives in
  the moment before it is paused); roles written to a real homeserver, the power levels of a real
  space, and a role changed on the desktop showing on the phone and the other way round; real
  Shorts and the web view that plays them; both dark styles on a real screen. What was checked:
  - *Watching:* 88 new unit tests of the message (its exact encoding, the version, the room, the
    ids, the 32-share cap, junk, invalid entries, unencrypted messages, a sender speaking for
    someone else's device), the watching rules (Watch stream, Stop watching, the setting turned on
    during a call, a call with one other person, a share restarting within and after the minute, a
    sharer leaving, a late join), the count (each person once, older apps after ten seconds, the
    sharer left out, someone leaving and coming back within 30 seconds, a message before its
    sender's membership), when messages are sent, the call screen and the small call window. The
    message was checked field by field against the desktop's: the same type, fields, cap and rules
    for reading it. Paparazzi pictures of the call screen with made-up people (a share not watched
    in the spotlight and the equal grid, a watched share with three viewers, your own share's banner
    with two viewers and with none, the list of viewers, the long-press sheet, the Preferences
    switch), looked at by eye, which found and fixed two things: the sharer's picture missing from
    the spotlight on an upright phone, and the eye and count covering the words in a small tile.
  - *Midnight and Dark:* the palette's unit test (the values of both styles, the link card's colour
    and hairline, text, secondary, accent and warning at least 4.5:1 and greyed-out text 3:1 on
    every surface of both), the store (nothing stored by default, a choice kept) and the settings
    screen (Midnight until another is chosen, the choice stored and shown). Pictures of both styles
    with made-up people (the chat list, a chat with a link card, the message box, the settings, the
    call) read the values above to the pixel.
  - *Roles:* 17 tests that port the desktop's fixtures of the events one by one (unknown fields
    kept, colours lowered, invalid and duplicate entries dropped, names trimmed to 32 characters, a
    taken ID refused, order, move and delete giving the same results, member roles); 11 of the
    editor (the JSON sent and its state keys, the content read just before writing, failures
    sending nothing, the permissions, which rooms have roles of their own, a change reaching the
    timeline at once); 29 of the screens against the real editor over a fake homeserver (the Roles
    screen, the editor, Add members, the profile's section, room and space settings). Paparazzi
    pictures of each screen, looked at.
  - *Link cards:* the mini player's tests (a Short and its frame) and the messages module's link
    preview and composer tests, with fixtures made from what Synapse 1.166's own parser makes of
    TikTok's and Instagram's pages (TikTok's links and Instagram's login page give no card, bundled
    or not; a public Instagram post, a news article and a site with only a picture keep theirs).
    The cards drawn with Paparazzi before and after, dark and light, and looked at.
  - *The whole release, on the final code:* the unit tests of every module changed since
    26.11.1-lattice.22 (roles 21, room details 101, the messages 770 with 1 skipped, spaces 109,
    the settings 292, the Matrix UI 129, the Matrix API 115 and its implementation 399 with 2
    skipped, home 177, Compound 13, the design system 80, the call 30, preferences 11, profiles 18,
    the mini player 9), Lattice's render tests of these screens through Paparazzi (281), the call
    library's (289), both projects' Konsist rules (50 and 49), ktlint and detekt on those modules
    and the UI tests, and the F-Droid build compiles. The full run found what the four branches,
    merged one by one, had not: Konsist did not allow the names of two new link card previews, and
    detekt neither the dark style's two new CompositionLocals nor a pair of parentheses in a render
    test; all fixed.
  - No screenshot golden was recorded again (their files need git-lfs), and the pictures above are
    not committed.
- Known limitations: a Short plays in the mini player in a 16:9 frame, with bars at its sides. A
  role is moved with up and down buttons, not dragged. The known limitations of 26.11.1-lattice.22
  remain: a link pasted and sent at once goes without a card of its own; with the phone sideways in
  split screen the call's bar can overlap the lowest names; a space's welcome screen cannot be set
  up and its invite links cannot be listed or revoked on Android; replies, edits and messages in
  threads are sent without link previews; and a card's video plays only in the mini player.

## 1.12.36-lattice.22

### Highlights

- New · **Change what you share without stopping.** While you share, *Edit stream* beside the share button puts another window or screen into the stream, and the people watching keep watching with the sound you chose.
- New · **Sideways screens are turned upright.** A rotated monitor whose picture reached the others on its side is turned the right way before it is sent, by itself on Hyprland before 0.57 and with *Rotate* in Edit stream anywhere else.
- Fixed · **The sound of a share can be switched on Windows while you share.** *Share audio* no longer locks once a share has started: No audio and System audio switch at any time, without picking the window again.
- Fixed · **A stream with your camera on stays within the server's budget.** Your screen share, its sound and your camera now divide what the server can send, instead of each taking all of it.
- Fixed · **A message with a link shows at once.** It is in the chat the moment you press Enter and its card comes in under it, without the chat jumping or the message vanishing and coming back.
- Improved · **A darker, calmer Lattice Dark.** The rail, the room list, the chat and the call are one near-black surface, and what sits on it is one step lighter: three greys instead of seven.
- Fixed · **Lattice is called Lattice in the Linux launcher.** A launcher entry written for InterCom, and the app's own "start at login" entry, now say "Lattice" and "Chat, voice and video, built on Matrix".
- Fixed · **Exporting a chat keeps its pictures and files.** Since 1.12.36-intercom.20 an HTML export with attachments saved none of them, each replaced by "Error fetching file"; they are in it again.

### Details

Based on Element Web 1.12.36 and Element Call 0.29.0, as 1.12.36-lattice.21; the call is
Lattice's package of it, 0.29.0-intercom.3. Installs up to 1.12.36-intercom.20 get it through
its bridge, `v1.12.36-intercom.22`, as they got .21
([how](https://github.com/c4g7-dev/Lattice/blob/v1.12.36-lattice.22/docs/UPDATES.md#the-version-label)).

#### Screen share: Edit stream

- **Edit stream.** The chevron beside the share button, and the one in the user panel, is called
  *Edit stream* while you share. It shows what is shared ("Screen: DP-3", "Window: …" where the
  app can tell), **Change window or screen**, the turn of a screen, and the share's sound.
- **Changing the source.** The window or screen you pick is captured with the same quality
  settings and sent on the same stream, sized and encoded for its own resolution, and the
  server's budget is applied to it again: the people watching keep watching, the sound you chose
  stays as it was, and the stop button and the marks of a running share carry on. If the new one
  cannot be shared, the stream goes on as it was and the dialog says so; closing the picker
  changes nothing.
- **The share's sound while you share.** On Windows, *No audio* and *System audio* switch at any
  time: turning System audio on again makes a second, sound-only capture of the window or screen
  you picked, without the picker, and the call's own sound stays out of it as before; if it
  cannot be captured, the choice goes back to what is sent and the dialog says so. Elsewhere the
  sound can still be turned off, or switched to the sources you chose; where the system's sound
  only comes with a new share (macOS 15 and later, and the browser), the dialog says so in one
  sentence.
- **On Linux** the desktop app's picker never gives the system's sound, so *System audio* is no
  longer offered there: the outputs and apps are picked one by one, as before. The sources Lattice
  makes for them are now called *Lattice share: …* in the system's sound settings (*InterCom
  share: …* before); the call takes both, so a source left over from an older run still works. On
  Windows and macOS the share dialog's hint for System audio no longer talks about Linux, and
  *Chosen sources* says that single apps cannot be picked on those systems yet: they are the
  input devices (a microphone, a virtual cable).
- **Sideways screens.** A screen whose picture comes on its side is turned upright before it is
  encoded, on the graphics card where there is one, so viewers need nothing new. At 60 fps it
  costs about 6 % of one processor core more at 1080p and 30 % more at 1440p. Where the app knows
  the screen's rotation and its picture already comes upright (X11, Windows, macOS, GNOME, KDE,
  Hyprland 0.57 and later) nothing is turned. **Rotate** in Edit stream turns it by 90°, 180° or
  270° wherever the app cannot tell, and the choice is remembered for that screen. A screen turned
  upright is no longer halved in resolution by the automatic size limit.
- **Hyprland.** Before 0.57, Hyprland delivers a rotated monitor's picture on its side; the app
  now reads from Hyprland which monitor is shared and turns it back. Updating Hyprland to 0.57 or
  later also fixes it, for every app.
- **The server's budget, per person.** The figure a Lattice server publishes for what it can send
  (`io.lattice.media`) is shared by everything you send: the screen share's sound is counted
  first, then the share and the camera divide the rest in proportion to their quality, neither
  going below the floor that keeps it readable. A camera that is turned off takes nothing. The
  share dialog's estimate counts the camera and the sound too. Two people streaming at once still
  each count the whole budget.
- **Screen capture without the picker is the call's alone.** The second capture for System audio
  above is granted without the picker, once, right after the call asks for it. That grant is now
  given only to the call Lattice bundles, in its own frame of the main window: a request from any
  other frame of the window (a room's widget, a video playing in a link card) gets the system's
  picker as always, and can neither use the grant nor use it up. The grant came with this
  release's Edit stream and was closed before it went out; no released version had it.

Checked: Element Call's unit tests (1,790 then, 7 skipped, in 176 files), among them the live
audio steps on every system (Windows, the Linux desktop, macOS 14 and 15, the browser), the live
share controls (another source, a closed picker, a failure, turning, remembering per screen), the
detection of a rotated screen, the host's capture channel, the Edit stream dialog, the swap of a
source and the changes of its sound against LiveKit's participant, and the budget divided
between a member's share, its sound and camera (the split, its floors, a camera turned off, the
configuration's budget, the share dialog's estimate); in headless Chromium the turn of a
640 × 360 picture by 90°, 180° and 270°, a turn changed while it runs, the output kept across a
new capture, and a swap over a WebRTC loopback through LiveKit's own track (one sender, one
transceiver, the size received following). The cost of turning was measured in headless
Chromium 152 at 60 fps, with and without a GPU, and the cheaper of two methods kept (the 2D
canvas). The desktop's tests of the frame allowed the grant (the bundled call only; a room's
widget, an embedded player, the page itself, another scheme or host and another window refused).
Edit stream and the share dialog were drawn for Windows, Linux and macOS 15 and looked at, and
Hyprland's request socket was read on a Linux machine (0.56.2, two monitors turned). Not
testable here: on Windows and macOS the live system sound, the second capture without the picker
and upright frames are reasoned from Chromium's and Electron's source; the direction of
Hyprland's turn is reasoned, and *Rotate* overrides it.

#### Sending links

- **What was wrong.** In an encrypted chat a link card's picture is encrypted and uploaded before
  the message goes. Lattice (as Element) showed a stand-in of the message meanwhile, which was
  taken away and replaced by a new one once the picture was up: the message vanished and came
  back with its card, later the slower the upload. And a link sent before the message box had
  looked it up (it waits until you stop typing) went with an empty list of previews, which tells
  everybody's app to show no card for it at all, not even one their own homeserver could make.
- **Now.** When the previews are ready, which they are when you type or paste a link and send a
  moment later, the message goes at once with them, as before. When one is still being fetched,
  the message is in the chat at once, marked as being sent, and is the very message that is then
  sent: it waits there up to 1.5 seconds for its previews (in an encrypted chat up to 1.5 seconds
  more for their pictures to be uploaded) and then goes with those that are in. Sending the
  message also starts the lookup of a link you have just pasted, instead of waiting for you to
  stop typing.
- **A preview that misses that moment** is left to the readers: in an unencrypted chat their app
  may ask their homeserver for it, and your own chat shows it from yours once it is in; in an
  encrypted chat nobody looks it up, so the message stays without a card, as the privacy rules
  have it. A message is never edited afterwards to add one.
- **The card grows into place** under its message (in a fifth of a second; at once with reduced
  motion), and a chat scrolled to the end stays at the end while it does.
- **Order and cancelling.** A message sent while another one waits for its previews shows at once
  too and goes after it. A waiting message can be cancelled from the chat like any message being
  sent, and is then not sent.

Checked: 17 new unit tests (the message in the chat, as being sent, in the same task as the
keypress while its preview is still being fetched, and sent with it once it is in; previews that
were ready going at once with their pictures; after 1.5 s the message going without the preview,
with no list at all rather than an empty one, or with the previews that are in and the late link
named alone; in an encrypted chat the wait for the picture's upload, and the message going
without the picture once that takes too long; a waiting message cancelled; a second message
shown at once and sent after the first; a link pasted just before sending looked up at once; a
waiting message's tile drawing no card and asking no server, then the cards it carries, or in an
unencrypted chat the homeserver's), with upstream's composer tests of the old wait changed to
test the hand-over. In headless Chromium against a made-up homeserver whose preview of a link
takes 2 seconds, the link pasted and sent at once, three runs each: before, the message was in
the chat 33–37 ms after Enter and sent at once with an empty list of previews, so no card ever
came, and in an encrypted room whose picture upload takes 1 s its tile was replaced at 1.1 s;
now the message is in the chat 32–36 ms after Enter in every case, sent at 1.51–1.53 s without
previews (in the unencrypted room the card comes from the homeserver at 2.05 s), with a preview
of 0.8 s sent at 0.85–0.88 s with it, a preview that was ready sent at once as before, and in the
encrypted room with a 1 s upload the same tile from Enter to the card, sent at 1.08 s; the chat
stayed at its end in every frame, and the message's tile was never replaced.

#### Lattice Dark: three greys

- **One surface.** The rail of spaces, the room list and the chat used to be three different
  greys, with the chat the lightest. They are now the same near-black (`#0e0e11`), with a thin
  line between them, as are the room's header and both halves of Settings.
- **One step up.** What sits on that surface is one step lighter (`#17171b`): the message box,
  link cards, code, menus, the suggestions over the message box, the *You're viewing older
  messages* and *New messages* bars, the search field of the room list, and the card with your
  name and status at the foot of the room list, which used to be darker than the list. A link card
  keeps the coloured bar on its left.
- **One more for what is chosen.** The open room, the open settings tab, a chosen suggestion and
  the lines between surfaces share one grey (`#212126`). Pointing at a room or a message lights it
  up one step.
- **The call too.** The call sits on the same near-black (`#0e0e11`; it was `#0a0a0c`, a shade
  darker than the room around it), its tiles one step up (`#17171b`, were `#1a1a1e`), and what is
  chosen in it, such as the buttons on a tile, on the third grey (`#212126`).
- **No more blue-grey.** Code blocks and inline code used Element's blue-tinted greys; they now
  use Lattice's neutral ones.
- **Readability.** Every text colour keeps a contrast of at least 4.5:1 on every surface, and is a
  little higher than before (the lowest, secondary text on the selected grey, 4.9:1).
- Only Lattice Dark changes. Lattice Light and Element's own themes look as they did.

Checked: in the real web app, built and driven in Playwright against a made-up homeserver with
made-up people, every surface measured before and after: the rail, the room list, the room's
header and the timeline are `#0e0e11`; the composer, the link card, code blocks, inline code, the
user panel, the search field, menus, the "older messages" bar and a message pointed at
`#17171b`; the open room, the open settings tab, the bar's button and the hairlines `#212126`.
Lattice Light renders as before, with no line at the rail. The call, drawn in headless Chromium
with made-up people (a share with its strip and a grid, the controls shown), paints its canvas
`#0e0e11` and its tiles `#17171b`. The tests of role colours and themes (57) and of the jump bars
and the update status (49) pass; Stylelint and the formatting of the changed files are clean.

#### The Linux launcher

- **The name in the launcher.** The tar.gz comes without a desktop entry, so an entry written for
  it before the rename kept saying "InterCom — Matrix client based on Element". At every start the
  app now puts the new name into that entry (`intercom.desktop` in `~/.local/share/applications`)
  and into the one it writes itself when *Start automatically after system login* is on
  (`~/.config/autostart/intercom.desktop`, which said "intercom"): Name "Lattice", the
  description "Chat, voice and video, built on Matrix", GenericName "Messenger" and
  StartupWMClass `intercom`, which is what the app's windows are called (the entry's file name
  stays, so launchers and docks keep matching the windows to it).
- **Only what was written for the old name is changed**: a name of your own stays, and so do the
  command, the icon and the link types. No entry is made where there is none
  ([details](https://github.com/c4g7-dev/Lattice/blob/v1.12.36-lattice.22/docs/UPDATES.md#from-intercom-to-lattice)).
  The .deb's entry has the same name, description and generic name, and "intercom" among its
  keywords finds the app under its old name.

Checked: 11 new tests in a temporary home directory (an entry written for InterCom and the
autostart entry get the new values under their own file names, with mode, command, icon and link
types kept; translations of the old name too; a name, description or window class of your own
stays; nothing is written when the entry is up to date, nothing is made where there is none, a
linked entry's file is written and the link kept, an entry that cannot be written is left as it
was). The window class was read off a plain Electron 44 window under Xvfb: `intercom`, before and
after the app takes the name Lattice. Not checked: the change on a real desktop, since the
installed app was not run.

#### Fixed along the way

- **Exporting a chat as HTML keeps its pictures and files.** Since roles came in
  (1.12.36-intercom.20), an HTML export with *Include attachments* saved none of them: each
  picture or file was replaced by "Error fetching file". The export draws such a message apart
  from the app, and the colour of the sender's roles could not be drawn there. It can now, so the
  export has the files again, and the names in it the colours of their roles.

Checked: upstream's four tests of an export's attachments, which failed on it, pass again, and so
do the tests of the export, the sender's name, the roles, the member list and the info panel.

#### The whole release

Checked on the final code of both forks: Element Web's unit tests (9,501, 23 skipped, in 887
files) and browser tests (5, 12 skipped), the desktop app's (701, 2 skipped, in 41 files) and the
shared components' (1,411, 6 skipped, in 151 files); Element Call's unit tests (1,790, 7 skipped,
in 176 files) and browser tests (44 in 5 files); the type checks of the web app, the desktop app
and Element Call, knip, oxlint and oxfmt (in Element Web on what changed since .21), Stylelint,
and Element Call's translations. The full run found two older failures, both fixed: the HTML
export above, and two tests of the thread list that waited for a loading state the timeline no
longer has since 1.12.36-lattice.21.

Not checked for any of the above: the desktop app was not built, packaged or started. Edit
stream's other window or screen, the live system sound on Windows, a turned screen on Hyprland,
the launcher's new name, a link sent to a real homeserver and an HTML export with attachments are
to be tried in the installed app.

## Android 26.11.1-lattice.22

### Highlights

- Fixed · **A message with a link shows at once.** It used to stay out of the chat for up to three seconds, longer in an encrypted chat, while its link card was made; now the card is made while you type, and the message goes the moment you send it.
- Fixed · **Nothing under the call's controls with the phone sideways.** The people beside a shared screen, the grid and the rows of a small call now fit above the control bar, so the lowest person's name and mute icon are never covered, whether the bar is showing or not.
- Improved · **Tablets and split screen keep the share and the people together.** On a wide screen the shared screen and the column of people beside it sit together in the middle, with a second column instead of a strip to scroll when there is room.
- Improved · **The call's controls fade in and out.** They fade where they are, as on the desktop, instead of sliding off the edge, and nothing in the call moves when they come and go.
- Improved · **A darker, calmer dark theme.** The chat list and the chats are a darker near-black, and what sits on them (messages, link cards, the message box) is one step lighter, in the same three greys as the desktop app.
- Improved · **The call in the same greys.** The call screen is no longer bluish: the call sits on the app's near-black, a tile one step lighter and the control bar one more, as on the desktop.

### Details

`android-v26.11.1-lattice.22`, based on Element X Android 26.11.1, version code 2026110142. Call
library 0.1.2-intercom.12, RTC core 0.5.0-intercom.5 (26.11.1-lattice.21 had the call library
0.1.2-intercom.11). Installs up to 26.11.1-intercom.20 get it through its bridge,
`android-v26.11.1-intercom.22`, as they got .21.

#### Messages with links

- **What was wrong.** Before sending a message with a link, the app asked the homeserver for the
  link's preview and, in an encrypted chat, downloaded its picture, encrypted it and uploaded it
  again, all before the message was handed to the send queue. Until then the message was nowhere:
  the message box was already empty, and the chat showed nothing for up to three seconds (more
  with a slow upload).
- **Now.** The preview is made while you write: half a second after you stop typing, the app asks
  your homeserver for the previews of the links in the message, and in an encrypted chat encrypts
  and uploads their pictures. Sending never waits: the message is in the chat at once, with the
  card when its preview was ready.
- **A link sent before its preview is in** (pasted and sent straight away) goes without a card of
  its own: in an unencrypted chat everybody's app, yours included, may ask its homeserver for the
  card, which then comes in under the message; in an encrypted chat nobody looks it up, as the
  privacy rules have it. The message names such a link without a preview, so that its other links
  that were ready keep their cards. A message is never edited afterwards to add one. The send
  queue cannot hold a message back or add to one it holds, which is why the app does not wait for
  the preview as the desktop app does.
- **In an encrypted chat**, a preview whose picture is not uploaded yet goes without its picture;
  a picture that could not be loaded or uploaded is tried again as you go on typing.
- **No jump.** The chat is laid out from the bottom, so a card that comes in under the newest
  message pushes the chat up and the chat stays at its end.

#### Calls

- **What stays clear of the bar.** With the phone sideways, the small tiles beside the large one,
  every tile in the grid and in the equal grid, and the large tile's name, people count and
  buttons (grid, full screen, switch camera) keep out of the control bar's way, shown or not. Only
  the large picture itself still runs under the bar.
- **A long column or grid.** With more people than fit, the column and the grid still scroll as
  before: the tiles that fit sit whole above the bar, the next one peeks out under it, and
  scrolling to the end brings the last person clear of the bar. Tiles keep their size as people
  join or leave.
- **Tablets and split screen.** On a wide screen the shared screen and the column of people sit
  together in the middle with the usual gap, instead of the share in the middle of a wide space
  and the people at the far edge; when there is room, the people get a second column instead of a
  strip to scroll.
- **A very short window.** Where the bar would take more than half the window's height (a phone
  sideways in split screen), the tiles keep half the height rather than shrink to nothing, so
  there the bar can still overlap the lowest names.
- **Your own picture stays put.** In a call of two, your small picture no longer moves up and down
  as the controls come and go, and the large tile's buttons no longer jump with them. The
  controls fade where they are instead of sliding off the edge. Upright phones look as before.
- **The call's colours.** The call wore the call library's own greys, Compound's bluish ones, with
  the control bar's pill darker than the tiles. It now has Lattice's, as the desktop's call: the
  call on the near-black of the app (`#0e0e11`), a tile one step up (`#17171b`), the control bar's
  pill the step above (`#212126`), text, icons, borders and shades in the same neutral greys. Who
  speaks, hang up and sharing keep their colours, and the call stays dark in the light theme.

#### Dark theme

- **The same greys as the desktop.** The screen is `#0e0e11`; the message box, link cards, code,
  the "older messages" and "new messages" bars and the bottom bar are one step lighter
  (`#17171b`); what is selected, and the lines between surfaces, one more (`#212126`).
- **Messages.** Other people's messages sit on the lighter step and yours on the next, in neutral
  greys rather than Compound's blue-tinted ones, so the chat is darker and the bubbles match the
  link cards under them. A link card keeps the coloured bar on its left.
- **Readability.** Every text colour keeps a contrast of at least 4.5:1 on every surface, and is a
  little higher than before.
- Only the dark theme changes. The light theme looks as it did.

#### Checks and limitations

- **Not tested on a phone.** No phone, tablet or emulator was used for any of this, and nothing
  was tried against a real server from the app: the timing of a link on a real network, a card
  coming in from the homeserver in a real chat, and a call sideways or on a tablet are still to
  be tried. What was checked:
  - *Messages with links:* unit tests of the message handed to the timeline with no time passing
    while its preview is still being made; a message sent after its preview was made going at once
    with it, nothing asked of the homeserver at sending; text written in two steps looked up once;
    a link pasted and sent at once going without a card; a link not looked up yet named alone
    beside the previews that are ready; an encrypted chat's picture uploaded once and one that
    failed tried again; a preview whose picture is not uploaded going without it. A Robolectric
    test of the timeline: a card that comes in under the newest message moves it and what is above
    it up by the card's height, the card is in full view at the end, and the timeline neither
    scrolls nor shows the jump-to-bottom button.
  - *Calls:* Paparazzi pictures of the call screen with made-up people, in four window shapes
    (phone upright 412 × 915, phone sideways 915 × 412, tablet 1280 × 800, a tablet's half in split
    screen 1280 × 400) and seven arrangements each, recorded before and after and compared by eye:
    upright phones are unchanged to the pixel, sideways no name or mute icon of a whole tile is
    under the bar, on the tablet's half the share and the people sit centred together. New unit
    tests of the arrangement sideways, the small call's rows and the equal grid; the call library's
    device tests compile. The call's colours: the call screen drawn in Paparazzi with the app's
    style, upright and sideways, before and after: the canvas, the tiles and the pill read
    `#0e0e11`, `#17171b` and `#212126`, three steps up where the pill used to sit below the tiles.
  - *Dark theme:* the app's previews drawn in Paparazzi before and after (the chat list, a room
    with its message box, link cards, roles in the timeline, the room's menu, the unread and "Jump
    to present" bars) show the new greys; in the light theme 129 of 132 drawings are identical to
    the pixel, and the other three are What's new, whose dark band takes the dark theme's surface.
    The palette's unit test holds the three steps and WCAG AA for text on every surface.
  - *The whole release, on the final code:* the unit tests of every module changed since
    26.11.1-lattice.21 (the call 30, the messages 758 with 1 skipped, Compound 11, the design
    system 80), the call library's (279), both projects' Konsist rules (50 and 49), ktlint and
    detekt on those modules and the UI tests, and the F-Droid build compiles.
  - The screenshot goldens of the dark previews were not recorded again here (their files need
    git-lfs).
- Known limitations: a link pasted and sent at once goes without a card of its own (the send
  queue cannot hold a message back, as the desktop does for up to 1.5 seconds). With the phone
  sideways in split screen, where the bar would take more than half the window, the bar can still
  overlap the lowest names. The known limitations of 26.11.1-lattice.21 remain: the welcome screen
  cannot be set up on Android, a space's invite links cannot be listed or revoked there, replies,
  edits and messages in threads are sent without link previews, and a card's video plays only in
  the mini player.

## 1.12.36-lattice.21

| Link previews as cards | The mini player |
| --- | --- |
| ![Three messages with link cards under them: Nora Quayle's link to news.example.org with a card edged in orange, Harbour News, the title "The harbour's new lights go on this weekend", two lines of description and a wide picture of the sun setting over the sea; Tomas Ferrand's youtu.be link with a YouTube card, "Building a weather station from a jam jar", a 16:9 picture with a play button and YouTube in its corner; Ida Brekke's link to wiki.example.org with a card, "Weather station", its description and a small square picture beside it](https://raw.githubusercontent.com/c4g7-dev/Lattice/v1.12.36-lattice.21/docs/images/link-previews.png) | ![Tomas Ferrand's YouTube card saying "Playing in the mini player" where its video was, Nora Quayle's answer under it, and in the corner the mini player: YouTube, "Building a weather station fro…", the buttons Back to the message, Full screen and Close over the playing video](https://raw.githubusercontent.com/c4g7-dev/Lattice/v1.12.36-lattice.21/docs/images/mini-player.png) |

| Invite friends to a space | Join with an invite link from another server |
| --- | --- |
| ![Invite friends to Harbour over a channel: a search field, Search for people to invite, then Or send an invite link to a friend with the link https://matrix.example.o… and Copy, and under it Your invite link expires in 7 days. and Edit invite link](https://raw.githubusercontent.com/c4g7-dev/Lattice/v1.12.36-lattice.21/docs/images/invite-link.png) | ![Join with an invite link over a channel: the link …ice.example.net/invite/Rw4nTk8B in its field over Paste an invite link, or a matrix.to address., then You've been invited to join, Northshore Rowing, Early outings on the estuary, all levels welcome., 31 members, This invite comes from lattice.example.net., and Join](https://raw.githubusercontent.com/c4g7-dev/Lattice/v1.12.36-lattice.21/docs/images/join-invite-other-server.png) |

| A space's welcome screen and its settings | Settings over the whole window |
| --- | --- |
| ![On the left, the Welcome screen tab of a space's settings: "Show a welcome screen to new members" turned on, the description "A harbour for people who build weather stations. Say hi, then show us yours. New here? Start with the rules." at 108/300, and under "Channels to get started in" 4/5 numbered rows, each with its channel picked from the space (#rules, #hello, #builds, Deck · Voice channel), an emoji field with a button for the emoji picker (a scroll, a waving hand, none, none), its title with a counter (Read the rules, Say hello, Show your station, Hang out on deck) and buttons to move it up or down and remove it; under them Add channel, then Save, Cancel and Preview. On the right, the welcome screen itself: the space's picture of a sun rising over the sea, "Welcome to Weather Harbour!", the description in grey, and under Get started a row per channel with its emoji (a # for #builds and a speaker for Deck), its title in bold, its name under it and a chevron, then Got it](https://raw.githubusercontent.com/c4g7-dev/Lattice/v1.12.36-lattice.21/docs/images/welcome.png) | ![User settings over the whole window: on the left a darker panel with the menu under the headings User settings (Account, Devices, Appearance, Notifications, Preferences, Keyboard, Sidebar, Voice & Video, Security & Privacy, Encryption), App settings (Labs, Help & About) and Lattice; on the right the Account page under its heading, with Ada's picture, display name and username @ada:example.org; at the top right a round close button with ESC under it](https://raw.githubusercontent.com/c4g7-dev/Lattice/v1.12.36-lattice.21/docs/images/settings-full-window.png) |

<sub>The app's own views and settings, drawn in Chromium with made-up people, links and spaces on example.org.</sub>

### Highlights

- New · **Link previews as cards.** A link in a message gets a card with the site's name, the page's title, a short description and its picture.
- New · **Videos in the chat, and a mini player.** YouTube, Vimeo and video links play in their card and go on in a small window in a corner when you scroll away or change chats.
- New · **Invite links.** Invite people gives a link to copy, and whoever opens it joins the space, a private one too, on servers with Lattice Server. Join with an invite link shows the space before you join, and its server when it isn't yours.
- New · **Welcome screens for spaces.** New members see the space's description and a few channels to start in, written by its admins in the space's settings.
- New · **Settings take the whole window.** User, space and room settings fill the window, with their menu down the side.
- Improved · **Switching rooms.** The room you click is marked at once, and its header and messages appear together, without an empty frame or pictures fading in.
- Fixed · **Calm call controls.** The tiles no longer jump when the call's controls appear, and a wide, short call keeps the people beside the share instead of at the far edge.
- Fixed · **Clicking a camera during a screen share.** The camera becomes the large one, and the share moves into the strip, a click away.
- Fixed · **Screen share settings from another chat.** The arrow beside the share button opens them over the window where you are, without moving the call.
- Improved · **The version says Lattice.** It reads 1.12.36-lattice.21, and installs up to .20 update to it as usual.

### Details

Based on Element Web 1.12.36 and Element Call 0.29.0, as 1.12.36-intercom.20; the call is
Lattice's package of it, 0.29.0-intercom.2.

#### Link previews and videos

- **Link cards**, in place of Element's previews. A link in a message gets a card under it, at
  most 430 px wide, with a thin bar on its left in the site's colour (the accent where the site
  has none): the site's name, the page's title as a link that opens in the browser (two lines at
  most) and its description (three lines at most). A wide picture spans the card, a small or
  square one sits beside the text, and a click on it opens it large. A message shows up to three
  cards, in the order of its links, and a card keeps its size while its picture loads, so the
  chat does not jump.
- **Videos play in their card.** A YouTube link (youtube.com, youtu.be, Shorts and live links,
  with their start time), a Vimeo link, or a link to an .mp4, .webm, .m4v or .mov file gets a
  16:9 card with ▶ and the site's name, and ▶ starts the video in the card. Nothing is loaded
  from the video site before that: YouTube plays from youtube-nocookie.com, Vimeo with "do not
  track".
- **The mini player.** Scroll a playing video's message out of view, or go to another chat or
  space, and it goes on in a small window (320 × 180) in a corner, without starting over. Its
  bar shows the site and the title, with **Back to the message**, **Full screen** and **Close**
  (and Play and Pause for a video file); drag the bar to move it to another corner. Beside a
  call's floating window it sits under it, lined up with it, rather than on top of it. **Back to
  the message** opens the chat with all of the video in view, and the video goes back into its
  card. One video plays at a time; it stops when you leave its chat for good or sign out. A
  video sent as a file moves to the mini player the same way once you have started it yourself
  (one that starts by itself, muted, stays where it is).
- **Previews in encrypted chats.** Settings → Preferences → *Chat* has three switches in place
  of *Link previews*: **Link previews** (on) shows the cards in every chat; **In encrypted
  chats: only previews made by the sender** (on) shows there only the preview that came with the
  message, and turned off lets your homeserver fetch the others too, which then sees the links;
  **Send previews with my links** (on) sends each link's preview with your message
  (`com.beeper.linkpreviews`, MSC4095, encrypted in an encrypted chat), so the others see it
  without their server fetching the link. Element has the senders' previews in Labs. While
  *Link previews* is off, the other two cannot be changed. Unencrypted chats get their previews
  from your homeserver, as before; in an encrypted chat the links you write go to your own
  homeserver to make the preview you send, and with *Send previews with my links* off they do
  not.

Checked: the web app's tests of everything this touches, 509 in 27 files (177 new: which links
play and how, the cards, the mini player and its store, uploaded videos, the settings, the
composer), with upstream's tests of previews, the composer, the message tiles, the call's
floating window and the Preferences page changed where Lattice differs; the shared views' (15)
and the desktop's new test of YouTube's Referer (16 of 16); the typechecks of the web app, the
shared views and the desktop, lint and formatting. In the real web app, driven in Playwright
against a made-up homeserver (the video is a made-up clip of colour bars, sent as a video and
linked from a made-up file host), 81 of 81 checks for an uploaded video, a video link (in a
window of normal height and in one 560 px high) and a call: the video plays where it was
started, goes to the mini player when scrolled away and back into its message when scrolled
back, as the same element and without loading again; it plays on in another chat; Back to the
message brings all of the video into view; Close stops it and leaving the room closes it;
nothing is fetched from the file host before ▶ is pressed; with a call, the mini player sits
under the call's floating window without overlapping it. The player's per-frame loop runs only
while a video plays and costs about 0.09 ms a frame in a card and 0.02 ms in the mini player;
scrolling keeps a frame every 16.7 ms, as without it. **Not checked: YouTube in the packaged
app.** The desktop app gives YouTube's player a Referer naming the app, which it needs (without
one it shows "Error 153"); that YouTube accepts it is to be tried in the installed app.

#### Spaces: invite links and welcome screens

- **Invite links.** *Invite people* (the space's menu, its home, the room list's +) opens
  **Invite friends to Harbour** (the space's name): a search field at the top (typing opens
  Element's invite dialog with what was typed), then *Or send an invite link to a friend* with
  the link, **Copy**, and how long it lasts (*Your invite link expires in 7 days.*, *… or after
  10 uses.*, *never expires*). Whoever opens the link joins the space, a private one included,
  whichever homeserver their account is on.
  - **One link, not one per opening.** The first time, the dialog makes a link of 7 days
    without a limit; after that it shows the newest link you made for the space with the same
    choices, as long as it has at least half of its time left. **Edit invite link** sets *Expire
    after* (30 minutes, 1, 6 or 12 hours, 1 or 7 days, Never) and *Max number of uses* (No
    limit, 1, 5, 10, 25, 50, 100) for **Generate a new link**; the choices are kept for the next
    one.
  - **What invite links need: Lattice Server**, whose invite service (below) makes and redeems
    them, named by the homeserver's `.well-known/matrix/client` (`io.lattice.invites`). Where the
    server has none, a public space gives its address (`https://matrix.to/#/#harbour:example.org`)
    to copy, a public space without an address offers to create one (or asks an admin to), and a
    private space says *Invite links for private spaces need Lattice Server. You can still invite
    people by name.* With invite links, a public space keeps its address one click away.
  - **Turn on invite links.** Where the server has the service but its helper account is not in
    the space, an admin gets this button with one sentence on what the helper account does:
    Lattice gives the account the level to invite where it lacks it, invites it, waits up to 20
    seconds for it to join, then shows the link. Others see *An admin can turn on invite links
    for this space.*
  - **Join with an invite link**, new in the space rail's + menu, takes
    `https://<host>/invite/<code>` (not the bare code) and shows the space's name, topic and
    member count; **Join** has the link's server invite you, joins the space and opens it, with
    its welcome screen if it has one. An invite from another server than yours (neither your
    homeserver's host nor the server in your user ID) says so under the preview: *This invite
    comes from lattice.example.net.* A `https://matrix.to/#/…` address joins the way Element
    joins an address. A click on an invite link in a message opens the same dialog instead of the
    browser, and so does the invite page's **Open in Lattice**: the desktop app registers
    `lattice://` beside `intercom://` (macOS: the app's URL types; Linux: the .deb's desktop file
    and xdg-settings; Windows: the registry, when the app starts), and the link brings it to the
    front with the link filled in, also when it starts it (after signing in).
  - **Space settings → Invites**, for those who may invite, where the server has invite links:
    the space's active links (code, who made it, uses as `3 / 10`, when it expires), **Revoke**
    for your own links or anyone's if you may change the space's settings, and **Turn off invite
    links**, which removes the helper account after a confirmation and stops every link of the
    space.
  - **What each server is given.** Making, listing and revoking links go only to your own
    homeserver's invite service, with your session's sign-in, and only where that service is at
    the homeserver's own address (scheme, host and port); a service published anywhere else is
    ignored, as if the server had no invite links. An invite's preview sends nothing about you.
    Only **Join** asks your homeserver for a proof of who you are (an OpenID token) and hands it
    to the invite's server; each server gets a token of its own, never one another server was
    given, and your sign-in never leaves your homeserver. Where the service no longer takes your
    sign-in, the app renews it once and tries again. Lattice for Android follows the same rules.
  - Errors are one line, never a code: *This invite is invalid or has expired.*, *You were
    banned from this space.*, *Too many tries, wait a minute.*, *Can't reach the server of this
    invite.*, and a few for the admin's side.
- **Lattice Server's invite service**
  ([server/README.md](https://github.com/c4g7-dev/Lattice/blob/v1.12.36-lattice.21/server/README.md#invite-links)),
  one Python file run on the official `python` image, on by default and asked during install.
  Its helper account `@lattice-invites` is an application service of Synapse without a
  password: it joins a space when someone who may invite there invites it, invites whoever
  redeems a link and never sends messages; kicked or banned, it forgets the space and its links.
  It also serves the page `https://<server>/invite/<code>` with the space's name, topic and
  members, **Open in Lattice** and a link to the releases. Making, listing and revoking links
  take the caller's Matrix access token, which the service checks with Synapse inside the
  server, so only the server's own users manage links; redeeming takes an OpenID token, checked
  with the caller's own homeserver, so people of any server can join, and it only ever invites
  the token's own user. An OpenID token never manages links: the apps hand one to the server a
  link comes from, which could otherwise replay it. With federation off, only the server's own
  users can redeem. The links are kept in SQLite under `data/invites`, in the backups; `update`
  and `restore` add its secrets and its pin, and the doctor checks its well-known key, its API,
  its health and the page of an unknown link (with `--deep` also that the service takes the
  access token for a room's links, refuses an OpenID token there and accepts one for a redeem).
  The playbook route does not run it yet.
- **A welcome screen for each space**, like Discord's: the space's picture, **Welcome to
  Weather Harbour!**, a short description, and under **Get started** up to five channels to
  start in, each with an emoji (or `#` for a text channel and a speaker for a voice channel), a
  title in bold and the channel's name under it. A click opens the channel; one you are not in
  yet is joined first, through the servers the space names for it, with a spinner in the row,
  and if that fails the reason shows under the row and the dialog stays open. **Got it**, the
  close button, Escape and a click outside close it. It lives in the space's state,
  `io.lattice.welcome`, and Lattice for Android (26.11.1-lattice.21) reads the same event.
  - **When it shows:** once per space and account, the first time you open the space after
    joining it. What you have seen is kept in your account data, `io.lattice.welcome_seen`, so a
    space welcomed on the desktop is not welcomed again on the phone, and leaving and joining
    again does not bring it back. Spaces you were in before this update count as seen the first
    time Lattice starts, without showing anything; nothing shows before the first sync, nor over
    a ringing call or another dialog (it waits for the next time you open the space). The
    space's menu in the rail has **Welcome screen** for everyone, whenever there is one.
  - **Space settings → Welcome screen**, for those the power levels let send
    `io.lattice.welcome`: **Show a welcome screen to new members**; a description of up to 300
    characters, plain text with its line breaks; and up to five channels in order, each picked
    from the space's channels, with a title of up to 40 characters, an emoji (typed, or from the
    emoji picker) and buttons to move it up, down or out. **Preview** opens the real welcome
    screen with what is not saved yet, **Save** writes the whole event, **Cancel** throws the
    changes away. Turning it off keeps the rest, so it comes back as it was, and fields Lattice
    does not know are kept.
  - A channel is shown only while its room is a child of the space; a description is cut at 300
    characters and a channel without a valid title is left out, so another app's mistakes cannot
    break it. With no description and no channel, there is no welcome screen.

Checked, welcome screens: 123 new tests (the event and the list of what was seen, broken and
foreign events included; the views of the screen and its settings; their view models, with
joining, errors, editing, moving and saving; the dialog; the settings tab; showing it once, with
the first start, another device, a ringing call and an open dialog; the entry in the space's
menu), and the web app's tests in the folders this touches, 2,758, all passing but the Voice &
Video tab of the user settings, which fails the same way on 1.12.36-intercom.20; the typechecks,
`pnpm i18n`, lint and formatting. The welcome screen and its settings were drawn in Chromium from
the shared views with made-up data, dark and light, joining and with an error; they were not
tried in the running app. Invite links, on the final code with the token rules, merged with
this release's other work: the builds of the shared packages, the typechecks of the web app and
the desktop, `pnpm i18n`, the shared views' tests (39 of 39: Invite people in every state, Join
with its preview and the invite's server, the Invites tab, the one-liners and lifetimes), the
web app's tests of invite links (300 of 300, after a one-line fix to a test: the service's calls
against a fake HTTP layer, which token goes to which server, the view models, link clicks, deep
links, the settings tab, the space menu and the + menu), the desktop's (674, the `lattice://`
tests included), oxfmt and oxlint, and the web production build; the dialogs were drawn in
Chromium with made-up data. Nothing of it was tried against a real server from the app.
Lattice Server: 94 unit tests (73 of the invite service against a stand-in homeserver, the
token rules included; 21 of the rendered configuration, the push key and the doctor's push
checks). Before the token change, the invite service also passed shellcheck, the stack was
rendered and validated with every option on, with invites off and for an older install, and it
ran live on a test machine (Synapse 1.166 with Matrix Authentication Service, a made-up domain):
the helper account registered itself, an end-to-end script of every call passed,
`doctor --local --deep` 33 of 33, and a backup held the links. Not run live: the token change,
the push key, `update`, `rollback` and `restore`.

#### Settings over the whole window

- **User, space and room settings cover the whole window**, the space rail included: on the
  left a darker panel with the menu against its right edge, on the right the open page, at most
  740 px wide, which scrolls on its own. They open from the same places as before and can still
  be opened straight at a page. Other dialogs are still popups, and so are those opened from the
  settings (confirmations, signing out a device, cropping a picture), which dim the settings as
  they would the app.
- **A menu in groups**: User settings' menu is grouped under *User settings* (Account to
  Encryption), *App settings* (Labs, Ignored users, Help & About) and *Lattice*, whose page is
  now last. A space's and a room's settings show its avatar and name at the top of the menu.
  User settings' pages start with their name ("Account", "Lattice") instead of "Settings:
  Account" above everything.
- **Closing**: a round ✕ at the top right, with *ESC* under it, which stays put while the page
  scrolls; Escape and the mouse's back button close the settings too, and whatever opened them
  gets the keyboard back. There is no outside to click any more.
- **Narrow windows**: below 900 px the menu's panel is only as wide as the menu, below 640 px
  the menu shows icons only, with their names when pointed at. Between 640 and 1024 px the menu
  no longer shows a tooltip repeating the name beside it, which also swallowed the first Escape.
- **Motion**: the settings come in with a short fade and a slight zoom (150 ms) and leave the
  same way; with reduced motion, only the fade.
- **A call keeps running.** A call in its floating window stays in view above the settings, in
  the same place, and can still be used and moved; while it is there, the ✕ moves up so the
  window never covers it. A call shown in its room is hidden under the settings and goes on.
- **One click to the settings.** The cog at the bottom of the space rail opens all the settings
  at once, as Discord's does, and is called *Settings*. The small *Quick settings* menu it opened
  before (All settings, the theme) is left for developer mode, where it holds the developer
  tools; the theme is in Settings → Appearance.

Checked: the components' tests of the settings, 76 in 9 files, 23 of them new (the full-window
layer and its motion, the menu's order and headings, the page's heading, Escape only once the
motion is over, the mouse's back button over the settings and not elsewhere, the tooltips, the
floating window kept above); 75 pass, and the one that fails, the Voice & Video tab, failed the
same way before. The typechecks, the components' build, oxlint, oxfmt, stylelint and the strings
through `pnpm i18n`. The web app was built and drawn in Chromium against a made-up homeserver,
with 67 checks passing: User settings on Account and Lattice, dark and light, a space's and a
room's settings, windows 1600, 800 and 600 px wide with nothing past the edge, focus kept inside
and given back, opening straight at a page, Escape, the close button and the mouse's back
button, a dialog opened from the settings above them, the motion with and without reduced
motion, and a call's floating window kept above the settings and usable. Not checked: the
desktop app was not built or started, so the macOS title bar over the settings and the mouse's
back button on Windows were not seen. The high-contrast and legacy themes have none of Lattice's
styles and still show the settings as a popup.

#### Switching rooms, and the share settings anywhere

- **The room you click is marked at once** in the room list, in the very next frame, before the
  room itself is drawn, which takes a few frames. The header and the messages then change
  together, in one go: the app no longer shows the header over an empty space while it checks
  whether the room is encrypted.
- **Pictures and link cards come with the messages.** Pictures and the small pictures in replies
  that you have already seen in this session appear at once when you come back to their room,
  without a spinner or a fade; in a room you have opened before, link cards appear with the
  messages. The room list's rows no longer fade their highlight.
- **The share settings open where you are.** The arrow beside the screen share button in your
  user panel opens the share settings centred over the whole window, the rest dimmed, wherever
  the call is: in its own chat, in the small picture in a corner, or hidden. Until now it took
  you to the call's chat and moved the call. Closing them leaves everything where it was.

Checked, as the median of 12 switches to rooms already in memory, with made-up content and timed
from the click: the highlight after 15 ms, the first frame (48 ms before); the header and the
messages together after 141 ms (the header after 48 ms over an empty space and the messages after
130 ms before); no empty frame (23 before) and no frame with a picture fading in (220 before);
the last reply picture done after 174 ms at worst (797 before). With the CPU four times slower,
the highlight after 31 ms (171 before) and the messages after 595 ms (530 before), with no empty
frame or fading picture: the messages come about 10 ms later (65 ms on the slow CPU) because
everything is drawn in one go after the highlight. In a CPU profile of a switch, the link cards
take 1 to 2 ms of about 96 ms of JavaScript, the full-window settings and the welcome screen none.
The share settings opened from another chat or space left the view and the call's picture in its
corner where they were, and appeared after 83 ms (150 to 184 before); in a narrow window they fill
it and close back to the same room. The web tests of the changed parts and the call's tests of
the overlay and the share dialog (59) pass, and both typechecks are clean. Not tried in the
built desktop app.

#### Calls

- **A camera clicked during a screen share becomes the large one.** Until now, with a share
  large, clicking someone's camera (or your own) left the share large. Now the camera takes its
  place, and while you have clicked a tile to see it large, every screen share that is not the
  large one has a tile of its own at the top of the strip (beside the call, or under it in a
  narrow window), which the strip scrolls back up to show. A click on a share's tile makes it
  large again; a click on the large tile, or Escape, goes back to the automatic layout. The same
  with two shares at once, and when the share was the tile you had clicked.
- **The expanded view.** With the call expanded and only the small picture-in-picture beside the
  share, clicking it makes that camera large and brings the strip back, with the share in it, so
  everyone else can be reached again.
- **The controls no longer push the tiles around.** In a short call above the chat, the bar and
  the layout buttons fade in over the call when you point at it and fade out again, and no tile
  moves: the small tiles beside the large one stay where they are, clear of the bar, so the
  buttons never cover anyone's name. The small tiles, the picture-in-picture of the expanded view
  and of a call of two, and the large tile's name, mute icon and buttons always keep out of the
  bar's way, whether it shows or not; only the large picture goes under the bar, which has a soft
  shade behind it so it reads over any video. A column of people too long for the call still
  scrolls, now far enough for the last one to come out from under the bar.
- **Wide, short calls.** When the call is much wider than it is tall, the large tile and the
  people beside it sit together in the middle with the usual gap, instead of the large tile in
  the middle and the others at the far edge; more people than fit in one column get a second
  column instead of a strip to scroll. The bar's buttons sit under the large tile and the people,
  with the layout buttons under the column, instead of out at the window's edges.
- **A call of two.** In a narrow or short window, your own picture in the corner no longer grows
  and shrinks, or jumps up and down, as the pointer crosses the call, and the bar no longer covers
  your name on it.

Checked, the camera: the new browser tests failed on the code before and showed the bug in a
real Chromium; with the fix, all 14 pass in headless Chromium (windows 1200×800, 1100×560 and
500×900, and the expanded view), with the call view's browser test; the call's unit tests (1,693
in 171 files), tsc, oxlint, knip and the format check. The controls and wide calls: in headless
Chromium, calls of made-up people in five window shapes (1200×800, 1100×560, 2560×420, 500×900,
760×1100) and seven arrangements each (a share with two, three and four people, a camera made
large, the grid, the expanded view, a call of two), with the pointer away from the call and on
it; the tiles were measured before the pointer came, in every frame while the controls came and
went, and after. Before the change tiles moved by up to 45 px in short and wide calls (your own
picture in a call of two by 164 px, changing size); now no tile moves by a single pixel in any of
the 35, and the layout buttons cover no small tile in a wide call. What the controls still
overlap is a tile cut off by the call's edge in a column too long for it, which scrolls clear.
New tests of the arrangement (10), the layouts (3), your picture in a call of two (1) and, in
Chromium, the controls in five calls and the wide arrangement (6); all 1,717 unit tests, the
other browser tests, the type check, lint, format and the unused-code check pass. Neither was
tried in the built app.

#### The version and the repository

- **The version reads `lattice`**: `1.12.36-lattice.21`, tagged `v1.12.36-lattice.21`, in the
  settings, the update card and What's new. The app has been called Lattice since
  1.12.35-intercom.15, but its versions kept the old label, because every install finds its
  updates by it and the ones out there read no other; the bridge below lets it change without
  leaving them behind. The revision goes on from .20.
- **Installs up to .20 update through a bridge.** They read versions labelled `intercom` alone,
  so this release is also published as `v1.12.36-intercom.21`: the same two files under the
  names those versions ask for, with their `SHA256SUMS`. They show *1.12.36-intercom.21* in their
  update card, install it like any update and start as 1.12.36-lattice.21; What's new then shows
  this release's notes, not the bridge's (if only the bridge's are known yet, it waits for the
  next check). The updater reads both labels and puts a release above its bridge, so a bridge is
  never offered as an update. Every later release has its bridge too, until no install that old
  is left ([how](https://github.com/c4g7-dev/Lattice/blob/v1.12.36-lattice.21/docs/UPDATES.md#the-version-label)).
- **The release has `Lattice-…` files only.** The copies under `InterCom-…` were for installs up
  to .14, which take no file from the renamed repository anyway.
- **The repository is `c4g7-dev/Lattice`**, renamed from `c4g7-dev/InterCom` after .20. The app
  asks the new name for releases, the feed and release pages, and still takes files and pages
  under the old one; GitHub forwards every old address. Installs up to 1.12.35-intercom.14 take
  files under the old name only and find no update since the rename: install a newer release
  once by hand.
- Unchanged on purpose: the profile directory (`~/.config/InterCom`, `%APPDATA%\InterCom`), the
  program `intercom`, the sign-in, and the version numbers of the releases up to .20 wherever
  they are shown.

Checked: unit tests of reading, ordering and choosing releases of both labels and their bridges,
among them what .15 to .20 make of a bridge by their own rules (the desktop's 208 in 9 files,
the web app's of the bundled picture and What's new, 14); the release scripts' version checks
and the files they collect, on stand-in builds. Not tested: an update from .20 through a
published bridge, which this release is the first of.

Not checked for any of the above: the desktop app was not built, packaged or started. YouTube's
player, a `lattice://` link from a browser, the mouse's back button on Windows and the update
through the bridge are to be tried in the installed app.

## Android 26.11.1-lattice.21

| Link previews | A space's welcome screen | Decline a ringing call |
| --- | --- | --- |
| ![A chat: Sender's message with a link to example.org and under it a card edged in the accent, Example Harbour News, "A walk along the old harbour, from the lighth…", three lines of description and a small picture beside them; then your own message with a youtu.be link and a YouTube card, "Making bread at home: a slow sourdough, step by step", with a close button and a 16:9 black frame with a play button and YouTube in its corner](https://raw.githubusercontent.com/c4g7-dev/Lattice/android-v26.11.1-lattice.21/docs/images/android-link-previews.png) | ![A sheet from the bottom over the dimmed screen: the space's avatar, a green W, "Welcome to Weather Station Builders!", the line "A harbour for people who build weather stations. Say hi, then show us yours." and "New here? Start with the rules." in grey, then GET STARTED with three rows: a scroll emoji with "Read the rules" over #rules, a # with "Say hello" over #hello, and a speaker with "Hang out on a call" over "Lounge · Voice channel", each with a chevron; Got it at the bottom right](https://raw.githubusercontent.com/c4g7-dev/Lattice/android-v26.11.1-lattice.21/docs/images/android-welcome.png) | ![Call tiles in a chat: Ada started a call, with Join; You started a call, In call; Ben is calling, with a round red hang-up button beside Join; Call ended · 6 s](https://raw.githubusercontent.com/c4g7-dev/Lattice/android-v26.11.1-lattice.21/docs/images/android-call-decline.png) |

| Invite friends to a space | Join with an invite link |
| --- | --- |
| ![Invite friends to Harbour Club: a search field, Search for people to invite, then Or send an invite link to a friend, the link https://matrix.example.org/invite/Ab3dE9xY, Copy and Share, Your invite link expires in 7 days., and Edit invite link](https://raw.githubusercontent.com/c4g7-dev/Lattice/android-v26.11.1-lattice.21/docs/images/android-invite-link.png) | ![Join with an invite link: the link https://matrix.example.org/invite/… in its field over Paste an invite link, or a matrix.to address., then You've been invited to join, Harbour Club, Boats, tides and the odd sea shanty., 42 members, and Join](https://raw.githubusercontent.com/c4g7-dev/Lattice/android-v26.11.1-lattice.21/docs/images/android-join-invite.png) |

<sub>Drawn from the app's own previews, with made-up people, links and a made-up space of example.org; the link's picture is the previews' sample.</sub>

### Highlights

- New · **Link previews.** Links in messages show a card with the site's name, a title, a description and a picture, as on the desktop.
- New · **Videos in a mini player.** A YouTube, Vimeo or video-file link has a ▶ on its card that plays it in a small window you can drag to any corner.
- New · **Notifications without an extra app.** On a phone without ntfy or Google, Lattice keeps its own connection to a push server, your homeserver's own where it has one, as Lattice Server does, so notifications arrive straight after login.
- New · **Read elsewhere, gone here.** A chat you read on the PC, the web or another phone no longer leaves its notifications on this phone.
- New · **Invite links.** Invite people in a space's menu gives a link to copy or share, and whoever opens it joins the space, on servers with Lattice Server.
- New · **Welcome screens for spaces.** A space's welcome, set up on the desktop, greets you the first time you open it, with its channels a tap away.
- New · **The desktop's call controls.** Decline a ringing call, camera and screen share on the call bar, the share presets, a 1080p camera and a Calls section in Settings.
- Improved · **Calls without a microphone.** A refused or missing microphone no longer ends the call: you join to listen, and the button says why.
- Improved · **The version says Lattice.** It reads 26.11.1-lattice.21, and installs up to .20 update to it as usual.

### Details

`android-v26.11.1-lattice.21`, based on Element X Android 26.11.1. Call library 0.1.2-intercom.11, RTC core
0.5.0-intercom.5 (26.11.1-intercom.20 had the call library 0.1.2-intercom.10).

#### Link previews and videos

- **The cards**, as on the desktop, under a message's bubble before its reactions: at most three, one per link
  (links in code, in a reply's quote and Matrix permalinks have none). A rounded card at most 400 dp wide with a bar
  on the left in the site's colour (otherwise the accent), the site's name (otherwise the address's host), the title
  on two lines at most and the description on three. A wide picture spans the card under the text, any other is a
  72 dp thumbnail on the right, and the card's height is known before the picture loads, so the timeline does not
  jump. A tap on the card opens the link; your own messages' cards have a ✕ that hides them, for you only, until the
  app is closed.
- **Where a preview comes from.** In a chat that is not encrypted, your own server makes it. In an encrypted chat
  only the preview sent with the message is shown, unless you turn off *In encrypted chats: only previews made by
  the sender*: then your server makes the others too, and so sees the links. A picture is only ever loaded from your
  server, never from the site.
- **Your links carry their previews.** With *Send previews with my links* on, a message with links waits up to
  three seconds for their previews, made by your server, and goes out with them (`com.beeper.linkpreviews`, MSC4095,
  as the desktop sends them) through the normal send queue, so it still shows at once as sending and is retried. In
  an encrypted chat the picture is encrypted with a key of its own before it is uploaded again; if that fails, the
  preview goes without a picture. Messages still go out in the order you sent them.
- **Videos.** YouTube (youtube.com, www., m., youtu.be, youtube-nocookie.com: watch, shorts, live and embed links,
  with their start time), Vimeo (unlisted ones included) and links to .mp4, .webm, .m4v and .mov files get a ▶ on
  their card, by the desktop's rules. Nothing is loaded from the video site until you press it: YouTube plays from
  youtube-nocookie.com, Vimeo without tracking, files in the app's own player. Other sites (Twitch, TikTok,
  Instagram, X) have a normal card.
- **The mini player**: a window 60 % of the screen's width with the video in 16:9 and a bar under it, with play and
  pause (YouTube and Vimeo show their own controls), **Back to the message**, **Full screen** and **Close**. Dragged,
  it snaps to the nearest corner, clear of the top bar, the message field and the keyboard. It stays while you move
  between chats and the settings, until you close it; one video plays at a time, and leaving its chat or logging out
  closes it. A video sent in a chat has a new button in its full-screen view that moves it into the mini player.
- **Settings → Chat**, a new screen: *Link previews* (on), *In encrypted chats: only previews made by the sender*
  (on; off says that your server then sees the links) and *Send previews with my links* (on).

#### Notifications

- **A built-in push connection.** A phone with no UnifiedPush distributor (such as ntfy) and no Google got no push
  at all: the homeserver had nowhere to send it. Now Lattice uses its own connection there, automatically, at login
  or the next time the app opens, also for accounts that were set up for UnifiedPush but never had a distributor
  (the troubleshooter said "No push distributors found") or whose distributor was uninstalled. With ntfy or another
  distributor nothing changes. Settings → Notifications → Advanced → *Push provider* lists it as "Lattice", with
  the distributor "Built-in connection".
  - **How it works.** Each account gets a random topic on the push server. Your homeserver posts to that server's
    Matrix gateway and the app holds one long connection that receives the posts. A push carries no message text,
    sender or room name, only which event to fetch, which the app then fetches from your homeserver, as with ntfy.
    The push server sees the topic, the phone's and the homeserver's IP addresses, when pushes arrive, and each
    one's event ID, room ID and unread count, but no text, sender, room name or Matrix ID; with your homeserver's
    own ntfy, even that stays on your server.
  - **Which push server**, in this order: the one you set under *Push server*; the one your homeserver offers in
    its `.well-known/matrix/client` (`"io.lattice.push": {"ntfy_url": "https://…"}`, https only, a host and an
    optional port, nothing else), read each time the app starts; ntfy.sh. *Push server* says which: "From your
    server: ntfy.example.org", "Chosen by you: …" or "Default: ntfy.sh". Typing ntfy.sh picks it by hand, even over
    your server's; an empty field goes back to the automatic choice. A server you type is checked by asking it for
    its Matrix gateway and subscribing once without an account. A server set before this release counts as chosen
    by you.
  - **When your homeserver's ntfy can't be used** (unreachable, without a Matrix gateway, or refusing the
    subscription with 401 or 403, as a private ntfy of an older Lattice Server does), the app uses ntfy.sh, and
    tries your server's again when it starts, at most once a day; at once when the homeserver names another server
    or none, or when you empty *Push server*. A server in use stays through outages; only a refusal moves it, at
    the next start. Moving removes the old pusher from the homeserver and makes a new topic on the new server.
  - **Several accounts** each use their own homeserver's ntfy, one subscription per server on the same connection.
    A server set by hand applies to every account, each moving to it when it next registers.
  - **The connection's notification.** While it runs, Android requires a notification: "Lattice is connected for
    notifications", silent, at the bottom. A tap on it, or *Hide the connection notification*, turns its channel
    off; the connection keeps running.
  - **Staying connected.** It reconnects after 5 seconds, then waits longer after each failure, up to 2 minutes;
    at once when the phone changes networks; and after a restart or an app update. Pushes sent while the phone was
    offline arrive when it reconnects, if they are less than 12 hours old. Phones that stop apps in the background
    (Xiaomi, Huawei, Samsung and others) can cut it: *Allow running in the background* and the troubleshooter ask
    Android to exempt Lattice from battery optimisation (offered, not required; on Xiaomi also turn on Autostart).
  - **The troubleshooter** offers *Use the built-in connection* for "No push distributors found", and with the
    built-in connection checks the connection to the push server (and can reconnect) and running in the background.
- **Read elsewhere, gone here.** A chat you read on another device no longer leaves its notification on the phone.
  Reading a chat makes your homeserver send the phone a small push with your new unread count, which the app used
  to drop. When the count is 0, every message notification goes, thread ones included; missed calls stay, and so
  does a notification posted less than 3 seconds before, which may be for a message that came after you read. When
  other chats are still unread, the app syncs for up to 10 seconds, as after a message push, and dismisses the
  notification of each chat it knows to be read: it has the newest message the notification shows, and the chat has
  nothing unread and is not marked unread. While the app syncs (open, or the short sync after a push), a chat read
  elsewhere clears as soon as its read receipt arrives. When in doubt the notification stays: a chat counts as read
  up to the notified message only if its last message has that sender and exact time, or is at least 2 seconds
  newer; thread notifications go only when nothing at all is unread. Always on, as on the desktop.
- **Lattice Server offers its ntfy**
  ([server/README.md](https://github.com/c4g7-dev/Lattice/blob/android-v26.11.1-lattice.21/server/README.md#push-iolatticepush-in-well-known)):
  with ntfy on (the default), its `.well-known/matrix/client` carries `io.lattice.push` (with the HTTPS port where
  it isn't 443); `NTFY_ENABLED=no` and `lattice-server apply` take it away, and phones move to ntfy.sh at their next
  start. Where another web server serves the domain's `.well-known`, copy the key from
  `config/wellknown/matrix/client`. A private ntfy (`NTFY_PRIVATE=yes`) now lets anyone read and write the
  UnifiedPush topics (`up` and 12 random characters, whose name is their secret) without an account, so the phones'
  own connection and the ntfy app work with it; other topics still need an account, and the rate limits are
  unchanged. `lattice-server apply` writes the new rule and restarts ntfy. The doctor checks the key and subscribes
  once without an account; a refusal there is a FAIL with the fix.

#### Spaces

- **Invite links**, as on the desktop, through Lattice Server's invite service (see the desktop's notes of
  1.12.36-lattice.21). *Invite people* in a space's menu, and the invite button of a space's member list, open
  **Invite friends to Harbour** (the space's name): a search field (a tap opens Element's invite screen), then
  *Or send an invite link to a friend* with the link, **Copy** (*Copied* for two seconds), **Share**, and how long
  it lasts. The first time it makes a link of 7 days without a limit, and after that shows the newest link you made
  with the same choices while it has at least half its time left; **Edit invite link** offers the desktop's choices
  and remembers them. It is there for who may invite, and for anyone in a public space; a room's invite buttons
  still open Element's invite screen.
  - **Where the server has no invite links**, a public space gives its address to copy or share, one without an
    address offers to create one (from the space's name, editable) or asks an admin to, and a private space says
    that invite links for private spaces need Lattice Server. **Turn on invite links** brings in the server's
    helper account as on the desktop.
  - **Join with an invite link**, in a new menu (⋮) on the Chats and Spaces tabs, takes the whole link (the bare
    code is refused) and shows the space's name, topic and member count; **Join** has the link's server invite you,
    joins through the servers it names and opens the space, so its welcome screen shows if it has one. A link from
    another server than yours says so: *This invite comes from invites.example.net.* A tap on an invite link in a
    message, a thread or the pinned messages opens it too, as does `lattice://invite?url=…`, the invite page's
    **Open in Lattice**. Discord's invite links still open the browser.
  - **What each server is given**, by the desktop's rules. The service is the one the homeserver's well-known names
    (`io.lattice.invites`, https only), and it must be on the homeserver's own address (scheme, host and port), else
    the server counts as having none. Making and finding your links signs you in with your session's own token,
    sent to that service only and renewed once if it refuses it. Joining sends the link's server a one-off OpenID
    token of its own, asked for only once you press **Join**, never one another server saw. Its requests go out with
    Android's own HTTP client, without the app's request logging, so no token reaches the logs.
  - Errors in one line, in English and German, never a code.
- **A space's welcome screen**, as on the desktop and shown only: it is set up in the space's settings on the
  desktop. A space's `io.lattice.welcome` is read exactly as the desktop reads it (nothing unless `enabled` is
  `true`, the description cut at 300 characters with its line breaks and never as Markdown, the first five valid
  channels, a channel shown only while the space links to it). It opens as a sheet from the bottom once per space
  and account, the first time you open the space's screen after joining it; not while a call rings or a dialog, a
  sheet or the space's menu is open (then the next time). **Welcome screen** in the space's menu opens it again,
  for everyone. What has welcomed you is kept in your account data (`io.lattice.welcome_seen`), shared with the
  desktop, so a space that welcomed you there does not on the phone; leaving and joining again does not bring it
  back, and every space you are in when this version first starts counts as welcomed, once the first sync is done.
  A tap on a channel opens it and closes the sheet; a channel you are not in is joined first, through the space's
  link, with a spinner in its row, and a failed join says so under the row. With the voice channels of Labs on, a
  voice channel's row joins its call. **Got it**, Back, a swipe down or a tap above the sheet close it; TalkBack
  reads the title as a heading and the rows as buttons. The sync cannot be asked for this event, so it is read from
  your homeserver with the session's token, as the roles are, each time the space's screen opens.

#### Calls

- **Decline a ringing call**, as on the desktop: a call ringing for you in a chat has a round red hang-up button
  beside Join (read as *Decline*), so the caller's name keeps its room. Only a call that rings for you and that you
  are not in has it: not your own, and not one answered on another device, picked up by somebody else or no longer
  ringing. Declining stops the ringing on your other devices and, in a direct chat, tells the caller; you can still
  join while the call runs.
- **The call bar** at the top of the app during a call has the camera and the screen share beside mute and deafen.
  The camera works as on the call screen, with its four looks (on, off, not allowed, no camera), and asks for the
  permission where it is missing; the share button stops a share at once, or starts one.
- **Mute and deafen without a call**, as in the desktop's user panel: two switches in Settings under your status.
  During a call they change it at once; outside one they set how the next call starts. Deafening mutes you too, and
  undeafening puts the microphone back as it was.
- **Settings → Calls**: the call's layout (Auto or Grid; a running call changes at once), how long you stay alone in
  a private call (3, 5 or 10 min, or Never) and the camera's quality, 720p or 1080p, from the next call. The same
  choices are in the call's own Preferences.
- **The camera at 1080p**, up to 6 Mbit/s as on the desktop, where the camera can reach it; your server's budget
  still applies. 720p stays the default: at 1080p the phone handles more than twice the pixels for the whole call,
  so it gets warm and uses more battery.
- **The share sheet's presets**, the desktop's: *Text / sharp* (up to 1440p at 30 fps), *Motion / smooth* (1080p at
  60 fps, with more bitrate) and *Low bandwidth* (720p at 15 fps); the resolution and frame rate can still be chosen
  by hand. When the server allows less than the choice would send, the sheet says so: *Limited by the server to
  2.5 Mbps*.
- **Share in one tap.** After the first share started from the sheet, the share button, the More menu's row and the
  call bar's button go straight to Android's screen recording prompt with the same choices (Android still asks every
  time). A long press on the share button, or the settings button beside the More menu's row, opens the sheet.
- **Calls without a microphone.** A refused microphone no longer ends the call: it connects and you listen. The
  microphone's button shows it is blocked; a tap asks again, or says how to allow it in the app's settings once
  Android stops asking, and allowing it during the call turns the microphone on with the mute you had chosen. On a
  device without a microphone the button says so and does nothing. On Android 14 and newer the call keeps running in
  the background without the microphone's permission.
- **Leaving when the phone drops out.** On joining, the app asks the server to take it out of the call when it stops
  hearing from it, and keeps postponing that while the call runs, as Element Call does on the desktop: a phone that
  loses its connection, or an app that is closed, no longer stays listed in the call. This needs a server with
  delayed events (MSC4140), which are sent over the homeserver's API with the session's token; other servers work as
  before.

#### Chats

- **Every picture waits in the tray.** Pictures from the keyboard (GIFs, stickers, a screenshot suggestion), pasted
  from the text field's menu or dropped on it, are copied into the app's cache at once and wait in the tray instead
  of being sent. Media shared from another app into a single chat open that chat with them in the tray and the shared
  text in the message field; shared into several chats, or plain text, they are sent at once as before.
- **The tray remembers**, per chat and thread, while you look at other chats, until the app is closed.
- **Two photos from the camera.** A second photo or video taken with the camera no longer replaces the first one
  waiting in the tray: each gets a file of its own.
- **A flat chat list.** The header of the Chats and Spaces tabs lies flat on the screen's background, without the
  gradient that showed a hard edge under the call bar.

#### The version and the repository

- **The version reads `lattice`**: `26.11.1-lattice.21`, tagged `android-v26.11.1-lattice.21`. The revision goes on
  from .20, and the version code, which has no label in it, keeps rising: 2026110141. Installs up to
  26.11.1-intercom.20 read versions labelled `intercom` alone, so this release is also published as
  `android-v26.11.1-intercom.21`: the same APK as `InterCom-Android-26.11.1-intercom.21-arm64-v8a.apk`, with an
  `android-update.json` naming that version and the real version code. They offer *26.11.1-intercom.21*, install it
  like any update and start as 26.11.1-lattice.21, which reads both labels, puts a release above its bridge and
  takes the release's notes for What's new (after an update through the bridge, from the next check). The release
  has its APK as `Lattice-Android-…` alone. The package `com.c4g7.intercom.android` and the sign-in are unchanged.
- **The repository is `c4g7-dev/Lattice`**, renamed from `c4g7-dev/InterCom` after .20: the app asks the new name and
  still accepts files under the old one, and GitHub forwards every old address. 26.11.1-intercom.14 and older accept
  only the old name and find no update since the rename: install a newer release once by hand.

#### Checks and limitations

- **Not tested on a phone.** No phone or emulator was used for any of this, and nothing was tried against a real
  server from the app: the phone tests, among them the built-in push on a phone without ntfy and YouTube in the
  mini player, are still to be done. What was checked:
  - *Link previews, the mini player and the tray:* the touched modules' unit tests, 1,422, none failing (messages
    747, 33 of them new: the rules for cards, bundled previews with an encrypted picture, the layout, the privacy
    rules, previews sent with a message and the tray; share 35; text composer 57; settings 278 and preferences 10;
    media viewer 164; app navigation 112; the mini player 16, among them the video URL rules against
    youtube.com.evil.org, http: and music.youtube.com; the gallery's encryption 3). The cards, a timeline with cards,
    the mini player and the Chat settings were drawn in Paparazzi, dark and light, and looked at. Not checked:
    playback of YouTube and Vimeo in the web view (YouTube needs a Referer naming the app, which is set as its
    documentation says), files and sent videos, dragging, a picture read back by the desktop or another phone,
    keyboard pictures, drops and shares.
  - *The built-in push connection:* 842 unit tests, 74 of them new: the ntfy stream parser on real ntfy lines, the
    backoff with 429 and Retry-After, topics and server addresses, the subscription with dedupe and `since`, the HTTP
    subscriber against a stand-in server, the connection through network loss and change, the registrar, the push
    handler, which provider is chosen with and without a distributor app, the troubleshooter's fix and checks, and
    the settings. Android lint on the new module; the settings drawn in Paparazzi. Not checked: a phone without
    ntfy receiving a push, the connection over hours, and phones that stop apps in the background.
  - *The homeserver's own ntfy:* the push connection's 99 tests, push 362, preferences 290 and Konsist 50, passing,
    among them reading `io.lattice.push` (https only; no paths, users, queries or fragments), the order of choice,
    the move of a server set before, the fallback to ntfy.sh when refused, unreachable or without a gateway, the
    daily retry, no moving through outages, and a changed or removed key; the *Push server* row drawn dark and
    light. Lattice Server's side is in the server's tests (see the desktop's notes). Not tried: a phone registering
    with Lattice Server's ntfy found through `.well-known`, the move from ntfy.sh to it, a private Lattice ntfy with
    the new rule, the retry a day later, and two accounts on different homeservers at once.
  - *Read elsewhere:* 484 unit tests, 45 of them new: the badge push exactly as Synapse sends it, an unread count
    of 0 dismissing all but fresh notifications and missed calls, the sweep and its rules (stale, unknown, unread,
    mentioned and marked-unread chats kept), the timestamps, and the watch while syncing.
  - *The welcome screen:* 55 new tests (the event against the spec's example and every invalid case it names, the
    account data, the reading from the homeserver against a stand-in client, which spaces are welcomed, the sheet's
    presenter, the space's screen); the sheet drawn in Paparazzi in four states, dark and light. Not tried with a
    welcome screen made on the desktop.
  - *Invite links:* 86 new unit tests, all passing (pasted links, links in messages and `lattice://`; every answer of
    the service as built, its errors and the one-line messages; discovery; the link choices and their store; the
    helper account; Invite friends in 15 cases, Join in 10; and the token rules: nothing sent before Join, then an
    OpenID token for the link's own service only, never reused for another; the session's token only for the
    homeserver's own origin, renewed once on 401; a service on another origin counted as none; the Join screen's
    line for another server), with spaces 108, home 177, room details 94 and app navigation 114; Invite friends drawn
    in 14 states, Join in 9 and with a link of another server, and the new menu on both tabs, dark and light, and
    looked at. Not tried: anything against a real server or on a phone, among them
    `lattice://` from the browser's invite page, Copy and Share, Turn on with the real helper account, and a join end
    to end against Lattice Server, a user of another server included.
  - *Calls:* the call library's 691 unit tests; in the app, native calls 30, settings 283, Matrix 399, home 177 and
    timeline 752, with the new previews drawn (the chat and space lists under the call bar, the Settings sections,
    the call tiles). Not tried: a call between two phones with any of it, 1080p's heat, and leaving on a dropped
    connection against a server with delayed events.
  - *The version label:* the updater's 155 tests, among them what .15 to .20 make of a bridge by their own rules; the
    release script's version checks and files on stand-in builds. Not tested: an update from .20 through a published
    bridge.
  - Code checks: ktlint, detekt and Konsist on the touched modules; the debug app compiles.
- Known limitations: the welcome screen cannot be set up on Android, and a space's invite links cannot be listed,
  revoked or turned off there (that is the desktop's Space settings → Invites). A `lattice://` link received with no
  account signed in is not kept through the login, the invite screen's search field does not carry what was typed,
  and a `matrix.to` address opens the room's preview with its own Join. Replies, edits and messages in threads are
  sent without link previews (the SDK cannot add them there yet), a hidden card shows again after the app restarts,
  a sent video moved into the mini player starts again from the beginning, and a card's video plays only in the
  mini player, not in the card. The built-in push connection keeps one notification while it runs, and on phones
  that stop apps in the background it may need the battery exemption. A space joined on another device while this
  version first starts, before its first sync, may count as welcomed. The welcome screen's and the invite
  service's requests go out with Android's own HTTP client, as the roles' do, so they do not follow the app's
  proxy setting. Leaving on a dropped connection needs MSC4140 on the server. The server's budget for calls still
  counts the people in the call when a share starts or the camera is first turned on (26.11.1-intercom.19).

## 1.12.36-intercom.20

![Top left, the member list of dev-talk: "Admin — 1" with Ada in red, "Moderator — 1" with Dee Marlow in green, then "Members — 4": Ben in a purple made lighter to read, Cy and Finn in blue, and Eli, who has no role, in the list's own colour. In the middle, the timeline of dev-talk with each sender's name in their role's colour. Top right, Dee Marlow's profile: the name in green, the chips Moderator and Regulars under it, and a Roles section with a checkbox per role, Moderator and Regulars ticked. Below, Harbour's settings → Roles: Admin, Moderator, Regulars, Night owls and Bots in rank order, each with its dot, Display separately (ticked for Admin and Moderator), its number of members, and buttons to edit and delete it, under Create role](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.36-intercom.20/docs/images/roles.png)

<sub>The real member list, timeline, info panel and settings with made-up people on example.org.</sub>

### Highlights

- New · **Roles with colours.** A member's name takes the colour of their highest role, in the chat, the member list and their info.
- New · **Roles as groups in the member list.** Roles shown separately list their members under a heading like "Admin — 2".
- New · **Roles in the space's settings.** Create, colour and order roles, and give them from a member's info or right-click menu.
- Improved · **What's new, redesigned.** A picture, the highlights under New, Improved and Fixed, and the full notes one click away.

### Details

- **Roles with colours**, like Discord's: a name, a colour, a rank, and whether the role is
  displayed separately in the member list. A role only gives a colour and a place in the list; it
  grants nothing, and permissions stay the power levels under Roles & Permissions. A space's roles
  apply to the space and its rooms; a room that belongs to no space can have its own. The roles
  live in the space's state, `io.lattice.roles`, and who has which in
  `io.lattice.member_roles` (one event per member, state key `_@user:server`), so the Android app
  (26.11.1-intercom.20) shows the same.
  - **A member's colour** is that of their highest role that has one, in the sender names of the
    timeline, in the member list and in their info panel. Members without a coloured role keep
    Element's colour. A colour that would be hard to read on the theme (below 3:1 against its
    background) is drawn lighter on the dark themes and darker on the light ones, in steps of 2 %
    lightness, until it is readable; what is stored is never changed.
  - **The member list** shows each role displayed separately as a group of its own, in rank
    order, under **Admin — 2**; a member is listed once, under their highest such role, and
    groups nobody is in are left out. The other members follow under **Members — 12**, the
    invited after them as before.
  - **A member's info** shows their roles as chips under their name, in rank order.
  - **Space settings → Roles** (and Room settings → Roles for a room that belongs to no space),
    for those the power levels let send `io.lattice.roles`: the roles in rank order, to drag or
    to move with the arrow keys on their handle; **Create role** with a name, a colour from 12
    swatches readable on both themes, a colour of your own (`#rrggbb`) or none, and **Display
    separately**; editing, and deleting after a confirmation (who had the role keeps the
    assignment, which is then ignored). A role's page lists its members, with a button to take
    the role away, and **Add members** searches the space's joined members.
  - **Giving roles**: for those the power levels let send `io.lattice.member_roles`, a member's
    info has a **Roles** section with a checkbox per role, and right-clicking a member in the
    member list opens a menu with the same checkboxes.
  - Without roles nothing changes: no event, no group, no chip, no tab content, and the names keep
    their colours. Which roles apply is worked out once per room and kept until one of the two
    events, the room's parents or the spaces you are in change, so a long timeline costs one
    lookup per name.
- **What's new looks like a changelog.** After an update the dialog opens with the release's
  picture across its top, **What's new** with the version and the day it was published
  (*1.12.36-intercom.20 · 5 December 2026*), and the release's highlights under **New**,
  **Improved** and **Fixed**, each heading in its own colour (the accent, a calm green, a warm
  amber) and each item a short title in bold with one sentence under it; sections with nothing in
  them are left out. The picture is the first one of the release's notes, built into the app from
  `docs/images` when the desktop app is built, so nothing is loaded from the network; a build
  without it, and an update that is only offered, show a band with Lattice's mark instead.
  Releases the update skipped are rows under it, **Also in 1.12.36-intercom.19 ›**, that open to
  their own items. At its foot, **Full release notes ›** opens the newest release on GitHub and
  **Got it** closes it, as do Escape and the close button over the picture; it scrolls within its
  frame and never grows past 80 % of the window. The notes say what to show in a
  `### Highlights` list of lines like `- New · **Roles with colours.** Names take the colour of a
  member's highest role.`; everything from `### Details` on is left to the full notes. Notes
  without highlights, every release up to .19, show the bold lead and first sentence of each
  bullet under **What changed**. The update card's line is the first highlight. The day comes
  from GitHub with the releases, so the first What's new after updating from .19 can be without
  it.

Checked: the web app's tests in the folders Lattice touches (3,037 of 3,038; the one that fails,
the Voice & Video tab of the user settings, fails the same way on 1.12.36-intercom.19), among them
198 new ones for roles: the reading of both events with every invalid case (ids, names, colours,
`hoist`, more than 50 roles, a second entry of an id, unknown fields), which roles apply (the
room's own, the canonical parent, the first parent by room ID in plain order, a parent not
joined, not a space or without `via`, none), the colours and their adjustment for each theme, the
grouping, what is written (the exact content, unknown fields and role ids kept, `{"roles": []}`
for the last role, the state key with its underscore), the store's caching and what it follows;
and 20 new ones for What's new: which picture is shown (the release the app was built for and the
file its notes name, nothing else), the day in English, American English, German and a language
the browser does not know, the rows of skipped releases, Escape, Got it and Close. The components'
tests (143 files), among them 31 new ones for the Roles tab, the checkboxes, the menu, the chips
and a name in a role's colour on each theme, and 23 new ones for reading highlights (each
category, lines not in the form, a wrapped line, `### Details` and everything after it never
shown, the fallback cut to its first sentence). The desktop's (614), among them the build's step
that picks the picture, on made-up changelogs and on the real ones of .19, .18 and .13. The
typechecks of the web app, the components and the desktop, oxlint, oxfmt and the strings through
pnpm i18n. The picture above is the real member list, timeline, profile and settings, and
What's new in the docs is the real dialog, drawn in Chromium against a made-up homeserver. Not checked: nothing was sent to a real server
(the writes were checked against a stand-in client), dragging was checked with synthetic events,
not a mouse, and the app was not started, so What's new was not seen after a real update.

## Android 26.11.1-intercom.20

| Names in their roles' colours | Hoisted roles in the member list | A member's roles on their profile |
| --- | --- | --- |
| ![A conversation under Today: Ada's name in red (Admin), Bruno's in green (Moderator, above his Regulars), Dmitri's in blue (Regulars), Elif's in a navy made lighter to read on the dark theme (Night owls), and Fiona's, who has no role, in Element's orange for the user ID](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.20/docs/images/android-roles-timeline.png) | ![The People screen: 1 Invited, Hana in blue; Admin — 1, Ada in red; Moderator — 2, Bruno and Chiara in green; then 3 People, Dmitri in blue first](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.20/docs/images/android-roles-member-list.png) | ![Bruno's profile: the name in green, under his user id the chips Moderator (green dot), Regulars (blue), Night owls (navy made lighter) and Event team (grey dot, no colour), then Verified](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.20/docs/images/android-roles-profile.png) |

<sub>Drawn from the app's own previews, with made-up people of example.org in a made-up space with five roles.</sub>

### Highlights

- New · **Roles with colours.** Names take the colour of a member's highest role, as on the desktop.
- New · **Roles in the member list.** Roles shown separately get a group of their own, like "Admin — 2".
- New · **Roles on profiles.** A member's roles appear as chips under their name.
- Improved · **What's new, redesigned.** A picture, the highlights under New, Improved and Fixed, and the full notes one tap away.

### Details

`android-v26.11.1-intercom.20`, based on Element X Android 26.11.1. Call library 0.1.2-intercom.10, RTC core
0.5.0-intercom.5, as in 26.11.1-intercom.19.

- **Roles with colours**, as on the desktop, shown only: roles are made and given on the desktop. A space's
  `io.lattice.roles` lists its roles in rank order, each with a name, an optional colour and *Display separately*
  (hoist), and `io.lattice.member_roles` gives each member theirs. They are read exactly as the desktop reads them:
  only the first 50 entries, an entry with a bad id, name, colour or hoist dropped, the first of two with one id
  kept, unknown role ids in a member's list ignored. The roles of a room are the room's own, else those of its
  canonical parent space, else those of the first joined parent space by room ID that has roles. A parent space
  counts only when you have joined it and the link (the room's `m.space.parent` or the space's `m.space.child`)
  names at least one server in its `via`.
- **A member's name in the colour of their highest coloured role** in the timeline, the member list and their
  profile. A colour that does not reach 3:1 against the theme's background is made lighter (dark theme) or darker
  (light theme) in small steps of lightness until it does; the colour in the event is never changed. A member
  without a coloured role keeps Element's colour (from the user ID in the timeline, the text's colour in the list).
- **Hoisted roles are groups of their own in the member list**, in rank order, each headed *Admin — 2*. A member
  appears once, under their highest hoisted role; everyone else stays under *Invited* and *People* as before, a
  search narrows the groups too, and a group nobody is in is not shown.
- **A member's roles as chips on their profile**, in rank order, each with a dot in the role's colour (grey for a
  role without one), under the user ID.
- **How the app gets them.** The sync of Element X cannot be asked for other state events than its own, so the
  roles are read from your homeserver with the session's token: the room's `io.lattice.roles`, then, for a room
  without its own, the same for its parent spaces in the order above, and then the state of the room that has the
  roles, once for all the rooms of that space. They are read when a room, its member list or a member's profile is
  opened, every two minutes while it is open, and at once when the sync brings a change of them to the phone; they
  are kept in memory, per space, for the rest of the session. The room list reads nothing and the timeline does not
  wait for them. In a room whose spaces have no roles nothing changes.
- **What's new looks like a changelog**, as on the desktop. After an update the dialog opens with the
  release's picture across its top, built into the app from `docs/images` when the app is built (nothing is
  loaded), **What's new** with the version and the day it was published, and the release's highlights under
  **New**, **Improved** and **Fixed**, each heading in its colour and each item a short title with one sentence
  under it. Releases the update skipped are rows, **Also in 26.11.1-intercom.19 ›**, that open to their own
  highlights; **Full release notes ›** opens the release on GitHub, and **Got it**, the close button, Back or a
  tap outside close it. It scrolls inside a card of at most 480 dp, and TalkBack reads its headings as headings
  and the picture by its description. Notes without highlights, every release up to .19, show the lead and first
  sentence of each change under **What changed**. The update offer shows the first three highlights of the
  release it offers and **What's new ›**, which opens the same dialog over it, with Lattice's mark instead of a
  picture, as that release is not installed yet; closing it goes back to the offer.
- **Not tested on a phone.** The timeline, the member list and a profile were drawn in the test environment's
  renderer (Paparazzi) from the app's own previews, in the dark and light themes, and the pictures were looked at.
  The reading of the events is tested against the spec's example and every invalid case it names, the choice of
  the space against made-up parents (the room's own roles, the canonical parent before a parent earlier by room ID,
  a canonical parent not joined skipped, a link without a via), the colours against the 3:1 rule on both themes for
  a grid of colours, the groups and chips through the screens' presenters, the reading from the homeserver against
  a stand-in server (a refused token renewed once, a room without the event, an answer that is not JSON), what was
  known kept when a request fails, and the timing against a test clock: 65 new tests. Nothing was tried against a
  real server or with roles made on the desktop. The chat screen's unit tests (714) pass as before.
  What's new is tested in the update feature's 147 tests: the reading of highlights against the desktop's
  cases (16; wrapped lines, the fallback and its cut at 200 characters, `### Details` never shown), the day (4),
  which picture is shown (3), the dialog's content (3), which releases are shown (15) and the presenter (13, 4 of
  them new); the build's step against a made-up changelog (the picture of the right section, not one in a code
  block, and nothing, with the build going on, without a changelog); and the dialog was drawn in Paparazzi in four
  states, dark and light, and looked at. It was not seen in a real window on a phone or after a real update.
  Code checks: ktlint, detekt, Konsist (50); the debug app compiles.
- Known limitations: roles cannot be made or given on Android in this release. The first time a room is opened
  after the app starts, names show in Element's colours until the roles have been read. The colour does not reach
  the room list, mentions or the voice channels' rows. The requests go out with Android's own HTTP client,
  as the room creation of earlier releases does, so they do not follow the app's proxy setting.

## 1.12.36-intercom.19

![Left, the call's share dialog: Text / sharp chosen, resolution 1440p, under Advanced a custom bitrate of 12 Mbps, and at its foot "Text / sharp · 1440p · 30 fps · No audio" with "Limited by the server to 5 Mbps" under it. Right, the connection card over the user panel: Good, ping 30 ms with its graph, packet loss, jitter, server sfu.example.org, UDP, end-to-end encryption, the microphone, the screen share at 2560×1440 · 30 fps · 4.9 Mbps, then "Screen share limited by the server to 5.0 Mbps" and "Camera limited by the server to 5.0 Mbps"; under it Voice connected in Lounge with the camera on and Stop sharing, and Ada, online](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.36-intercom.19/docs/images/server-budget.png)

<sub>The real dialog and card with made-up figures: a call of five on a server with 20 Mbit/s for calls.</sub>

- **Based on Element Web 1.12.36 and Element Call 0.29.0.** Among upstream's changes: document
  previews are out of Labs, the logout dialog checks a recovery key without leaving it, a call
  can be joined again after a reload, and the new timeline (Labs) has keyboard navigation and its
  own way to jump to an event. Lattice handed RoomView's shortcuts to the new timeline its own
  way; it now uses upstream's, and Escape, Shift+PageUp, PageUp and PageDown, Ctrl+Home and
  Ctrl+End do what they did in .18. Element Call 0.29.0 opens the camera in the lobby at the
  resolution the call sends, 1080p in Lattice, so it is not opened a second time on joining;
  when a picked microphone or camera is gone, only that one falls back to another device, and a
  device switch in the call that fails goes back to the device the track had.
- **The server's budget for calls.** Lattice Server publishes in its `.well-known/matrix/client`
  how much it can send to calls, 80 % of its uplink:
  `"io.lattice.media": { "server_egress_budget_mbps": 20 }`. Lattice reads it and holds the
  screen share and the camera's full layer each to the budget divided by the people watching
  (everybody in the call but you): with 20 Mbit/s and five in the call, four watch, so 5 Mbit/s.
  It never goes below 1.5 Mbit/s for 1080p (0.67 for 720p, 2.67 for 1440p), and never above what
  you chose: it only ever lowers, a custom bitrate included. It follows people as they come and
  go; the frame rate is left as it is. The share dialog says **Limited by the server to 5 Mbps**
  under its summary when the budget would hold the share back with the people in the call now,
  and the connection card says **Screen share limited by the server to 5.0 Mbps** and **Camera
  limited by the server to 5.0 Mbps** under its figures while it does. A server that publishes
  no budget, or something that is not a number from 0.001 to 100 000 (a string, zero, a negative
  or absurd number), changes nothing: the call keeps the budget of its own configuration, 300
  Mbit/s for the server's uplink of which 80 % is shared between the viewers of an automatic
  share, as in .18.

- **Lattice Server**, your own server for Lattice on one Linux machine
  ([server/README.md](https://github.com/c4g7-dev/InterCom/blob/v1.12.36-intercom.19/server/README.md)):
  `server/lattice-server install` asks for the domain, the admin, how people sign up (invite
  codes, open or closed), federation and the extras, makes every secret on the machine, prints
  the DNS records and ports, and brings up Synapse, Matrix Authentication Service, LiveKit with
  its token service, Traefik with TLS and HTTP/3, and as chosen ntfy for push, Element Web, an
  admin interface, a moderation bot and TURN. It publishes the call budget above and the call
  transport the Android app's native calls need. Only the official upstream images are used,
  pinned in `versions.env`: `check-updates` says what is new, `update` takes a dump of the
  databases, moves the pins, restarts and runs the doctor, `rollback` goes back;
  `timer enable` checks weekly, and with `--auto-patch` installs fix releases on its own and rolls
  back by itself when the doctor finds something that worked before broken. `server/doctor
  example.org` checks any server from outside the way Lattice needs it (well-known, client and
  federation APIs, sign-in, the call transport and its token, TURN, push), and `--deep` with an
  access token gets a call token and opens the SFU's WebSocket. Accounts and invite codes go
  through the authentication service's admin API, so no password is ever on a command line. For
  [matrix-docker-ansible-deploy](https://github.com/spantaleev/matrix-docker-ansible-deploy),
  `server/lattice-playbook` writes Lattice's settings into its inventory instead (the playbook is
  a submodule pointing at upstream). Tried on this machine with every option on, on a made-up
  domain: the doctor 25 of 25 (30 of 30 with `--deep`), sign-up with an invite code, backup,
  update, rollback, restore, and an automatic update rolled back on purpose; not tried: Let's
  Encrypt, the weekly timer, a call with real media, federation and the playbook route.

Checked: the call's unit tests (1,676; 1,614 before the merge), among them the budget's arithmetic
and its URL parameter with bad values (words, signs, exponents, zero, absurd numbers), the camera
held to the budget in a call of three and never raised, and the share dialog's line; the web app's
tests in the folders Lattice touches (2,535; 2,481 before), among them the reading of the
well-known (a string, zero, a negative or absurdly high number, no key) and the widget's URL; the
components' (1,285), among them the connection card's two lines, and the desktop's (602); the
typechecks, oxlint, the call's knip and translations, and the components' strings through pnpm
i18n; the embedded call and the web app built for production, with the budget's parameter and the
new lines in them (the desktop app was not packaged); the dialog and the card drawn in Chromium
for the picture. Not checked: no call was made (no LiveKit here), so the budget was not seen
holding back a real share or camera, and what the SFU sends was not measured; the app was not
started. A call made through Element's React component (Labs, *Render Element Call as a React
component instead of a widget*) uses Element's published component 0.28.2 and does not get the
budget. The Android app reads it too, in its native call (26.11.1-intercom.19).

## Android 26.11.1-intercom.19

| The server's budget on the connection's card | Who is in a space's voice channels |
| --- | --- |
| ![The call's connection card: Good with three green bars, ping 30 ms with a graph of the last minute, packet loss, jitter, server, encryption, the video codec, the camera at 1280×720 · 30 fps · 2.4 Mbps and the screen share at 1920×1080 · 30 fps · 2.4 Mbps, then "Screen share limited by the server to 2.5 Mbps" and "Camera limited by the server to 2.5 Mbps"](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.19/docs/images/android-server-budget.png) | ![A space's screen under Voice channels: Lounge, with a green speaker, and under its name Ada speaking in a green ring, Bob sharing his screen (LIVE) and muted, Charlie muted and deafened; then Music, not joined, with Join](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.19/docs/images/android-space-voice-channels.png) |

<sub>Drawn from the app's own previews, with made-up people and figures: a call of nine on a server with 20 Mbit/s for calls.</sub>

`android-v26.11.1-intercom.19`, based on Element X Android 26.11.1. Call library 0.1.2-intercom.10, RTC core
0.5.0-intercom.5, as in 26.11.1-intercom.18.

- **The server's budget for calls**, as on the desktop. Lattice Server publishes in its
  `.well-known/matrix/client` how much it can send to calls:
  `"io.lattice.media": { "server_egress_budget_mbps": 20 }`. The native call reads it once per
  call, with the session's client, from the host of your server name, and holds the screen share
  and the camera's full layer each to the budget divided by the people watching (everybody in
  the call but you): with 20 Mbit/s and nine in the call, eight watch, so 2.5 Mbit/s. It never
  goes below 1.5 Mbit/s for 1080p (0.67 for 720p, 2.67 for 1440p), and never above what would be
  sent without it: it only ever lowers. The frame rate is left as it is. The connection card says
  **Screen share limited by the server to 2.5 Mbps** and **Camera limited by the server to 2.5
  Mbps** under its figures while it does. A server that publishes no budget, or something that
  is not a JSON number from 0.001 to 100 000 (a string, zero, a negative or absurd number), or a
  well-known that cannot be fetched, changes nothing.
- **A space's screen lists who is in each voice channel** (Labs → *Voice channels*), under the
  channel's name, as the room list does and from the same source, so with the same names and, in
  a native call, the same green ring, crossed microphone, **LIVE** and crossed headphones. The
  speaker of the channel you are in is green.
- **Not tested on a phone.** The card and the space's screen were drawn in the test environment's
  renderer (Paparazzi) from the call library's and the app's own previews, in the dark and light
  themes, and the pictures were looked at. The budget is tested as arithmetic (the division by
  the people watching, the floor at four picture sizes, a grid of bitrates, sizes, people and
  budgets where it never raises anything, LiveKit's own bitrate for the camera), through the
  call's controller against a fake RTC session (the budget following people as they join and
  leave, a failing, slow or invalid budget changing nothing, the camera waiting for it, the
  card's lines) and the well-known against made-up JSON (bad values, a missing key, not JSON,
  ports and IPv6 in the server name) and a stand-in client. Who is in a space's voice channels is
  tested against a stand-in for the room list's source and made-up room states. A call against a
  real server publishing a budget, with people coming and going, was not tried, and what LiveKit
  really sends under the cap was not measured. Code checks: ktlint, detekt, Konsist; the debug
  app compiles.
- Known limitations: the RTC core sets a track's encoding only when it publishes it and has no way
  to change it afterwards, so the budget counts the people in the call **when the share starts,
  or when the camera is first turned on** in the call; the desktop follows them as they come and
  go. A share started again takes the new count. Following them in a running share needs a change
  of the core (setting the sender's encoding on a published track), planned for a later core. The
  WebView call (Labs → *Native calls* off) does not read the budget, and the share sheet has no
  *Limited by the server* line as the desktop's share dialog has. The space's screen knows who is
  in a voice channel only once you have joined it; a voice channel you have not joined still
  opens its preview there.

## 1.12.35-intercom.18

![Settings → Voice & Video: Input mode with Voice activity chosen, Input sensitivity with "Automatically determine input sensitivity" on and a level meter, green, with the line where the microphone opens, and Noise suppression Off, Standard and Strong](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.18/docs/images/voice-settings.png)

<sub>The real settings with a made-up account.</sub>

- **Voice activity or push to talk.** Settings → Voice & Video and the call's audio settings
  have the same voice settings, kept in one place: a change in one shows in the other and
  applies to a call that is on.
  - **Voice activity** (the default) sends the microphone only while you speak. It opens on the
    first loud 2.5 ms of a word without holding anything back, and stays open 220 ms after it,
    so that neither the start nor the end of a word is cut. **Automatically determine input
    sensitivity**, on by default, puts the threshold 14 dB above the room's noise and follows
    it; turned off, a slider under the meter sets it. The meter shows the microphone's level, the
    threshold and, in green, when the voice goes through. While the microphone is closed the
    call sends digital silence, so nobody hears the room and the ring of who speaks follows the
    voice.
  - **Push to talk** sends the microphone while you hold a key or a mouse button (the middle or
    a side button), recorded in the settings. A **release delay**, 200 ms at first and up to a
    second, keeps the end of the last word; two short sounds of Lattice's own, a rising and a
    falling glide, on the call's speakers, say when the microphone opens and closes (they can be
    turned off). It never unmutes: muted or deafened, the key sends nothing and plays nothing.
  - The key works while Lattice has the focus, in the call and around it; a key that types is
    left to a text field that has the focus, and the key is let go when the window loses it. For
    a key that works in every window, the compositor runs `intercom --ptt-down` when it goes down
    and `intercom --ptt-up` when it comes up; in Hyprland:

    ```ini
    bind  = , mouse:276, exec, intercom --ptt-down
    bindr = , mouse:276, exec, intercom --ptt-up
    ```

    Each command says when it was started, so that on a quick tap a release that arrives
    before its press is not undone by it. Electron's global shortcuts cannot tell a key being let
    go, so there is none for push to talk: on Windows it works while Lattice has the focus.
- **Noise suppression Off, Standard or Strong.** *Standard* is the browser's own, as before.
  *Strong* is RNNoise 0.2, which takes out keyboards, fans and voices in the background. It runs
  in a worker of its own beside the voice activity gate, and only *Strong* adds delay: RNNoise's
  own 20 ms. Without it each 10 ms of sound is sent as it comes, 0.2 ms later (measured; the
  usual way, through an AudioWorklet, would have added 20 ms to every voice). It takes about a
  tenth of one core. *Strong* needs the microphone at 48 kHz, which the browser delivers whenever
  echo cancellation is on; otherwise the browser's suppression runs and the settings say why.
  Element's noise suppression switch, which never reached the call, is gone into these settings;
  voice messages follow the choice. In a browser that cannot process the microphone (Firefox,
  Safari) the call sends it as it is, and its settings say so.
- **Toasts go under a dialog or menu of the call**, the known issue of 1.12.35-intercom.17. While
  the call's share dialog, its settings or one of its menus has the window, a toast is under it,
  as under the app's own dialogs, and over the call again once it closes.
- Started in the tray at login, Lattice stays there when it installs an update on launch; up to
  .17 it came back with its window open.

Checked: the call's unit tests (1,614) and browser tests (13), among them the voice pipeline on
real tracks in Chromium: the microphone passed through untouched with the gate open and as
silence on every channel while it is closed, 0.2 ms added (at most 0.6 ms) measured by clicks on
both tracks, RNNoise loaded and running at 48 kHz on about 10 % of a core and refused at
44.1 kHz, push to talk silent and then sending, stopped cleanly while still starting; the built
embedded call's worker and RNNoise in Chromium (a beep at −54 dB came out at −80 dB with
*Strong*, unchanged without it); the web app's tests in the folders it touches (1,640; the notification settings' test had
lacked a stand-in for moving the read marker since .17, and has it now) and the desktop's (577); the typechecks, oxlint, knip and the call's translations; the toasts
drawn with the built theme in Chromium, over a call, under its dialog while it has the window
(and over it with the order of .17), over it again once it closes; both voice settings rendered
in every state, the slider's thumb on the meter's line within 1.5 pixels. Not checked: the app
and the Windows installer were not started, so RNNoise and the worker were not loaded from the
app's own `vector://` and `--ptt-down`/`--ptt-up` did not reach a running Lattice; no call was
made (no LiveKit here), so the processed microphone, the ring of who speaks and push to talk were
not tried in a call; nothing was listened to: RNNoise's sound, robotic artefacts, the words' ends
and the push to talk sounds are to be heard; how fast a press from the command line arrives (it
starts a second process) was not measured; `bindr` on a mouse button was not tried in Hyprland;
Firefox and Safari were not tried.

## Android 26.11.1-intercom.18

| Calls in the timeline | The connection's card | A focused tile | Voice channels (Labs) |
| --- | --- | --- | --- |
| ![Call tiles in a chat: a running call with its people, its clock and Join; Call ended · 6 s; Missed call with Call back](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.18/docs/images/android-call-tiles.png) | ![The call's connection card: Good with three green bars, ping 30 ms with a graph of the last minute, packet loss, jitter, server, encryption, the camera's and the screen's size, frame rate and bitrate](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.18/docs/images/android-connection-card.png) | ![A call of six: Bob's tile large under the top bar with a grid button and a fullscreen button in its corner, the others in a strip of three under it](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.18/docs/images/android-tile-focus.png) | ![Voice channels in a space: Text channels general and announcements; Voice channels Games with Dana, Lounge green and Connected with Alice speaking, Bob sharing his screen (LIVE) and muted, Charlie muted and deafened, and Music, empty](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.18/docs/images/android-voice-channels.png) |

<sub>Drawn from the app's own previews, with made-up people and text.</sub>

`android-v26.11.1-intercom.18`, based on Element X Android 26.11.1. Call library 0.1.2-intercom.9, RTC core
0.5.0-intercom.5, as in 26.11.1-intercom.17.

- **A call is one tile in the timeline**, as on the desktop: who started it, the people in it
  and its running time with **Join** while it runs (*In call* when you are in it); afterwards
  *Call ended* with how long it took ("6 s", "4 min", "1 h 12 min"), *Missed call* with **Call
  back** or *No answer* for a ring nobody took, or *Call declined*. A ring that is still
  ringing says *Ada is calling* / *Calling…*. Two announcements of the same call (same room and
  caller, within 30 seconds) make one tile. The tile learns what became of the call from the
  call membership events of the loaded history, which have no rows of their own; a day that
  had nothing but them loses its date separator.
- **Uploads say how far they are, and a failed one can be sent again on its own.** In the
  tray above the message field each card shows its percentage (*42%*) with a bar, and a failed card
  has its own retry button (on the picture, or in the file's icon), which sends that one and
  leaves the draft as it is. In the timeline a picture or video of yours that is on its way
  shows its progress over it and a **Retry** pill when it failed; a file shows a ring, or a red
  retry in its icon's place. A retry after a network failure sends again at once; other
  failures open the dialog that explains them.
- **Signal bars in a call**, beside the call's name: three green, two amber or one red, from
  the ping and the packet loss with the desktop's limits (good under 120 ms and 2 %, fair
  under 250 ms and 6 %), one red while your media reconnects. A tap opens **the connection's
  card**: the ping with a graph of the last minute (a finger on it reads a second off) and the
  average, packet loss and jitter of what you receive, the server, the encryption, the video
  codec, and the size, frame rate and bitrate of your camera and your screen, with a note when
  the network or the phone holds them back. The ping is a TCP handshake with the call's server
  (the SFU the room's transport names, else its token service): every five seconds while the
  call is on screen, every second while the card is open, never while it is minimised.
- **Focus a tile**: from three tiles on, a tap on a tile shows it large with the others in a
  strip, under it (three to a row) or, held sideways, in a column beside it. A tap on a tile of
  the strip focuses that one; a tap on the focused tile hides the controls as before. In its
  corner, with the controls, **fullscreen** and **back to everyone**; Back does the same, after
  leaving fullscreen first. A double tap still goes straight to fullscreen. A shared screen
  is an ordinary tile of the strip while another tile is focused.
- **Back in a call** leaves fullscreen, then a focused tile, and only then minimises the call.
- **Deafen in the minimised call's bar**, beside the microphone, as the desktop's user panel
  has them side by side while in a call. The bar is a phone's *Voice connected* strip: the
  microphone, deafen, the room (a tap goes back to the call) and leave.
- **Voice channels**, as on the desktop, in Labs (*Settings → Labs → Voice channels*, off by
  default). A call room (`org.matrix.msc3417.call`, and Element's video rooms) is a voice
  channel: a speaker where a room has its avatar, green while you are in its call, and under it
  the people in the call, each with their avatar and name, as they join and leave. While you
  are in the call too: a green ring for who speaks, a crossed microphone for who is muted,
  **LIVE** for a screen share, and crossed headphones by your own name when you are deafened.
  **One tap joins** its call without opening the room; with the native call it leaves the call
  you were in first, and tapped while you are in it, it shows the call. A long press opens the
  menu, which starts with **Open chat**. With a space chosen in the room list, its rooms are
  split into **Text channels** and **Voice channels**, under their titles, a room without an
  avatar having the desktop's `#`; the space's own screen does the same (its spaces first), and
  a tap on a voice channel you have joined there joins its call too. A space's menu has **New
  text channel** and **New voice channel** in place of *Create room*: the room is made the way
  the desktop makes it (a call room for a voice channel, the call's member events open to all,
  and every member of the space can join it), added to the space and opened, with no
  invitation step. **A voice channel rings nobody**: joining one with the native call sends no
  call notification, and a call announced in one by another client shows neither a ringing
  screen nor a notification, as on the desktop.
- **Not tested on a phone.** Everything above was drawn in the test environment's renderer
  (Paparazzi) from the app's and the call library's own previews, in the dark and light themes
  where the view has both, and the pictures were looked at; a call's screen was drawn upright
  and sideways. The call tiles are tested against made-up event JSON (rings, notifications,
  joins and leaves, a call announced twice, a missed one); a real call between two phones was
  not tried. The upload progress and retry are tested against a stand-in for the upload; an
  upload to a real server, a network that drops mid-upload and the retry after it were not
  tried. The connection's numbers are tested against made-up counters and pings; the ping
  against a real call server, and how the bars behave on mobile data or a poor Wi-Fi, were not
  tried. The focus is tested as layout arithmetic, through the screen's state (tap, double
  tap, the tile leaving, Back) and with its buttons on screen; how it feels with live video was
  not tried. Deafen in the bar is tested on the bar and through the minimised call
  to the call's controller. The voice channels were drawn in the room list (none in use,
  people in two, you in one) and on a space's screen; the room type, the creation request with
  its power levels, the quiet join, the push filter and who is in which channel are tested
  against stand-ins (a made-up creation event in the local store, a recorded request, a fake
  call controller and room list). A voice channel created on a phone and seen on the desktop,
  a join from the list with others in the call, and the list following people as they come
  and go on a real server were not tried. Code checks: ktlint, detekt, Konsist; the debug app
  compiles.
- Known limitations: the core reports only what you receive, so the card has no packet loss
  for what you send, no transport (UDP, TCP, TURN), and no microphone codec or bitrate, which
  the desktop's card has. The server is the one the room's transport names: where that is the
  token service and the SFU is elsewhere, the ping is to the token service. A call's tile
  knows only the loaded history: for an old call whose start is further back it says *Call
  ended* without its length. The desktop's *Decline* on a ringing tile is not there; the
  phone's ringing screen has it. Voice channels: who speaks, who is muted and who shares come
  from the native call (*Native calls* in Labs, on by default); with the WebView call only who
  is there shows, and a call started in a voice channel from the WebView may still notify the
  room. The space's screen does not list who is in each voice channel, and a voice channel you
  have not joined opens its preview there rather than its call. The names under a voice
  channel are the people's names in that room, read when they first appear.

## 1.12.35-intercom.17

![The update card at four widths: "Update ready" with the release on a line of its own, two lines of what is new, What's new › and the buttons Later and Update across the card; the card while downloading, with its bar and "41 % · 78 MB / 186 MB · 12 MB/s"; the same card narrower, the release wrapping; the mark with Update alone](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.17/docs/images/update-card.png)

<sub>The real card with made-up text, at 300, 300, 220 and 80 pixels.</sub>

- **The update card reads well at every width.** In a narrow room list its title, "Lattice
  1.12.35-intercom.16 is ready", was cut off after "Lattice 1.12.35-int…", the line of what is new
  after a few words, and *Later* and *Update* sat in the column of the text, beside the mark, with
  *Later* in the middle of the card. Now the head is the mark and a short title that is never cut
  off (*Update ready*, *Downloading update*, *The update failed* and so on), with the release on a
  line of its own that wraps where it must. Under it, across the whole card: the first line of
  what is new, on two lines at most, and **What's new ›**, which opens the notes of every release
  the update brings (clicking the line did that before, but nothing said so); then *Later* and
  *Update* of one width. Where the card is too narrow for both side by side, they go one above
  the other, *Update* on top; a button is never narrower than its words. A download shows its bar
  and "41 % · 78 MB / 186 MB · 12 MB/s" across the card, an error *Details* and *Retry* the same
  way.

Checked: the card's tests (27) and its view model's (13), at widths from 80 to 400 pixels in
every state, and its pictures; the typecheck of the web app and of the components; the
attachment tray's Playwright specs against a test homeserver (12, in both composers: Enter
with files and no text, the text as the gallery's caption, Escape, Backspace, pasted pictures,
a file over the server's limit, an encrypted room); a toast drawn over a running call, against a test
LiveKit server; `SHA256SUMS` of all four files; the version, the new code and the absence of
build paths in both archives. Not checked: the app and the Windows installer were not started.
Of upstream's Playwright specs next to the tray's, 11 fail with Lattice: six comparisons with
screenshots of Element's look, and five of the file panel, where a dialog stays over the room's
header; they were not looked into. Known: a toast is drawn over a dialog of the call too (the
share dialog, the call's settings), where the dialog should be on top; to be fixed.

## Android 26.11.1-intercom.17

| Attachments above the message field | Unread messages above | Far back |
| --- | --- | --- |
| ![Two pictures and a PDF as cards above the message field, the second picture with a spinner while it is sent, the others with a ✕; "Photos from Saturday" typed in the field](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.17/docs/images/android-attachment-tray.png) | ![A dark bar along the top of a chat: "12 new messages since 12:34" and Mark as read in the accent](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.17/docs/images/android-unread-bar.png) | ![A dark bar above the message field: "You're viewing older messages" and a Jump to present button; below it the same with "New messages below"](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.17/docs/images/android-jump-to-present.png) |

<sub>Drawn from the app's own previews, with made-up text.</sub>

`android-v26.11.1-intercom.17`, based on Element X Android 26.11.1. Call library 0.1.2-intercom.8, RTC core
0.5.0-intercom.5, as in 26.11.1-intercom.16.

- **The buttons of the message field are on the line of the text, now measured where they are
  placed.** 26.11.1-intercom.15 and 26.11.1-intercom.16 lifted the attachment button, the send or
  microphone button and the emoji by a distance worked out from the field's height with one line,
  measured on an earlier frame or estimated from the font size. Rendered at font sizes of 100, 115
  and 130 %, with the field as tall as its text and taller (as a phone's own font makes it),
  26.11.1-intercom.15 had them up to 9 dp below the middle of a taller field, 26.11.1-intercom.16
  up to 3 dp off with one line and 6 to 9 dp above the last of three lines. The text input now says where the centre of its last line is, read
  from the text as it was just measured, and the buttons are placed on it in the same layout
  pass: within 1 dp of the middle with one line and of the last line with more, in the plain and
  in the formatting editor. A long line that wraps grows the field to its lines and no more.
- **Pictures and files wait above the message field**, as on the desktop and in Discord. What
  is picked with **+** (gallery, camera, files) becomes a card above the field, a thumbnail for
  a picture and the name and size for any other file, each with a ✕, and you go on typing or
  pick more. *Send* sends all of it: the files each as a message, then the pictures as one
  gallery with the text as its caption; without pictures the text follows the files as a
  message of its own. A reply goes with the first message. While a card is sent it shows a
  spinner; one that fails stays, marked, and is tried again with the next *Send*; a file over
  the server's limit is marked *Too large* at once (a picture or video once it is made smaller)
  and is not sent. The room's encryption applies as to any upload. While a message is edited,
  and with Labs → *Attachment tray* turned off, an item opens the preview screen as before.
  Sharing into Lattice from another app is unchanged.
- **Unread messages above are a bar along the top**: *12 new messages since 14:32*, which shows
  the first of them, and **Mark as read**, as on the desktop. It replaces the round button with
  the chevron, and stays below the pinned messages.
- **Far back, a bar above the message field**: *You're viewing older messages* (or *New messages
  below* when some came in) and **Jump to present**, from one and a half screens away from the
  newest message or when the newest are not loaded. Closer to the bottom the round button stays.
- **Not tested on a phone.** The message field was laid out in the test environment's renderer,
  at three font sizes, empty, with one line and three, in both editors, also with a field made
  taller than its text; its tests compare the buttons with the field and with the last line to
  1 dp at seven font sizes. Phone fonts were not tried. The tray is tested against a stand-in
  for the upload (one batch for pictures with the caption, the files and then the text, a file
  too large, a failure and the retry); an upload to a real server was not tried, nor the camera.
  The bars are tested in the timeline (the text, *Mark as read*, *Jump to present*). Code
  checks: ktlint, detekt, Konsist.
- Known limitations: a card shows a spinner while it is sent, not how far it is: the upload
  reports no progress to the message field. The tray is the room's while it is open; leaving
  the room empties it. *New messages below* gives no count, which the timeline does not have.

## 1.12.35-intercom.16

- **Opening a menu or dialog in a call no longer reshuffles the call.** Since 1.12.35-intercom.14
  the call's menus and dialogs (the microphone's and camera's menus, the share dialog, the
  settings) use the whole window: the call's frame is given the window, and the call keeps itself
  in its place. But what decides the call's layout still saw the larger window: whether the call
  is a strip or a grid, how many tiles fit, where the grid starts. So the tiles were laid out anew
  while the menu was open and jumped back when it closed; in a call lower than 600 pixels, the
  usual call above the chat, the strip even became a grid. Now everything the layout reads keeps
  the call's own size while the window is lent, and the call is held in its place from the moment
  the menu asks for the window, before the frame grows, so that already the first picture of the
  larger frame has every tile where it was, and so has the first one after it. Nothing in the call
  is loaded or laid out again. A test draws a call of twelve, plays the host growing and
  shrinking the frame, and compares every picture drawn on the way with the one before.
- **The microphone's and camera's menus are tidier.** The devices sat on a lighter band of their
  own, so the space under a section's name ("Speaker") and between the sections showed as dark
  bands; they are on the menu's own background now, and the first device is closer to its
  section's name. A long device name is cut off with "…" and shown whole in its tooltip instead
  of running out of the menu or taking three lines; the list has a thin scrollbar of the menu's
  own; and the menu stays within the window, the list fading out at its lower edge while there
  is more below.
- **Mark as read keeps the "new messages since…" bar away** (labs *New timeline*). *Mark as
  read*, in the room or in the room list, moved the read receipt but not the fully read marker,
  which the bar and the line in the timeline go by: on the next visit both were back. It moves
  both now, and a *Mark as read* that failed is sent again.
- **What you have read is kept more reliably** (labs *New timeline*):
  - it is kept when Lattice quits, restarts for an update, reloads or crashes, not only when you
    go to another room, and leaving a room right after reading still marks it read;
  - messages are no longer marked read while the window is visible but not focused;
  - in a room short enough to fit on the screen, what you see is now marked read;
  - seeing a gallery marks all its pictures read, also pictures added while it is open;
  - no stray "New" line when only reactions, edits, call joins or your own messages came after
    it, and the count on the jump-to-latest button counts only messages.
- **Restart to update always restarts.** While a file was uploading or a call was running, the
  click did nothing: the page asked to stay open, and the restart was dropped. It goes ahead now;
  the upload stops and the call ends.

Checked: the call's unit and browser tests (1,541), among them a call of twelve drawn while a
menu takes the window and gives it back, picture by picture, and a low call above the chat; the
device menus in their stories (sections, a long name, many devices); the timeline's and the
notifications' tests (524), each fix with a test that failed before it; the order of the call's
frame and the window (19); the updater's tests (26), restarting while a page holds its window
open among them; `SHA256SUMS` of all four files; the version, the new code and the absence of
build paths in both archives. Not checked: the app and the Windows installer were not started;
the attachment tray's new Playwright specs were not run against a homeserver.

## Android 26.11.1-intercom.16

| The update card | When an update does not install |
| --- | --- |
| ![A dark card with the Lattice mark: "Lattice 26.11.1-intercom.14 is ready", two points of what is new, More, Later and a filled Update button; below it the same card while downloading, with a progress bar at 40 %](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.16/docs/images/android-update-card.png) | ![The card "Lattice update failed" with the hint about Samsung Auto Blocker, a filled button Open security settings, Close and Try again](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.16/docs/images/android-auto-blocker.png) |

<sub>Drawn from the app's own previews, with made-up text.</sub>

`android-v26.11.1-intercom.16`, based on Element X Android 26.11.1. Call library 0.1.2-intercom.8, RTC core
0.5.0-intercom.5. Released together with the desktop's 1.12.35-intercom.16.

- **Updating from the dialog at the start no longer ends in "The update was cancelled".** Tapping
  *Update* in the dialog that comes up when Lattice is opened could fail every time, also with
  Samsung's Auto Blocker turned off, while the same update from the settings went through. Three
  things were wrong, all in what happens when an update is asked for more than once:
  - Every new attempt threw away the attempt before it, and Android's "aborted" for the old one
    was taken for the new one's. The dialog then said the update was cancelled and offered *Try
    again*, which threw away the attempt that was in fact running, and so on. Android's answers
    are now taken for the attempt they name; an old attempt's answer changes nothing.
  - When Android asked to confirm and you came back without an answer, *Try again* started over
    and dropped the question. It now shows Android's question again. And an update that Android
    is already installing, which takes a while for a file of this size, is waited for instead
    of being called "not confirmed" after ten seconds.
  - When the app is opened it looks for releases, and an update asked for in that moment did
    not start at all: the dialog waited at "Starting the download". It now waits for the look
    and then runs. A second tap on *Update* is no longer a second update, and the dialog no
    longer goes away and comes back while the app looks.
  The dialog never did the updating: it shows what the updater does, and hiding it, or leaving
  the app, stops nothing. That is now a test. Android's status and message for every attempt
  are in the log (`adb logcat -s InterComUpdate`), with the attempt they belong to.
- **The dialog is a card in Lattice's look**, like the desktop's: dark and raised, round corners,
  the Lattice mark, "Lattice <version> is ready", the first points of what is new with *More* for
  the rest, one filled *Update* button and a quiet *Later*. While it downloads, the progress is a
  bar in the card, and *Hide* puts it away; the notification goes on showing how far it is. A
  failure, and what is new after an update, are the same card.
- **Mark as read takes the "new messages" line with it.** *Mark as read* in the chat list (press
  and hold a chat), in a chat's settings and in a notification only sent a read receipt: the chat
  stopped counting as unread, but the line above the first new message, and the button that jumps
  to it, came back at the old place on the next visit. They follow another marker, the fully-read
  marker, which stayed where it was. It now moves to the newest message as well. *Mark as read* in
  the chat itself did the opposite, the marker without the receipt, so a chat marked read away from
  its newest message stayed unread in the list; it now sends both.
- **The buttons of the message field are in the middle of the field, for real this time.** The
  attachment button, the microphone or send button and the emoji were below the middle on phones
  whose field is taller than the font size suggests, a Samsung with its own font or a larger
  font among them. The app measured the field but believed the measure only when it was close
  to what it expected, and otherwise went by the expectation. It now goes by the field as it is.
  A test lays the message field out and compares the middles of the three buttons with the
  field's, to one dp, at font sizes from 85 to 200 %, and with three lines of text with the middle
  of the last line.
- **How long you stay alone in a private call can be chosen**: in a call, settings → Preferences →
  *Alone in a private call*: 3, 5 or 10 minutes, or never. Five minutes until you choose. A
  change during the countdown starts it over.
- **Not tested on a phone.** Nothing of this release was tried on a phone before it was
  published, and the failed update of 26.11.1-intercom.15 could not be reproduced here: the
  cause was found by reading what the updater does when an update is asked for twice, and each
  of the three faults now has a test, as has the answer about a new attempt that comes before the
  app has finished handing it over. What Samsung's Auto Blocker itself answers is still not
  known. The message field's test lays it out with the fonts of the test environment, not a
  phone's: it shows that the buttons follow the field as it is laid out, not what a particular
  phone's font measures. *Mark as read* is tested against a stand-in for the Matrix SDK; that the
  server moves the marker and the chat then shows no line was not tried. What passes: the
  tests of the parts of the app this release changes (the updater, the message field, the chat
  list, a chat and its settings, notifications, calls; about 1,800), the call library's tests,
  and the code checks (ktlint, detekt, Konsist, and Android lint of the updater and the message
  field). The APK was checked for the unchanged package name, version code 2026110136 and the
  signing certificate of every release so far, so that it installs over 26.11.1-intercom.15.
- Known limitations: a refused microphone still ends the call with a way to the settings. A call
  that joins without a microphone needs another kind of background service on Android 14, and a
  mistake there stops the call from starting at all; it waits for a phone to try it on.

## 1.12.35-intercom.15

| Attachments wait above the composer | The mark while it loads, connects, and beside who speaks |
| --- | --- |
| ![Three pictures and a file as cards above the composer, each with its name, size and a button to take it out, and a line of text being typed](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.15/docs/images/attachment-tray.png) | ![The Lattice icon and its three animations side by side](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.15/docs/images/lattice-marks.png) |

<sub>The tray is the real component with made-up files; the marks are drawn from the icon set.</sub>

- **InterCom is now Lattice.** A new name and a new icon: three bars between two rows of dots on
  a near-black tile. The window, the tray, the settings tab, the update texts, the sign-in
  screen, the installer and its shortcuts say Lattice. Nothing else changes with the update: you
  stay signed in, and your settings, sessions and sound files stay where they are
  (`~/.config/InterCom`, `%APPDATA%\InterCom`). The program file is still `intercom` on Linux (a
  link `lattice` sits beside it) and `InterCom.exe` on Windows, in the same place, so launchers,
  key bindings, pinned icons and autostart go on working. Version numbers still read
  `1.12.35-intercom.N`, because every install compares them and older ones read nothing else.
  The themes are shown as *Lattice Dark* and *Lattice Light*; a theme you chose stays chosen.
- **Windows shortcuts.** The installer renames the Start menu shortcut and the desktop shortcut
  (if you kept it) to "Lattice", and the entry under *Apps* reads "Lattice". An icon pinned to
  the taskbar keeps working with the new icon; its tooltip says "InterCom" until you pin it
  anew. The installer's script was read line by line and the installer was built, but it could
  not be run where the release was made.
- **Attachments wait above the composer.** Pictures and files that you paste, drop on the room
  or add with **+** no longer open a dialog: they appear as cards above the composer, a
  thumbnail for pictures and videos, name and size for other files, and you go on typing.
  **Enter** sends them all. Pictures go as one gallery with your text as the caption; other
  files, or pictures and files together, go first and your text follows as a message. ✕ takes
  one out, **Esc** empties the tray (with an empty tray it cancels a reply, as before), and
  Backspace in an empty composer takes out the last one. While they upload, each card shows how
  far it is; one that failed stays, to be sent again or taken out. Each room and each thread
  has its own tray, kept while you look at another room and gone when the app closes. Files
  larger than the server takes are refused as before, and in an encrypted room the files are
  encrypted as before.
- **The mark moves where something is on its way**: its bars rise and fall in the small window
  of an update at the start and while the app loads and signs in; a light goes round a ring of
  dots while a call is being joined; and three moving bars stand beside the name of whoever
  talks in a voice channel's list of people. With reduced motion they stand still.
- **One notice of an update, where the call's panel is.** An update used to be told twice: by a
  toast at the top left, half of which could lie under a call, and by a bar with a blue line and
  a blue button over the user panel. Now there is one card over the user panel, drawn as the
  panel is: the mark, "Lattice … is ready" with a line of what is new, **Later** and
  **Update**; while it downloads, the same card shows the progress in a bar of its own. In a
  narrow room list it leaves out the line of what is new, and at the width of the rail it is
  the mark and the button. *Later* puts it away until the next release or the next start; the
  update button in the rail, with its red dot, stays.
- **Toasts are never under a call.** Other notices at the top left (an incoming call, a
  verification request) were drawn under the call where the two met. They are over it now, and
  dialogs and menus are over both, whichever was opened first.
- **The Expand button on a large tile works again after clicking a tile.**
- **Tray icon on Linux**: the mark alone, in white. Start with `INTERCOM_TRAY_ICON=colour` for
  the app's icon on a light panel.
- **Release files under both names.** `Lattice-<version>-linux-x64.tar.gz` and
  `Lattice-Setup-<version>-x64.exe`, and the same two as `InterCom-…`, which the updater of
  1.12.35-intercom.14 and older looks for; all four are in `SHA256SUMS`. Lattice takes the
  `Lattice-…` file and falls back to the other.
- **Ready for the repository's new name.** The releases stay at `github.com/c4g7-dev/InterCom`
  for now: older installs take files only from addresses under that name. This release also
  accepts `github.com/c4g7-dev/Lattice`, so the repository can move once installs are this new.
  The forks with the code are `lattice-element-web`, `lattice-element-call` and so on already.

Checked: the unit tests of the updater (both file names, both repository names), of the update card (Later, the line
of what is new, the progress), of the order in which toasts, calls and dialogs are drawn, of the tray
(what Enter sends for pictures, files and both, removing, the size limit, progress, one tray
per room and thread) and of the marks; the desktop, call and web test suites that the changes
touch; `SHA256SUMS` on a fresh download of all four files; the version, the name and the
absence of build paths in both archives. Not checked: the app and the Windows installer were
not started, so the renamed shortcuts, the tray icon and the keyring on Linux are verified by
reading the code only; the tray was not driven end to end against a homeserver (its Playwright
specs were updated but not run); in the labs rich-text composer, Enter with files and no text
is untested (the send button works).

## Android 26.11.1-intercom.15

| The new icon | Alone in a call | Loading |
| --- | --- | --- |
| ![The Lattice icon as a launcher icon, round, and as a themed icon: three bars between two rows of dots](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.15/docs/images/android-lattice-icon.png) | ![A call with the notice "You're alone in this call · disconnecting in 5:00" and the buttons Stay and Leave now; the camera button carries a red badge](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.15/docs/images/android-call-alone.png) | ![The loading animation standing still, dark and light, and below it the ring of dots of a connecting call and the bars of somebody speaking](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.15/docs/images/android-lattice-loading.png) |

<sub>The icon is drawn from the icon set, the rest from the app's own previews, with made-up people.</sub>

`android-v26.11.1-intercom.15`, based on Element X Android 26.11.1. Call library 0.1.2-intercom.7, RTC core
0.5.0-intercom.5. Released together with the desktop's 1.12.35-intercom.15.

- **InterCom is now called Lattice.** The app has a new name and a new icon: three bars between
  two rows of dots, on near-black. It is the same app: this update installs over InterCom, you
  stay signed in, and your chats, settings and notifications are as they were. The name, the
  launcher icon (also round, and as a themed icon on Android 13 or newer), the small icon of
  notifications, the first screens, the settings ("Lattice updates"), the About page and the
  ringtone's name ("Lattice ringtone") changed. The version still reads `26.11.1-intercom.15`,
  and the releases are still at `github.com/c4g7-dev/InterCom`.
- **A loading animation of its own.** The icon's bars rise and fall while Lattice starts: on the
  splash screen (Android 12 or newer move it, older versions show it still), while your session
  is restored, where there was an empty screen, and while a room is being opened. With Android's
  animations turned off it stands still.
- **Alone in a private call, you are not thrown out at once.** When the other person left a call
  in a direct chat, the call ended on the spot. Now you stay for 5 minutes, with "You're alone in
  this call · disconnecting in 4:59" on the call screen, and can tap *Stay* to start the time
  over or *Leave now*. If the other person comes back the countdown goes away; if nobody does
  you are disconnected, and Lattice tells you so the next time you look at it: "You were
  disconnected because you were alone in the call." This is for calls in direct chats only: in
  a room's call or a voice channel you can stay alone for as long as you like, and a call that
  nobody has answered yet rings as before. The time cannot be changed on Android yet.
- **A camera that cannot be used says so.** The camera button showed "off" also when Android had
  refused the camera. Now it shows the camera with a small red badge when the permission was
  refused (a tap asks again, or leads to the settings where Android no longer asks; back from
  the settings the button is usable at once) and when the phone has no camera, where it does
  nothing and says "No camera found".
- **While a call connects**, the icon's ring of dots turns above "Connecting…", and somebody who
  is speaking has three moving bars beside their name in place of the microphone.
- **Updates keep working across the new name.** The APK is published twice, as
  `Lattice-Android-<version>-arm64-v8a.apk` and under its old name
  `InterCom-Android-<version>-arm64-v8a.apk`: InterCom 26.11.1-intercom.14 and older look for
  the old name only, and find this release as they found the ones before. From this version on
  the app takes either name, and is prepared for the repository being renamed later. InterCom
  26.11.1-intercom.7 and older still reach 26.11.1-intercom.14 through
  `android-v26.11.1-intercom.9` first, and this release from there.
- **Not tested on a phone.** Nothing of this release was tried on a phone or in a real call
  before it was published. Unit tests cover which files and addresses the updater accepts
  (with the rules of 26.11.1-intercom.14 written out as a test of their own), the countdown
  when alone, what ends and restarts it and that a room's call is never left, the camera's
  states, and the timing of the animations; the RTC core's change has a test of its own. The
  APK was checked for the unchanged package name, version code 2026110135 and signing
  certificate, which is what lets it install over InterCom. How the new icon and the splash
  animation look on a real launcher, and the countdown in a real call, are the least certain.
- Known limitations: a refused microphone still ends the call with a way to the settings (a
  call without a microphone needs a different kind of background service on Android 14, which
  is not done yet). With another device of your own in the same call, being alone is noticed
  once the call's media shows only your devices. The logcat tags (`InterCom`, `InterComCall`)
  and the package name `com.c4g7.intercom.android` keep the old name.

## 1.12.35-intercom.14

| The share dialog over the whole window | The connection card of the call strip |
| --- | --- |
| ![The dialog "Share your screen" in two columns over the dimmed app: presets as cards, resolution and frame rate, and the audio sources in groups with a search](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.14/docs/images/share-dialog.png) | ![A card over the user panel: Voice connection, Good, ping 30 ms with a graph, packet loss, jitter, server, transport, encryption, microphone, screen share, Open diagnostics](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.14/docs/images/connection-card.png) |

| Calls in the timeline | The share button, in two parts |
| --- | --- |
| ![Four call tiles: a running call with faces, a clock and Join; a ringing one with Decline and Accept; Call ended · 6 s; Missed call with Call back](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.14/docs/images/call-tiles.png) | ![The call's controls: microphone, camera, the share button with the chevron of its settings beside it, leave](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.14/docs/images/share-button.png) |

<sub>Taken against a made-up homeserver: the people and messages do not exist.</sub>

- **The call's dialogs use the whole window.** The call is a frame in a part of the window, and
  its dialogs were as small as that part: with the call above the chat, "Share your screen" was
  a strip with a scrolling list inside a scrolling dialog. Now a dialog of the call (the share
  dialog, the audio sources of a running share, the call's settings, the reactions and the
  report dialog, and the menus of the microphone and the camera) is laid over the whole InterCom window, with the app dimmed behind it. The call
  itself stays where it is and goes on: nothing is loaded again, and the video keeps its size.
  Escape closes the dialog wherever the focus is, the keyboard stays inside it while it is open,
  and the dialog follows the window when it is resized. A call in a window of its own (the
  pop-out), in a browser tab or in another Matrix client shows its dialogs inside itself as
  before.
- **A new "Share your screen" dialog**, up to 880 × 680 and in two columns where there is room.
  On the left, what to optimise for as three cards (*Text / sharp*, *Motion / smooth*, *Low
  bandwidth*), the resolution, the frame rate (the preset's, or 15, 30, 60, 120), and *Advanced*
  (codec, bitrate, any frame rate) folded away. On the right, *Share audio*: *No audio*, *System
  audio* or *Chosen sources*. The sources are in groups (*Apps and outputs* with the
  applications playing into each output, *Share inputs*, *Input devices*, and what was chosen
  once and is not there now), with a search that also finds an output by an application
  playing into it, *All* and *None*, and a volume and a mute for every chosen source. Only the
  dialog scrolls, never a list inside it. A line at the bottom says what the share will be
  ("Text / sharp · Auto (max 1440p) · 30 fps · 2 audio sources") next to **Share screen**. In a
  narrow window the columns become one.
- **The share button shares at once.** It has two parts now, like the microphone and the
  camera: the button starts a share with the settings of the last one and goes straight to the
  system's screen picker; the chevron beside it opens the dialog. The first time on a device
  there is nothing to go by yet, so the button opens the dialog. While sharing, the button stops
  the share and the chevron opens the audio sources of the share (the separate loudspeaker
  button is gone). The same two parts are in the user panel's *Voice connected* strip.
- **What is remembered**, in the app's profile on the device, over restarts: preset,
  resolution, frame rate, codec and bitrate, where the audio comes from, and the chosen sources
  with their volumes. Before anything was chosen the audio is the system's on Windows and macOS
  and none on Linux, where the screen picker has no sound to give and the outputs are chosen in
  the dialog.
- **A chosen source that is gone does not stop a share.** If an output or input of the last
  share is not there any more (a headset unplugged, a virtual output not created yet), the share
  starts without it and a notice says "Sharing without …: not available right now". The source
  stays chosen and is used again when it is back.
- **Ctrl+Shift+S** starts or stops the share, in the call and in the app's window during a
  call, and so does `intercom --toggle-screenshare` from the command line, next to
  `--toggle-mute` and the others, for a key binding of the desktop.
- **A ringtone and a ringback of InterCom's own.** A call coming in rings with four soft notes
  going up and a rest; while your own call rings the other side you hear two slower, quieter
  notes. Both are worked out from sine waves by the same script as the other sounds
  (`apps/desktop/intercom/gen-sounds.py`), with nothing sampled from anywhere, and they replace
  Element's ring and ringback. What silenced the ring before still silences it: the
  notification settings and the silence button of the call. Your own `ringtone` and `ringback`
  files (`.ogg`, `.mp3`, `.wav`, 2 MB at most) in `~/.config/InterCom/sounds/` (Windows
  `%APPDATA%\InterCom\sounds\`) replace them after a restart. The files are in
  `element-web/apps/web/res/media/intercom/`; the Android app will use the same ones.
- **Alone in a private call, you are not thrown out at once.** When the other person left a
  one-to-one call, the call ended on the spot. Now you stay for 5 minutes, with a countdown in
  the call ("You're alone in this call · disconnecting in 4:59") and in the user panel, and can
  press *Stay* to start it over or *Leave now*. If somebody comes back the countdown goes away;
  if nobody does you are disconnected and told why. The time can be set to 3, 5 or 10 minutes or
  never in Settings → InterCom → Calls. This is for the calls of private rooms (a conversation
  with one person, an invite-only room). Voice channels and the calls of public rooms are not
  affected: you can sit in one alone for as long as you like. Being alone before anybody
  answered does not count. Checked with unit tests; not in a real call.
- **Calls in the timeline are one tile each, in InterCom's look.** A call shows as a filled tile
  with a coloured phone: green and gently pulsing while it runs, with who is in it (up to four
  faces and "+N"), a running clock and a Join button ("In call" and Leave when you are in it);
  shaking while it rings; grey with "Call ended · 4 min" afterwards; red for a missed or
  declined call, with *Call back* on a missed one. A call that used to appear twice ("Voice
  call" and right under it "Call started") is now a single tile: two tiles of one caller in one
  room within 30 seconds are taken for the same call. The same in the labs "New timeline", in
  both themes, and still with reduced motion.
- **The signal bars say how good the connection is, and open its details.** The bars in the call
  strip at the bottom left were all lit while connected and that was all. Now they show three
  green bars for a good connection (ping under 120 ms and under 2 % of packets lost), two amber
  ones for a fair one (under 250 ms and 6 %) and one red one for a poor one or while the call
  reconnects. A click on the bars or on "Voice connected" opens a small card, as in Discord:
  ping now, its average and a graph of the last minute, packet loss sent and received, jitter,
  the media server's name, whether the media goes over UDP, TCP or a TURN relay, whether the call
  is end-to-end encrypted, the microphone's codec and bitrate and, while you share, the share's
  size, frame rate and bitrate. "Open diagnostics" shows the overlay of Ctrl+Alt+D. Escape, a
  click elsewhere or another click on the bars closes the card; the room's name under it is still
  the way back to the call. The figures are the ones the call reads for its log anyway: closed,
  the call tells the app only the quality, when it changes; open, once a second. No address and
  no identifier leaves the call for it. Checked with unit tests on both sides and in Storybook;
  not yet against a real call, so the transport and server rows are the least certain.
- **Leaving a call plays one sound.** In a private call the leave chime used to play twice,
  once for you and once for the other person; now the end of a call is a single chime whichever
  side hangs up. Your own other devices, someone joining from a second device and a connection
  that drops and comes straight back no longer chime at all. A chime for somebody else now
  comes 0.6 s after the change, so that a membership that flickers is silent.
- **New join and leave sounds**: two soft notes going up when someone joins and the same two
  coming down, a little quieter, when someone leaves. They are shorter and rounder than before
  and match the ringtone. The Android app uses the same files.
- **A microphone or camera that is not there says so, the same everywhere.** The call's controls
  greyed out a microphone and a camera that the machine does not have, while the user panel still
  offered a working "Camera" button and a normal microphone. Now there are four states, and the
  call's buttons, the lobby, the device menus and the user panel show the same one: on, muted
  (the struck-through icon), *no device* and *access blocked* (the device's own icon with a small
  red no-entry badge). The button of a device that is not there can be focused and says why ("No
  microphone found", "Camera access blocked — check system settings") and does nothing. The call
  knows and tells the app; without a call the app looks for a microphone itself. A device that is
  plugged in or allowed shows at once. Your mute is not touched by it: joining a call without a
  microphone no longer leaves you muted. "Share screen" in the user panel is likewise off, with
  the reason, where no screen can be captured, and the speaker can be picked in the call's
  microphone menu without a microphone.
- **The call strip of the user panel fits a narrow room list.** With the room list narrow the
  words of its buttons were cut off ("Share scree"). Now the buttons are their icons there, as
  high as before and as wide as each other, with their names in the tooltip, and the words come
  back when there is room for them. "Voice connected" and the room under it end in an ellipsis
  instead of pushing the leave button out, and the name beside the microphone and deafen
  buttons gives way before the buttons do. Measured from 184 to 384 px of panel width.
- The call's dialogs are drawn as the app's: one surface with a hairline and a 16 px radius
  instead of the translucent frame, and a neutral backdrop.
- How the overlay works: the call asks the app (`io.intercom.overlay`), the app gives the
  call's frame the size of the window and says where the call was; the call draws itself at
  that place and leaves the rest of its frame see-through. Diagnostics: `call_overlay` (app),
  `host_overlay`, `quick_share`, `quick_share_missing` (call).
- Checked with unit tests in both forks (the overlay's state on both sides, the share button's
  decisions, the dialog's grouping, search and selection, the device states, the leave-sound
  rules, the alone countdown, the call tiles), in Storybook, and on screenshots of the web app
  in a headless browser against a made-up homeserver, with a stand-in for the call where a
  media server would be needed. The desktop app itself was not started, and nothing was tried
  in a real call: the system's screen picker after Ctrl+Shift+S or `--toggle-screenshare`
  while the window is in the background, and the sounds by ear, are the least certain.

## Android 26.11.1-intercom.14

| InterCom's look | Update available | What's new |
| --- | --- | --- |
| ![The chat list in InterCom's dark theme: near-black, with the accent on the button for a new chat](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.14/docs/images/android-theme.png) | ![The settings beginning with "Update available, InterCom 26.11.1-intercom.14" and a red dot](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.14/docs/images/android-update-settings.png) | ![The dialog "InterCom 26.11.1-intercom.14 is available" with what is new in it and in the release before](https://raw.githubusercontent.com/c4g7-dev/InterCom/android-v26.11.1-intercom.14/docs/images/android-update-dialog.png) |

<sub>Drawn from the app's own previews, with made-up people and text.</sub>

`android-v26.11.1-intercom.14`, based on Element X Android 26.11.1. Call library 0.1.2-intercom.6, RTC core
0.5.0-intercom.4. From this release on, Android and the desktop are released together and carry
the same InterCom revision: this is revision 14 on both, and there is no Android
26.11.1-intercom.8 to .13.

- **Updates are found within minutes.** While InterCom is on screen it looks at the releases
  feed of this repository: when the app is opened or comes back to the screen, when the network
  returns (once a minute at most), and every half hour. The feed is asked for with the ETag of
  its last answer, so nothing is downloaded while nothing was released. The releases themselves
  are asked for from the GitHub API only when the feed's Android releases changed, and every
  six hours whatever the feed says: the API allows an address without a login 60 requests an
  hour and counts unchanged answers too. The check every twelve hours in the background stays.
- **A red dot and "Update available".** While a newer release is known, your picture at the top
  of the chat list, which leads to the settings, has a red dot, and the settings begin with
  *Update available · InterCom <version>*, which opens *InterCom updates*.
- **What's new.** The dialog that offers an update, and *InterCom updates*, show the notes of
  the release and of every release between it and the one that runs, newest first. After an
  update InterCom shows *What's new in InterCom <version>* once when it first opens as the new
  version; *Show what's new after updates* (on) in *InterCom updates* turns that off. The notes
  are the text of the GitHub releases, drawn as text and lists: HTML in them is not
  interpreted, pictures are not loaded, and a link is its text.
- **When an update does not install, InterCom says what to do.** On Samsung phones: "Samsung
  Auto Blocker may be blocking app installs: Settings → Security and privacy → Auto Blocker →
  off, then try again", with a button that opens Auto Blocker where the phone gives a way in,
  and the security settings otherwise. This also comes up when Android asked to confirm the
  update and you are back in InterCom ten seconds later with nothing installed, and for an
  automatic installation that Android refused. Too little storage, a phone the release does not
  run on and another build being installed have hints of their own. The installer's status code
  and message are written to the app's log (`InterComUpdate`).
- **InterCom's look.** The app is drawn in InterCom's colours: near-black neutral surfaces a
  step apart (`#0a0a0c`, `#101013`, `#151518`), hairlines (`#202025`) and one accent,
  `#6875f5`, for what is selected, unread or actionable, in place of Element's green; green
  stays for "speaking" and success, red for muted, leave and errors. The light theme has the
  desktop's light values. The colours are set where every screen reads them from, so nothing
  was restyled screen by screen.
- **Pictures sent together are one gallery**, as on the desktop: consecutive pictures of one
  sender, within two minutes of each other or marked as one batch, with nothing between them,
  are shown as one grid of up to five tiles with "+N" on the last. A tap opens the viewer, which
  pages through the pictures of the gallery. A reply, a picture with a caption or with
  reactions (other than the first), and a picture that failed to send stay messages of their
  own. What you do to the gallery (a reaction, a reply, removing it) is done to its first
  picture.
- **Several pictures at once.** The picker lets you choose several items. They are sent as one
  message each, so every client shows them, and pictures are marked as one batch
  (`io.intercom.gallery`), which InterCom on the desktop and on Android shows as one gallery
  however long the uploads took. A caption goes with the first.
- **Deafen in calls**, next to the microphone: nobody is heard, voices and shared screens'
  audio alike, and your microphone is muted with it. Undeafen brings the microphone back as it
  was; unmuting while deafened also undeafens, as on the desktop.
- **Mute and deafen are kept across calls.** The next call is joined as the last one was left:
  muted, deafened or neither, shown from the first screen.
- **InterCom's own sounds in calls**, the desktop's: the chimes for somebody joining and
  leaving in place of Element's, cues for your own mute, unmute, deafen and undeafen, and the
  ringback while a call you started rings. While you are deafened only your own cues are
  played. Leaving, or a call ending, plays one leave chime, not one for you and one for the
  other person.
- **InterCom's own ringtone** for incoming calls, the same as on the desktop, in place of the
  phone's. Settings → Notifications → *Call ringtone* offers *InterCom ringtone*, *System
  default* and any other tone. It rings through the notification as before, so Do Not Disturb
  and the silent mode are respected as they were.
- **The buttons of the message field are on the line of the text.** The attachment button, the
  send or voice button and the emoji button sat below the centre of the field where the phone's
  font is larger, or has taller lines, than the default: they were lifted by a fixed distance
  that fits the default font only. They are now centred on a field of one line whatever its
  height, and stay on the last line when it grows; all three have a 48 dp touch target.
- **26.11.1-intercom.7 and older find this release as "26.11.1-intercom.9".** They read a
  revision of one digit only, so the same APK is also published as
  `android-v26.11.1-intercom.9`; installing it gives 26.11.1-intercom.14, which then follows the ordinary
  releases.
- **Not tried on a phone before release.** Unit tests cover the feed and when the API is asked,
  the notes, the hints, the palette and its contrast, how pictures are joined into galleries,
  the batch mark and the encryption of its files, the ringtone's channel, the composer's
  measures, and in the call library deafen, what is kept across calls and when a cue is
  played. The pictures of a batch are uploaded by InterCom itself (the SDK's own sender has no
  place for the mark): they appear in the chat when their upload is done, not while it runs,
  and if one cannot be sent this way the rest is sent the ordinary way, unmarked. How Samsung's
  Auto Blocker answers the installer is not known for certain, so the hint is shown for every
  refusal on a Samsung phone that has no other explanation.
- Still to come: distinct states for a microphone or camera that is missing or not permitted
  (today a refused microphone ends the call with a way to the settings), and staying in a call
  with one person for a while after they left.

## 1.12.35-intercom.13

| The update button in the rail, with what is new | After the update |
| --- | --- |
| ![A download arrow with a red dot above the settings; beside it a card: InterCom 1.12.35-intercom.13, Ready to install, What's new, Click to restart and update](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.13/docs/images/update-rail.png) | ![The dialog "What's new in InterCom 1.12.35-intercom.13" with the release notes, All release notes and Got it](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.13/docs/images/whats-new.png) |

<sub>Taken against a made-up homeserver: the people and messages do not exist.</sub>

- **A release reaches a running InterCom within minutes.** It looks every five minutes, and when
  you come back to the window, the computer wakes up or the network returns, instead of every
  six hours. *Check for updates every few minutes* in Settings → InterCom (on by default) turns
  this off.
- **An update button in the rail of spaces**, above the settings: a download arrow with a red
  dot while a newer release is available, downloading or ready, and nothing while InterCom is up
  to date. A ring around it fills with the download. Pointing at it (or focusing it) opens a
  card with the version, where the update stands, and what is new in it.
- **One click updates.** On a ready update the click installs it and restarts InterCom. While it
  is still downloading or being checked, the click is remembered: InterCom installs and restarts
  by itself as soon as the file is verified, with no second click. After a failure the click
  tries again; for an install that cannot replace itself it opens the release page. The status
  bar, the dot in the user panel, the settings and the tray show the same state as before.
- **What's new.** The card of the update button and Settings → InterCom show the release notes
  of the update that is offered, of every release since the one that runs if several were
  skipped, newest first. After an update, InterCom shows "What's new in InterCom" with the version
  once, with *Got it* and a link to all release notes; *Show what's new after updates* in
  Settings → InterCom turns that off. The notes are kept with the last check, so they are there
  without a connection. They are shown as text and lists: no HTML of the notes reaches the
  page, pictures are left out, and links open in the browser.
- The tooltip of the settings in the rail names the InterCom version that runs.
- **The "Jump to present" bar belongs to the dark interface.** It sat right on the composer in a
  lighter grey with a solid accent button. Now there is a gap between it and the composer, its
  surface is the room list's (darker than the timeline) with a hairline around it, the text is
  the secondary grey, and the button is a raised dark surface with the accent only in its
  words. The small arrow and the bar "N new messages since … · Mark as read" at the top are
  drawn the same way; the top bar is no longer a solid accent block.
- **The button of those bars is never cut off.** In a narrow column (a small window with the
  right panel open) the text gave way too late and the button ran out of the bar. Now the text
  goes first, then the button's words, and the arrow stays. The bars measure the timeline's
  column, not the window. A cut-off button could be reproduced only in a column narrower than
  about 140 px; it was measured from 600 px of window up, with the right panel open and closed.
- How it asks: the releases feed of github.com with the ETag of the last answer, one small
  request that is answered "304" with no body while nothing was released (once a minute at most
  for the window, a wake-up and the network). Only when the feed changed, and every six hours
  regardless, are the releases themselves asked for from GitHub's API.
- Why the feed: the API allows an address without a login 60 requests an hour, and, measured,
  counts an unchanged ("304") answer against that as well (its documentation exempts them only
  for requests with a login). Polling the API every five minutes would use 12 of the 60, shared
  by everything behind the same address. The feed is not part of that limit.
- When GitHub refuses for too many requests (403 or 429), InterCom leaves it alone until the
  time it names (`Retry-After`, or `x-ratelimit-reset`), a quarter of an hour if it names none
  and two hours at most. *Check now* says "too many requests, try again in N min" instead of
  "in an hour".
- Diagnostics: `update_check` records say what asked (`reason`: `launch`, `startup`,
  `interval`, `focus`, `online`, `resume`, `recheck`, `manual`, `click`), looks at the feed are
  records with `probe: true`, and a refusal carries `rateLimitedForMs`.
- Checked with unit tests and on screenshots of the web app in a headless browser, against a
  made-up homeserver and a stand-in for the desktop app's updater; the desktop app itself was
  not started.

## 1.12.35-intercom.12

| Far back: the bar on the composer | Unread above: the bar along the top |
| --- | --- |
| ![You're viewing older messages, with Jump to present, on the composer](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.12/docs/images/jump-far.png) | ![24 new messages since 15:05, with Mark as read, along the top of the timeline](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.12/docs/images/jump-unread.png) |

<sub>Taken against a made-up homeserver: the people and messages do not exist.</sub>

- **The way back to the newest messages is Discord's.** Element's round button with a chevron,
  its unread badge and the small ✕ under the button at the top are gone, in the classic timeline
  and in the labs "New timeline" alike. Far back (more than one and a half screens above the
  newest message, or when the newest messages are not loaded at all) a slim bar sits on the
  composer: "You're viewing older messages", or "N new messages" when unread ones are below the
  view, and **Jump to present**. A little way up there is only a small arrow at the edge, with
  the count beside it when something unread is below. At the newest message there is nothing.
- **Unread messages above are a bar along the top**: "12 new messages since 14:32", which leads
  to the first of them, and **Mark as read**. Nothing is shown when nothing after the read marker
  counts as unread (only your own messages, say).
- **Escape works in the new timeline**: it marks everything read and jumps to the newest message,
  and Shift+Page Up jumps to the first unread one, as in the classic timeline. Both did nothing
  with the labs option on.
- The bars are read out by screen readers when they appear and when their count changes, have
  focus rings, and do not move with reduced motion.
- **The avatar in the user panel loads.** It showed a broken picture while Settings → Account
  showed it. Cause: the panel, and the list of people under a voice channel, drew Compound's bare
  avatar from a URL made once. When that one request was refused (on a server with authenticated
  media, by an access token that is renewed only after InterCom starts, or before the network is
  up) the picture stayed broken for good, as nothing showed the initial instead or asked again.
  Element's own avatars show the initial and load the picture again when the client reconnects,
  which is why the rest came back and the account settings, opened later, had it. Both now draw
  their avatars as Element does (`BaseAvatar`, the same media path), and a refused picture is in
  addition asked for again after 3, 10 and 30 seconds and then every two minutes. Reproduced
  against a made-up homeserver that requires authenticated media and refuses media for the first
  seconds: 1.12.35-intercom.11 kept the broken picture after the reconnect, .12 shows the initial
  and then the picture, with or without a reconnect.
- Checked on screenshots of the web app against a made-up homeserver with a long history, in both
  timelines; not tried in the desktop app itself.

## 1.12.35-intercom.11

- **A message you send stays in the timeline.** With the labs option "New timeline" on, a
  message could vanish from your own timeline the moment it was delivered (the other side got
  it), and nothing that arrived afterwards was shown until you left the room and came back.
  Cause: a sync with a gap (after some time offline or asleep, or when more arrived at once
  than one sync carries) replaces a room's live timeline, and the new timeline's view model
  did not follow: it stayed on the old one. A message being sent is drawn from the list of
  messages on their way, which held it, until its echo from the server moved it into the new
  live timeline, which the view model did not show. The gallery of .9 and the look of .7 had
  no part in it; the classic timeline handles the gap and was not affected. Found by sending
  into an encrypted conversation of a made-up homeserver after a sync with a gap: the message
  was drawn, then gone 0.2 s later when its echo arrived; with the fix it stays, in both
  timelines, as do pictures and galleries.
- The new timeline now loads the newest messages again after such a sync, or, when you are
  scrolled up reading history, stays where you are and lets you scroll on to what is new, as
  the classic timeline does.

## 1.12.35-intercom.10

- **The Linux self-update installs.** After .8 fixed removing install directories, the next check
  failed with "The archive does not hold an InterCom install": the updater checked that the new
  `resources/app.asar` is readable through Electron's file system, which treats `app.asar` as a
  directory and answers ENOENT. The check now goes through `original-fs` as well. The whole path
  (unpack, check, swap, replacing an older backup) was run under Electron 44's own `fs` against
  the real release archive before this release. Installs of .5 to .9 on Linux need this release
  installed by hand once; Windows was not affected.

## 1.12.35-intercom.9

- **Pictures sent together are one gallery again, in the new timeline too.** Pictures sent as one
  batch were shown one under the other. The gallery was only ever made by the classic timeline
  (`MessagePanel`); with the labs option "New timeline" on, rooms are drawn by a different
  component (`NewTimelinePanel` with its own view model), which knew nothing of galleries, so
  every picture got a row of its own and no `gallery_decision` was ever written to the
  diagnostics log. The new timeline now groups pictures the same way: while they are sent (local
  echo, then sent), after a reload, when older history is loaded and in encrypted rooms, also
  when a picture joins its gallery only once it is decrypted. The picture a link points at, or
  that is being edited, keeps a row of its own; the unread marker on a picture inside a gallery
  goes after the gallery.
- **The diagnostics say which timeline decided.** `gallery_decision` records have `panel`
  (`legacy` or `new`) and, where pictures are never grouped, the reason (`groupingOff`). A run of
  pictures is no longer cut in two in the log by the events without a tile that a call puts
  between them (only tiles count), and the list of what lay between is capped.
- **Mute and deafen sound softer**: their cues are an octave lower and quieter.
- **The user panel under the room list has no settings button any more**: the settings are on the
  rail of spaces. The button comes back, with its dot, only while an update waits to be installed.
- **"Move to" in a room's menu fits its content**: the submenu had a full menu's padding (20 px
  above, 16 px below) around its single "New section" row. It is padded to its rows now, and its
  first row is level with "Move to".

## 1.12.35-intercom.8

- **The self-updater works on Linux.** Every update from 1.12.35-intercom.5 on stopped after the
  download with `ENOTEMPTY: directory not empty, rmdir '…/intercom.new/resources'`: Electron's
  file system treats `app.asar` as a folder, so removing a staged or backed-up install failed.
  The updater now removes and moves install directories through Electron's unpatched
  `original-fs`. Installs of .5, .6 and .7 on Linux cannot take this release by themselves
  (their updater has the bug): install it once by hand, the updates after it work. Windows was
  not affected (its installer replaces the files).

## 1.12.35-intercom.7

InterCom looks and works like a place with channels: a rail of spaces, text and voice channels,
grouped messages, a near-black dark theme. Voice channels are dropped into with one click,
with sounds for coming and going, and a new release is installed when the app starts.

| A space with text and voice channels | Direct messages |
| --- | --- |
| ![A space open in InterCom 1.12.35-intercom.7](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.7/docs/images/app-channels.png) | ![Direct messages in InterCom 1.12.35-intercom.7](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.7/docs/images/app-direct-messages.png) |

| In a voice channel | The light theme |
| --- | --- |
| ![A voice channel with the people in its call and the panel of the call](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.7/docs/images/app-voice-channel.png) | ![The same space in InterCom Light](https://raw.githubusercontent.com/c4g7-dev/InterCom/v1.12.35-intercom.7/docs/images/app-light.png) |

<sub>Taken against a made-up homeserver: the people and rooms do not exist.</sub>

### Design

- **InterCom Dark is neutral and nearly black**, in three layers: the rail of spaces `#0a0a0c`,
  the room list `#101013`, the timeline `#151518`, with raised surfaces (composer, hover, menus)
  a step lighter each and hairlines `#202025` between them. The greys have no blue in them any
  more. The accent stays `#6875f5`. InterCom Light keeps its colours and gets the same layout.
- **The rail of spaces**: round 40 px icons that turn into rounded squares for the space that is
  open or pointed at, and a marker at the rail's edge (a dot for unread, longer when pointed at,
  full for the open space). The expanded panel is as before.
- **The room list is a list of channels**: the space's name on top, the search under it, quiet
  filter chips, small section labels, 34 px rows. A room has a `#`, a voice channel a speaker,
  a conversation with one person their avatar with its presence dot. Unread rooms have a bold
  name and a marker at the edge; the open room is marked by its surface.
- **Messages**: a sender's first message has a 40 px avatar and the time beside the name; the
  following ones keep the time in the gutter, shown when pointed at. Days are parted by a
  hairline with the date in small type. The actions of a message are a small rounded bar on its
  top edge.
- **The composer** is one rounded bar, with the upload button ("+") before the text and emoji
  and the menu after it.
- **Dialogs** have a hairline and a 16 px radius instead of the wide translucent frame, the
  members of a room are rows without rules between them, the panel under the room list is a
  card without a frame.
- **Calls**: the call's surface is the darkest, tiles have a 12 px radius, the name on a tile
  is a dark pill, and the ring around who speaks is green, like the ring in the room list.
- Radii: 6 px for small controls, 8 px for rows, buttons and menus, 12 px for cards, tiles and
  the composer, 16 px for dialogs.
- Checked on screenshots of the web app against a made-up homeserver, in both themes: the space
  and room list, direct messages, the timeline with grouped messages and the action bar, the
  composer, a voice channel with people in it, the member list, menus and settings. **Not
  looked at: the call view itself and the tiles** (the made-up server has no media server), and
  nothing was tried in the installed app.

### Voice channels

- **Made in a space.** A space's "+" menu and its context menu offer "New text channel" and
  "New voice channel". A voice channel can be joined by every member of the space (by anyone,
  if the space is public) and needs no invitation.
- **One click joins, without the lobby.** It did show the lobby before, despite what
  1.12.35-intercom.5 said. Pointing at a voice channel says "Join voice", or "Connected" for the
  one you are in. Opening it any other way shows the lobby as before.
- **One call at a time.** Joining another voice channel leaves the one you were in, also when
  that was a call in a normal room. Calls started from a room or a direct message ring as
  before.
- **Nobody is rung when somebody drops in.** InterCom sends no call notification when it joins
  a voice channel and shows no incoming-call toast for one. Known limitation: other clients
  (Element, Element X) still send Matrix's call notification when they are the first to join.
- **Coming and going in the room list.** Somebody who joins a voice channel slides in, somebody
  who leaves stays for a moment, dimmed, before the row fades. With reduced motion nothing
  moves.
- Android (InterCom / Element X): a voice channel appears as an ordinary room with a call
  button; joining works the usual way, without the channel view, the list of people or the
  automatic leave. Read from the source, not tried on a device.

### Sounds

- **Join and leave sounds.** A soft rising chime when you join a voice channel or call and a
  falling one when you leave; the same pair, played by the call, when somebody else joins or
  leaves the call you are in. Changing channel plays the join chime only. Deafened, you hear
  your own and nobody else's. Several people arriving within a second and a half are one
  chime; calls with more than eight people make none for others.
- **Mute, unmute, deafen and undeafen each have their own cue**, in place of the two tones of
  1.12.35-intercom.6.
- **The sounds are InterCom's own**, worked out from sine waves by a script in the repository
  (`apps/desktop/intercom/gen-sounds.py` in the web fork, `scripts/intercom-sounds.py` in the
  call fork); none is taken from another product.
- **Custom sound pack.** Files named `join`, `leave`, `mute`, `unmute`, `deafen`, `undeafen`
  (`.ogg`, `.mp3`, `.wav`, 2 MB at most) in `~/.config/InterCom/sounds/` (Windows
  `%APPDATA%\InterCom\sounds\`) replace the built-in sounds after a restart. Nothing from that
  folder leaves the machine.
- Known limits: your own cues are played at a fixed volume on the default output, not on the
  call's output device or at its sound-effect volume; a call that is reloaded or popped out
  counts as leaving and joining. **Not listened to before release.**

### Updates

- **Updates when it starts.** A newer release is now installed before the window opens: a small
  window shows "Checking for updates…", "Downloading update · 42 %", "Installing…",
  "Starting…", and InterCom comes up as the new version with no click. Finding nothing costs a
  moment at most (GitHub gets two seconds, the start three in all); offline or on a stalled
  download InterCom starts as it is and offers the update in the app as before. Settings →
  InterCom → "Update automatically on launch" turns it off; it also needs "Check for updates
  automatically". With `--hidden` it happens without the window.
- A release that does not install at a start is not tried at a start again; it stays behind
  "Restart to update".
- Every start writes an `update_on_launch` record to the diagnostics log.
- **Not tried on a real install before release**: the unit tests cover the decisions and a swap
  in a temporary directory, not the small window, the Windows installer or a real restart. The
  first start after the release that follows this one is the test. 1.12.35-intercom.5 and .6
  take this release with their own updater ("Restart to update"). On Windows a hidden start
  that updates comes back with its window shown.

## 1.12.35-intercom.6

Uploads no longer fail when the sign-in token has run out, mute and deafen are one state that
holds with or without a call, the updater says what it is doing, and the account settings no
longer flash sections that do not belong there.

### Uploads

- **"Upload Failed" after a few minutes on a server that signs in through Matrix Authentication
  Service.** There the access token lives for some minutes and is renewed with a refresh token.
  Ordinary requests did that; a file upload was sent with whatever token there was, and with an
  expired one the server answered 401 `M_UNKNOWN_TOKEN`: the upload failed at once, until
  something else (sending a message) had renewed the token. An upload now renews the token
  itself: before it starts when the token has less than a minute left, and after a 401, followed
  by one more try. If the token cannot be renewed, the message says so instead of blaming the
  file. Each renewal is an `upload_token_refresh` record in the diagnostics log.

### Galleries

- **Pictures sent together that were shown one below the other: not reproduced, now logged.**
  A batch of four sent in an encrypted room during a call was reported as not grouped on
  intercom.5. The same case groups here in every variation tried against a made-up homeserver
  (encrypted, a call on in the room and joined, the chat beside the call, hidden events shown,
  the server's echo before and after the answer, with and without thumbnails), so the cause is
  not known. From this release the diagnostics log has a `gallery_decision` record for every run
  of pictures: for each picture whether it joined the one before, or why not, and what lay
  between them. It holds no text, names, URLs or IDs. If it happens again, that record says why.
- With the developer option "Show hidden events in timeline" on, what has a tile only because
  of that option (a call's membership events, reactions, edits) no longer parts two pictures.

### Mute and deafen

- **One state for the whole app**, as in Discord. The microphone and headphones buttons of the
  panel under the room list work at any time, also with no call on, and show how things stand:
  struck through in red when muted or deafened. The state is kept over restarts, and every call
  is joined with it: muted joins muted, deafened joins deafened (nothing is heard, shared screens
  included). A fresh install starts unmuted, so joining is as before.
- Deafening also mutes; undeafening puts the microphone back as it was before; unmuting while
  deafened ends the deafening.
- The buttons in the call, Ctrl+Shift+M and Ctrl+Shift+D, `--toggle-mute`, `--mute`, `--unmute`
  and `--toggle-deafen` on the command line and two new entries in the tray menu all change the
  same state. The cue sound is played once per change, for your own changes only.
- Ctrl+Shift+D deafens only while a call is on (without one it opens the space panel, as before),
  and on Windows the global shortcuts are still registered only during a call.
- **Not tried in a real call before release.** The state, its rules and the messages between the
  app and the call are covered by unit tests; that a call really joins muted before the
  microphone is published is for the first call to show. Every change is a `voice_state` record
  in the diagnostics log with where it came from.

### Updates

- **A check is quick, and says what it does.** "Check now" took 6 to 9 seconds in one report.
  Here the same request takes 0.03 to 0.4 s, so what was slow there is not known; the check now
  asks for five releases instead of thirty, sends the ETag of the last answer (GitHub then
  answers "not modified" without a body), gives up after 8 seconds with a message, and shows
  "Checking…" at once. How long each check took is an `update_check` record in the diagnostics
  log.
- **A bar over the user panel** while an update is on its way: a thin progress line and one line
  of text ("Downloading 1.12.35-intercom.7 · 42 % · 78 MB / 186 MB · 12 MB/s", "Verifying
  checksum…", "Unpacking…", "Ready" with a Restart button). A click on it shows the last ten
  steps with their times. It is gone when there is nothing to do; an error stays, with "Retry"
  and "Details".
- When an update is ready there is a dot on the settings button of the user panel, and "Restart
  to update" in the tray menu; either restarts into the new version. The toast is as before and
  can be dismissed without losing them.
- A check that the app made on its own and that failed (no network) is logged and no longer
  shown as an error.

### Settings

- **Account settings no longer show sections for a moment that are then taken away.** Whether
  the account is managed elsewhere (Matrix Authentication Service) is an answer of the server.
  Until it was there, the e-mail addresses, phone numbers, the password and "Deactivate account"
  were drawn, and removed a moment later. Now nothing of the account is drawn before the answer
  (a placeholder is), the addresses are not even asked for, and the answer is fetched when the
  app starts, so the tab normally opens complete. The sessions tab uses the same answer.

## Android 26.11.1-intercom.7

`android-v26.11.1-intercom.7`, based on Element X Android 26.11.1. Call library
0.1.2-intercom.5, RTC core 0.5.0-intercom.4. 26.11.1-intercom.6 was a test build and was not
released; what it brought is part of this release.

- **Native calls connect.** Every call on the native call screen ended about half a second
  after it opened, with the ringback just started and nothing said. Synapse advertises two
  transports in `matrix_rtc.transports`: first `m.livekit` with the SFU's `url` alone, then the
  legacy `livekit` one with the JWT service. The Rust SDK hands both over as `livekit`, so the
  call took the first, whose token can only come from the homeserver's MSC4195 `get_token`,
  which the SDK's bindings cannot ask for; the media connection was given up at once. A call
  now publishes on the advertised transport that has a JWT service (`/sfu/get`, as the WebView
  call and Element Call on the desktop do, so they see each other's media), and on one
  without only when there is no other.
- **A call that cannot connect says so instead of vanishing.** A call to one person whose own
  connection to the media server was given up ended as if you had hung up: the call screen
  closed without a word. It now ends as a lost connection with its reason, which the call
  screen shows.
- **Calls can be followed with adb in a release build.** Warnings and errors of the whole app,
  and everything about calls from debug up (the call library, the app's side of it, its
  Matrix backend and the RTC core's own records), are mirrored to logcat, with access tokens,
  JWTs and other secrets taken out: `adb logcat -s InterComCall matrix-rtc InterCom`. Nothing
  is mirrored twice when "Print logs to logcat" is on. The core's records also reach the app's
  log files now.
- **Developer options → Share logs** zips the app's log files and a dump of its logcat, with
  the same secrets taken out, and opens the share sheet. Nothing is uploaded by the app.
- Still to come: a call joins without a "dead man's switch" (MSC4140 delayed events are not in
  the SDK's bindings), so a phone that loses its connection mid-call stays listed in the call
  until its membership expires.

## Android 26.11.1-intercom.5

`android-v26.11.1-intercom.5`, based on Element X Android 26.11.1. Call library and RTC core as
in 26.11.1-intercom.4.

- **InterCom looks for an update every time it is opened**, at most once in half an hour, on
  any connection: the check is small. "Use mobile data" is now about downloads only.
- **"InterCom <version> is available" when you open the app**, with "Update now", "Later" and
  "Release notes". "Update now" downloads on whatever connection there is, mobile data
  included (the dialog says so when you are on it), shows the progress ("Cancel" there only
  closes the dialog; the update goes on), and hands the APK to
  Android's installer at once: without a question where Android allows that, otherwise with
  its confirmation. "Later" keeps the dialog away for 24 hours for that release; the dot in the
  settings stays. A newer release is offered at once.
- **Install updates automatically** (Settings → InterCom updates, on by default): a release
  is downloaded as soon as it is found, on Wi-Fi unless "Use mobile data" is on, and installed
  right away, with no dialog. It needs Android's permission for InterCom to install apps, so
  the first time the dialog asks for that instead; and on Android 12 or newer the system
  installs without a question, on older versions it asks for one tap, from a notification
  when InterCom is not on screen.
- An automatic update does not end a call: it waits until the call is over. One that you
  start yourself does not wait. An automatic installation that Android refused is not tried
  again by itself; the release is offered in the dialog instead.
- **The app does not come back by itself after an update.** Android closes an app to replace
  it and does not let it open a screen from the background afterwards, so a notification says
  "InterCom was updated", and a tap on it opens the app.
- 26.11.1-intercom.4 finds this release with its own updater: a notification when it next
  checks, or Settings → InterCom updates → Check now, then "Download and install".
- **Not tested on a device before release**, like the updater of 26.11.1-intercom.4, which
  this release is the first to exercise. Unit tests cover when opening the app checks, the
  snooze, the decision between installing and asking, and the wait for a call's end.

## Android 26.11.1-intercom.4

`android-v26.11.1-intercom.4`, based on Element X Android 26.11.1. The call library is
`0.1.2-intercom.3` and the RTC core `0.5.0-intercom.2`; neither changes how a call works.

- **InterCom updates itself.** Settings → InterCom updates: the app looks for a newer release
  when it starts and every twelve hours, on Wi-Fi unless "Use mobile data" is on, and tells you
  with a notification and a dot in the settings. "Update" in the notification, or "Download and
  install" in the settings, downloads the APK (about 125 MB) and installs it; "Check now" looks
  at once. Looking for updates can be switched off, and pre-releases can be asked for.
- What you will see the first time: Android asks you to allow InterCom to install apps
  ("Install unknown apps"), once, and may ask you to confirm the update. On Android 12 or
  newer, later updates install without a question. InterCom closes while it is replaced; a
  notification says when it is done, and a tap opens the app again.
- A download is installed only if it has the SHA-256 the release names and is signed with the
  same key as the app that is running; anything else is deleted, and the settings say why. When
  Android refuses an update, the screen says which of its reasons it gave (no space, blocked by
  a policy or Play Protect, conflict with the installed app, not for this device) and shows
  the system's own message below it.
- The check is a request to GitHub for the list of this repository's releases. Nothing about
  you or your account is in it; GitHub sees the phone's IP address, as with any download.
- **The APK is now also signed with the v1 and v3 schemes**, with the same key; before, with v2
  alone. One phone answered "App not installed" to 26.11.1-intercom.2, for a reason that is
  not known; signing with every scheme removes one possible cause, and the README has a new
  section "If the APK does not install" for finding the others.
- **No path of the build machine in InterCom's native library.** `libmatrix_rtc_ffi.so` of
  26.11.1-intercom.3 named the home directory it was built in, twice. The core's build now
  maps all of them away, gives the library a soname, and fails if `/home/` is still in it.
- Still arm64-v8a only. An APK for 32-bit phones would be another 125 MB per release and a
  second build of the core that nobody could try; it is not made.
- **Not tested on a device before release.** It builds, and unit tests cover the choice of the
  release, the version comparison, the checksum and certificate checks and the updater's
  states. The download, the installer's dialogue and the silent later update have not run on
  a phone: the first update, to the release after this one, is the test. Installing this
  version is by hand, once more; it installs over 26.11.1-intercom.3 and keeps the session.

## Android 26.11.1-intercom.3

`android-v26.11.1-intercom.3`, based on Element X Android 26.11.1. The call library is
`0.1.2-intercom.2`, and the RTC core under it is now InterCom's own build as well: the fork
[intercom-matrix-rust-rtc](https://github.com/c4g7-dev/intercom-matrix-rust-rtc) of
matrix-rust-rtc 0.5.0 (`0.5.0-intercom.1`), a new submodule.

- **Phone audio in a screen share at music quality.** What the phone plays is now sent as stereo
  Opus at 160 kbit/s, every frame of it; 128 and 192 kbit/s can be chosen under "Audio quality"
  in the share sheet. Before, it went out with the settings of a voice: 48 kbit/s in one
  channel, with silence left out, which cut quiet passages. The microphone is sent as before.
- **A shared screen's audio is played.** When somebody else shares a screen with audio, the phone
  now plays it, in stereo where it was sent so, with the voices and through the same output:
  earpiece, speaker or headset, with the call's volume keys.
- **A volume for every tile.** Press and hold somebody's tile: a slider from 0 to 200 % and
  "Mute for me", for that person's voice, and separately for the audio of the screen they share
  when you hold the share's tile. Only your phone hears the difference. It is remembered per
  person and per kind for later calls. The slider is the desktop's: half way is about half as
  loud, and 100 to 200 % is 0 to +12 dB, held back by a limiter where it would distort.
- arm64-v8a only, now by construction: the RTC core is built for that one ABI, and the build
  makes no other APK.
- What the self-built core changes for every call, compared with matrix-rust-rtc 0.5.0: nothing in
  what is sent unless a track asks for it (only the share's audio does); on the receiving side,
  a track that the media server offers as stereo is now answered and decoded as stereo, and a
  screen share's audio is handed to the app in two channels. The library exports the same
  symbols as 0.5.0 plus one record's metadata.
- Known limitations: a shared screen's audio is played as part of the call, so over a Bluetooth
  headset it is in the headset's call mode, mono and narrow. Stereo and the bitrate of the
  phone's audio depend on the media server (a LiveKit SFU) granting what the track asks for,
  which a current one does.
- **Not tested on a device or in a call before release.** It builds, and the unit tests cover
  what the encoder is asked for on both sides of the Rust boundary, the SDP change, the volume
  curve, the limiter and the screens' logic. Whether a call sounds as intended is for the first
  call to show. Android does not install an older version over a newer one: going back to
  `android-v26.11.1-intercom.2` means uninstalling this one first, which signs the app out.

## 1.12.35-intercom.5

Uploads no longer crawl over HTTP/3, InterCom updates itself, and the room list has voice
channels with the people in them and a panel for your call.

### Uploads

- **HTTP/3 is off by default.** Uploading several pictures failed with "Upload Failed" on a
  homeserver behind Traefik, which offers HTTP/3, in a GRE tunnel. Measured there: an upload over
  HTTP/3 (QUIC) ran at about 10 KB/s until it timed out; the same upload over HTTP/2 ran at 0.7 to
  3.7 MB/s. Chromium keeps using HTTP/3 once a server has offered it and does not fall back when it
  is slow, so InterCom now starts with `--disable-quic`. `--enable-quic` or
  `INTERCOM_ENABLE_QUIC=1` turns it back on. Nothing else changes: downloads, sync and calls
  (which are WebRTC, not HTTP) were not affected.
- An upload that fails without an answer from the server, or with a 5xx, 408 or 429, is tried once
  more after 1.5 s before "Upload Failed" is shown. What the server refused (too large, not
  allowed) and what you cancelled is not tried again.
- **Galleries: two cases in which pictures sent together were not grouped.** With the developer
  option "Show hidden events in timeline" on, no gallery was formed at all; that is fixed. And pictures whose uploads ended more than two minutes apart, as they did on the slow
  connection above, were shown one by one: pictures confirmed together in the batch dialog are
  now marked as one batch (`io.intercom.gallery` in the event, ignored by other clients) and
  grouped however long they took. Pictures sent before this release are grouped by time as
  before. In an encrypted room a batch was, and is, grouped while sending, once sent and after a
  restart; that is now covered by tests.

### Updates

- **InterCom updates itself** from the releases of this repository. It looks 30 seconds after it
  starts and every six hours, downloads the new version, checks it against the release's
  `SHA256SUMS` and then shows "InterCom <version> is available" with a "Restart to update" button
  and a link to the release notes. Nothing is installed before you click. Settings → InterCom has
  the switch for the automatic check, "Check now" and what the updater is doing.
- Linux: the downloaded archive is unpacked beside the install directory, and on restart the two
  are swapped; the previous version stays beside it as `<directory>.old`. InterCom then starts
  again with the options it was started with. The directory and the one above it must be writable;
  where they are not, the toast leads to the release page instead.
- If you start InterCom through a script of your own, let it export `INTERCOM_LAUNCHER` (its own
  path) so that the update starts the script again rather than the program behind it; see
  "Updates" in `element-web/apps/desktop/intercom/README`. `run-intercom.sh` does.
- Windows: the installer is downloaded and checked, and run silently on restart; it starts
  InterCom again.
- **1.12.35-intercom.4 and older do not know about updates**: install this version by hand once.
- The builds are not code signed. The checksum catches a broken download; it comes from the same
  release as the file, so it is no proof of who made it.
- `--no-update` turns the updater off. A build that is not a release never updates.

### Voice channels

- Rooms that are their call (video rooms and call rooms) are **voice channels**: they have a
  "Voice channels" section in the room list, after the "Text channels" (which used to be
  "Rooms"), and a speaker in place of the avatar. Favourites, People, low priority and your own
  sections are as they were, and a voice channel you move into one of those stays there.
- **Who is in the call is listed under the channel**, whether or not you are in it yourself. Once
  you are in it the list also shows who is talking (a ring around the avatar), whose microphone
  is off, who is sharing a screen ("LIVE") and whether you are deafened. Other people's
  deafening is not known to the call and not shown.
- **One click joins**: clicking a voice channel, or somebody in its list, opens it and joins
  without the lobby.
- **A panel under the room list**: your avatar, name and presence, and buttons for the
  microphone, deafen and the settings. While you are in a call, a strip above it says "Voice
  connected" (or "Reconnecting…") with the room, which is a button back to the call, and has the
  camera, screen share and leave buttons. They do what Ctrl+Shift+M, Ctrl+Shift+D and
  Ctrl+Shift+V do; starting a screen share shows the call first, where the screen is chosen. The
  bars beside "Voice connected" show connected or reconnecting, not a measured signal quality.
- The room list no longer folds away when you join a call.

### Look

- InterCom Dark has three layers: the space bar darkest, the room list between, the timeline
  lightest. Corners are 8 px. The search bar of the room list and the room header are 52 px
  high and line up. Messages of one sender sit closer together, and a new sender starts 12 px
  further down instead of 18. InterCom Light keeps its colours and gets the same layout.

### Diagnostics

- The `app_start` record says whether HTTP/3 was on (`quic`) and which InterCom release is running
  (`intercomVersion`).
- A failed upload writes an `upload_failed` record: the try, the HTTP status, the kind of error,
  the protocol the request went over (h2, h3, http/1.1) and whether it is tried again. Never a
  file name or a URL.
- The updater writes `updater` records for every step: the check, what was found, the download
  and its checksum, the swap or the installer, and errors.

### Builds

- Built like 1.12.35-intercom.4: on a Linux machine, the Windows installer cross-built with
  wine. It is not code signed.
- Not tested before release: an update from start to finish (there is no newer release to
  update to yet; the version comparison, the choice of release, the checksum and the directory
  swap are covered by tests with made-up releases and temporary directories), the Windows
  installer run by the updater, and everything above in a real call or against a real
  homeserver. The room list, the panel and both themes were looked at in the built web app with
  made-up data, with the call's messages to the app played by hand.

## 1.12.35-intercom.4

A call can share the room with its chat, pictures sent together are one gallery, and sending a
picture no longer waits on its preview.

### Calls

- **Call over the chat.** The call of a room is now shown above the room's timeline and
  composer, with a bar between them: drag it (or focus it and use the arrow keys, Home and End)
  to give the call more or less of the room. The height is remembered. The chevron on the bar
  folds the call away and brings it back (also: double click the bar, or Enter on it); the call
  goes on playing either way. The button beside it, and the one in the room header, give the
  call the whole room as before ("Call only"), and the header button brings the chat back. The
  choice is remembered; pop-out and picture-in-picture are as they were.
- **Click a tile to focus it.** One click on a tile shows it large with everybody in a strip
  beside it; a click on it again, or Escape, returns to the layout that was chosen. Other
  screen shares stay a page away in the large tile. A double click is still fullscreen, which
  is why a single click takes a fifth of a second to act.
- Diagnostics overlay: a screen share whose sound you muted for yourself (or turned to 0 %, or
  while deafened) now reads "receiving … · muted by you" in grey instead of a red "no sound".
  A browser measures no level for audio it does not play, so the check judges such a share by
  what arrives. `tools/diag-summary.py` leaves those readings out as well.

### Messages

- **Galleries.** Pictures sent one after the other by the same person, within two minutes of
  each other and with nothing between them, are shown as one grid of cropped previews, three
  to a row, with "+N" on the last one when there are more than nine. A click opens the picture;
  the lightbox then has previous and next buttons (and the arrow keys) for the whole gallery,
  and shows "2 of 5". Every picture is still an ordinary image message, so other clients show
  them as before, and reactions, replies and the menu of a single picture are reached from the
  lightbox. A picture you are linked to keeps a tile of its own.
- **Several pictures are sent as one batch.** Choosing, dropping or pasting more than one
  picture asks once, shows them as the gallery they will be, and takes an optional caption,
  which is sent with the first.
- **Sending a picture is faster.** What happened before the upload of a 12 megapixel JPEG,
  measured in the app's browser engine: about 100 ms to decode it, 475 ms to compute its
  blurhash from the 800 × 600 thumbnail, then the thumbnail's upload, and only then the
  picture's own. Now the picture's upload starts at once and the thumbnail is made beside it;
  the blurhash is computed from a 64 pixel copy (3 ms); the picture is decoded off the main
  thread; a PNG is no longer read whole and checksummed to find out whether it is a hi-dpi
  screenshot; and a JPEG is no longer read to find out whether it is animated. A video or
  audio file is no longer turned into a base64 copy in memory to read its length and first
  frame. The events are what they were: `m.image` with `info`, thumbnail and blurhash.
- A file that needs none of this (a .zip) was and is sent as it is. On a homeserver that makes
  its thumbnails while it answers the upload (Synapse, for unencrypted pictures) that part of
  the wait is the server's and stays.

### Diagnostics

- Every upload writes `upload_phase` records to the diagnostics log: how long decoding, the
  thumbnail, the blurhash, reading, encrypting, each request and the event took, with the
  file's size and type (never its name), and a closing record with the total.
  `tools/diag-summary.py` lists them under "Uploads".

### Builds

- The web app no longer contains the paths of the machine it was built on.
- Built like 1.12.35-intercom.3: on a Linux machine, the Windows installer cross-built with
  wine. It is not code signed.
- Not tested in a real call or against a real homeserver before release: the gallery, the
  lightbox, the batch dialog and the call over the chat were looked at in the built app with
  made-up data; focusing a tile and the overlay change are covered by unit tests only.

## 1.12.35-intercom.3

The volume above 100 % is now clearly louder, and the diagnostics overlay judges share audio
per member.

### Calls

- **Volume above 100 % that is heard.** 200 % used to be twice the amplitude (+6 dB) with
  nothing to stop the peaks from clipping, which was barely louder. The second half of the
  slider is now 0 to +12 dB in even steps (150 % is +6 dB, 200 % is +12 dB, four times the
  amplitude), played through a limiter so that loud passages are held back instead of
  distorting. The same for a member's voice and for a screen share's audio, in the tile, in
  the menus, in fullscreen and in the pop-out window.
- The sliders show the gain beside the percentage above 100 %, e.g. "180% · +9.6 dB".
- Below 100 % the slider is in steps the ear takes as even as well: half way is about half as
  loud (−12 dB) rather than −6 dB. **A volume set below 100 % before this release is therefore
  quieter than it was**; move the slider up a little where that matters.
- Dragging the slider no longer rebuilds the audio path for every step, and boosted audio
  follows the output device chosen in the call when it changes.

### Diagnostics

- A volume change is written to the diagnostics log with its gain in dB and whether the limiter
  is in the path.
- Overlay: "Share audio flowing" is now "My share audio sending" (the own share's bitrate and
  level) and "Share audio received from <name>" for each member who is sharing a screen with
  audio. A member who is not sharing no longer turns it red while your own share is fine.
  "Receiving top layer" is per member too and is not shown where nobody shares. In the log the
  checks are `share_audio_send`, `share_audio_recv:<member>` and `top_layer:<member>`;
  `tools/diag-summary.py` reads both the new and the old form.

### Builds

- Built like 1.12.35-intercom.2: on a Linux machine, the Windows installer cross-built with
  wine. It is not code signed.

## Android 26.11.1-intercom.2

`android-v26.11.1-intercom.2`, based on Element X Android 26.11.1. The call library is now
InterCom's own fork of element-call-android 0.1.2 (`0.1.2-intercom.1`), a new submodule.

- **Phone audio in a screen share.** The sheet that now opens when you tap the share button has
  a "Share phone audio" switch, on by default: viewers hear what the phone plays (music, videos,
  games) as the share's own audio, with its own volume slider on the desktop. Android 10 or
  newer. Apps that forbid being recorded, and phone calls, are silent in it by Android's design.
- **Sharper screen share.** The screen is sent at its own resolution, up to 1440p on the long
  edge, at 30 fps, as a single layer of up to 10 Mbit/s (about 8 for a 1080 × 2400 screen)
  instead of 1280 px at 15 fps with simulcast. 1080p, 720p and 15 fps can be chosen in the same
  sheet; the choice is remembered. VP8 unless another codec is chosen in the developer options.
- **Equal grid layout.** Call settings → Preferences → Layout → Equal grid: every tile the same
  size, cameras, avatars and shared screens alike, shares uncropped, nothing in the spotlight,
  as large as the screen allows upright or sideways. Remembered. Double tap still fills the
  screen with one tile.
- The version name carries the InterCom revision and the version code grows with it.
- Known limitations: the phone audio is sent with the RTC core's default audio settings (Opus at
  up to 48 kbit/s, with silence suppression; stereo is not negotiated), not yet at music
  bitrate, which needs a change in the Rust core; a share received on the phone has no sound;
  no volume control per tile; a 1440p or 1080p share at 30 fps is demanding for a phone;
  arm64 only; not tested on a device before release.

## Android 26.11.1-intercom.1

First release of InterCom for Android (`android-v26.11.1-intercom.1`), based on Element X
Android 26.11.1 and element-call-android 0.1.2. Android versions are
`<Element X Android version>-intercom.<n>`.

- Own name, icon and application id (`com.c4g7.intercom.android`); installs next to Element X.
- Native MatrixRTC calls by default instead of the Element Call web view, with screen sharing
  (1280 px long edge, 15 fps: the preset of element-call-android, which has no option for it).
- OAuth client registration that Matrix Authentication Service accepts for the app's own
  redirect scheme.
- Push notifications through UnifiedPush only (no Firebase); a distributor app such as ntfy is
  required.
- No analytics, no bug report upload.
- Known limitations: the phone's audio is not part of a screen share; arm64 only; no automatic
  updates; not tested on a device before release.

## 1.12.35-intercom.2

A maintenance release: one visual fix and new release tooling. Calls, audio and layout are the
same as in 1.12.35-intercom.1.

### Fixes

- Sign-in page: the side panel with the logo was a flat grey in the InterCom Dark theme. The
  sign-in card is now one flat surface in the theme's colours, with a hairline border.

### Builds

- New: a GitHub Actions workflow that builds a release from the tagged source, the Linux archive
  on Linux and the Windows installer on Windows, and publishes it. The files of this release
  were still built like those of the first one: on a Linux machine, the Windows installer
  cross-built with wine. It is not code signed.
- The two source forks say at the top of their README that they are the InterCom forks.

### Unchanged since 1.12.35-intercom.1

For reference, the call features of the first release, all in this build as well:

- Volume above 100 % per participant and per screen share, with the fixes for it: the volume no
  longer jumps when a tile comes back below 100 %, and deafen silences boosted tiles too.
- Equal grid layout: every tile the same size, screen shares included.
- Linux: the share dialog lists the audio outputs (sinks) and the applications playing into
  them; several sources are mixed into the share and can be changed while sharing.
- Shortcuts in a call (Ctrl+Shift+M, Ctrl+Shift+D, Ctrl+Shift+V) and the same actions from the
  command line (`--toggle-mute`, `--toggle-deafen`, `--toggle-camera`, `--leave-call`); global
  on Windows while a call is on.

## 1.12.35-intercom.1

First public release. Based on Element Web / Desktop 1.12.35 and Element Call 0.29.0-rc.2.

### Calls and screen share

- Screen share at native resolution ("Auto": native, capped at 1440p; "Native": no cap), with
  presets for text (sharp, 30 fps, resolution never given up), motion (60 fps) and low bandwidth.
- Higher screen share bitrates (about 10 Mbps at 1080p, 15 Mbps at 1440p), kept within a
  configurable server egress budget that is shared between the viewers.
- Codec choice for screen share (Auto, VP9, AV1 where every viewer can decode it), custom bitrate
  and frame rate under "Advanced".
- The content hint asked for is kept for every codec, and video keeps flowing while the window is
  in the background.
- Fix: the microphone is no longer muted right after joining a call.
- Shortcuts in a call: Ctrl+Shift+M mutes, Ctrl+Shift+D deafens, Ctrl+Shift+V toggles the camera.
  The same actions from the command line (`intercom --toggle-mute`, `--toggle-deafen`,
  `--toggle-camera`, `--leave-call`) for a compositor's key bindings; global on Windows while a
  call is on.

### Audio

- Screen share audio, in stereo and without voice processing.
- Linux: share what plays into any PipeWire / PulseAudio output. The share dialog lists the
  outputs and the applications playing into each; several sources can be mixed and adjusted
  while sharing.
- Windows: system audio with the screen share, without the call's own sound.
- Volume per participant and per screen share, 0 to 200 %, remembered; "Mute for me".
- Calls never change the system's microphone volume.

### Layout and windows

- Fullscreen for every tile.
- Pop-out: any tile in its own window.
- Equal grid layout: every tile the same size, screen shares included.

### App

- Own name, icon, profile directory (`~/.config/InterCom`) and URL scheme; installs next to
  Element without sharing data with it.
- Flat dark and light themes.
- Hardware video decoding on Linux (VA-API) enabled by default.
- Call diagnostics: an overlay with live statistics for every track (Ctrl+Alt+D), a JSON-lines
  log per run, and `tools/diag-summary.py` to turn logs into verdicts.
- Windows x64 installer, cross-built from Linux (not code signed).

### Known limitations

- No hardware video encoding on Linux with NVIDIA GPUs (Chromium has no NVENC backend there).
- No macOS build.
- No automatic updates.
