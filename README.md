<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/brand/banner-dark.svg">
    <img src="docs/images/brand/banner-light.svg" width="100%" alt="Lattice: channels, calls and crisp screen sharing on Matrix. Desktop (Linux, Windows) and Android, based on Element, formerly InterCom.">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/c4g7-dev/Lattice/releases/latest"><img src="https://img.shields.io/github/v/release/c4g7-dev/Lattice?filter=v*-lattice.*&label=Desktop&labelColor=101013&color=6875f5" alt="Newest desktop release"></a>
  <a href="https://github.com/c4g7-dev/Lattice/releases?q=Android&expanded=true"><img src="https://img.shields.io/github/v/release/c4g7-dev/Lattice?filter=android-v*-lattice.*&label=Android&labelColor=101013&color=6875f5" alt="Newest Android release"></a>
  <img src="https://img.shields.io/badge/Linux-x64-6875f5?labelColor=101013" alt="Linux x64">
  <img src="https://img.shields.io/badge/Windows-x64-6875f5?labelColor=101013" alt="Windows x64">
  <img src="https://img.shields.io/badge/Android-arm64-6875f5?labelColor=101013" alt="Android arm64">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-AGPL--3.0-8d8d97?labelColor=101013" alt="Licence: AGPL-3.0"></a>
</p>

<p align="center">
  <a href="#download"><b>Download</b></a> ·
  <a href="docs/CHANGES-FROM-ELEMENT.md">What's different from Element</a> ·
  <a href="docs/UPDATES.md">Updates</a> ·
  <a href="docs/DESIGN.md">Design</a> ·
  <a href="docs/BUILDING.md">Build</a> ·
  <a href="CHANGELOG.md">Changelog</a>
</p>

![Lattice in a voice channel: the rail of spaces, text and voice channels with the people in the call, a LIVE badge, the Voice connected panel and a shared screen](docs/images/voice-channel.png)

Lattice is a modified build of [Element Web / Desktop](https://github.com/element-hq/element-web),
[Element Call](https://github.com/element-hq/element-call) and
[Element X Android](https://github.com/element-hq/element-x-android). It keeps what they do and
changes how calls look, sound and behave, and how rooms are arranged. It is an independent
project, not affiliated with or endorsed by Element.

> [!NOTE]
> **Lattice was called InterCom** up to desktop 1.12.35-intercom.14. An installed InterCom
> updates itself to Lattice and keeps its profile and sign-in. Version numbers read `…-lattice.N`
> since 1.12.36-lattice.21 (`…-intercom.N` before), and the installs from before still find them
> ([how](docs/UPDATES.md#the-version-label)). This repository was `c4g7-dev/InterCom` until
> 1.12.36-intercom.20; GitHub forwards the old address.
> [Why, and what an update changes](docs/UPDATES.md#from-intercom-to-lattice).

## A look

<table>
  <tr>
    <td width="33%"><img src="docs/images/overview.png" alt="A space with text and voice channels and a gallery of pictures"></td>
    <td width="33%"><img src="docs/images/call-over-chat.png" alt="A room with its call above the timeline"></td>
    <td width="33%"><img src="docs/images/screen-share.png" alt="A shared code editor large, the participants beside it"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Text and voice channels</b><br>Spaces as places, the people of a call under its channel</sub></td>
    <td align="center"><sub><b>The call above the chat</b><br>A shared screen and the talk about it, together</sub></td>
    <td align="center"><sub><b>A received screen share</b><br>At the screen's own resolution, with its sound</sub></td>
  </tr>
  <tr>
    <td><img src="docs/images/share-dialog.png" alt="The Share your screen dialog with presets and audio sources"></td>
    <td><img src="docs/images/equal-grid.png" alt="Every tile the same size, screen shares included"></td>
    <td><img src="docs/images/attachment-tray.png" alt="Three pictures and a file waiting above the composer, with a line of text being typed"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Share options and audio sources</b><br>Presets, codec, bitrate; mix what plays live</sub></td>
    <td align="center"><sub><b>Equal grid</b><br>Click a tile to focus it, pop it out, go fullscreen</sub></td>
    <td align="center"><sub><b>Attachments above the composer</b><br>Paste, drop or add; keep typing; Enter sends all</sub></td>
  </tr>
  <tr>
    <td><img src="docs/images/gallery.png" alt="Five pictures shown as one gallery"></td>
    <td><img src="docs/images/connection-card.png" alt="The connection card: ping, loss, server and transport"></td>
    <td><img src="docs/images/update-rail.png" alt="The update button in the rail and its card with what is new"></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Pictures as one gallery</b><br>Sent together, shown together, with a lightbox</sub></td>
    <td align="center"><sub><b>Connection at a glance</b><br>Signal bars that open ping, loss and transport</sub></td>
    <td align="center"><sub><b>Updates itself</b><br>Within minutes of a release, with what is new</sub></td>
  </tr>
</table>

<sub>Screenshots of the real interface against a made-up homeserver: the people, rooms, pictures
and screens in them do not exist, and the call's tiles in the pictures of the whole app are a
stand-in, as there is no media server behind it. More, with every change:
[docs/CHANGES-FROM-ELEMENT.md](docs/CHANGES-FROM-ELEMENT.md).</sub>

## What you get

<details open>
<summary><b>Calls and screen share</b></summary>

- Screen share at the screen's own resolution, with presets for text, motion and low bandwidth,
  about 10 Mbit/s at 1080p and 15 Mbit/s at 1440p, codec, bitrate and frame rate to choose
- One click on the share button shares with the settings of the last time; its chevron opens
  the dialog, which like every dialog of the call uses the whole window while the call stays as
  it is, every tile in its place
- While you share, **Edit stream** puts another window or screen into the stream without
  stopping it, turns a screen whose picture comes on its side upright (by itself on Hyprland
  before 0.57), switches the share's sound, and changes its quality (*Text / sharp*, *Motion /
  smooth*, *Low bandwidth*, resolution, frame rate) while the people watching keep watching
- Streams you choose to watch: a share waits for **Watch stream**, and nothing of it is
  downloaded until you press it (in a call of two it shows at once, or always if you like); an
  eye with a count on every stream shows who is watching
- Up to three screens or windows at once, both monitors or a game and its map: each a stream of
  its own, "Ada: screen 2", watched, edited and stopped on its own, with your streams in a bar
  above the call's controls
- Zoom into a shared screen: on a focused or full-screen stream, scroll or pinch up to 4× where
  the pointer is and drag around it
- The microphone stays on when you join; mute, deafen, camera and screen share on
  Ctrl+Shift+M / D / V / S and from the command line
- Signal bars that show the connection's quality and open its details (ping, loss, server,
  transport); a diagnostics overlay (Ctrl+Alt+D) and a log per run that a script turns into a
  verdict
- A private call does not end the moment the other person leaves: five minutes to stay, with a
  countdown

</details>

<details>
<summary><b>Audio</b></summary>

- Screen share audio in stereo, without voice processing
- Linux: share any PipeWire / PulseAudio output and mix several sources live; Windows: the
  system's sound, switched on and off while you share, or just the sound of the apps you pick
- Volume per person and per share from 0 to 200 %, with a limiter above 100 %, remembered
- Mute and deafen for the whole app, with or without a call; Lattice's own sounds, ringtone
  included, or yours
- Voice activity with a live meter and a sensitivity that follows the room's noise, or push to
  talk on any key or mouse button, with a release delay and two quiet sounds of its own; from the
  command line too, for a key that works in every window
- Noise suppression *Off*, *Standard* (the browser's) or *Strong* (RNNoise 0.2, which takes out
  keyboards, fans and voices in the background, for 20 ms of delay that only *Strong* costs)

<p><img src="docs/images/voice-settings.png" width="420" alt="Settings → Voice &amp; Video: Input mode with Voice activity chosen, Input sensitivity with Automatically determine on and a level meter, and Noise suppression Off, Standard and Strong"></p>

</details>

<details>
<summary><b>Channels and layout</b></summary>

- Spaces as places: text channels, voice channels with the people in them (who speaks, who is
  muted, who is live), a user panel at the bottom left
- One click drops you into a voice channel, without a lobby and without ringing anybody
- Calls in the timeline as one tile each: who is in it, how long, Join, missed or declined
- The call above the chat, an equal grid, one click to focus a tile, fullscreen and pop-out for
  every video tile, the pop-out kept on top of your other windows if you like
- The call's controls fit a phone's narrow screen, and its menus and dialogs open where they
  belong, without sliding or jumping

</details>

<details>
<summary><b>Invite links and welcome screens</b></summary>

- Invite links, as on Discord: *Invite people* gives a link to copy that lasts from 30 minutes to
  forever, for any number of uses or a few, and opens private spaces too where the server runs
  [Lattice Server](server/README.md#invite-links); the space's settings list its links, to revoke
  them
- *Join with an invite link* in the rail's + menu, and invite links in messages and on the invite
  page open in the app, with the space's name, topic and members before you join, and the
  invite's server when it is not yours
- A welcome screen for a space's new members: its description and up to five channels to start
  in, each a click away, written in the space's settings and shown once, on the desktop and
  Android

<p><img src="docs/images/welcome.png" width="760" alt="The Welcome screen tab of a space's settings, with the description and four channels to get started in, each with an emoji and a title, beside the welcome screen it makes: Welcome to Weather Harbour!, the description, and a row per channel under Get started"></p>

</details>

<details>
<summary><b>Roles</b></summary>

- Roles with colours, as on Discord: a name, a colour and a rank, made in the space's settings
  and given from a member's info or by right-clicking them in the member list, on the desktop and
  on Android
- A member's name takes the colour of their highest role, in the chat, the member list and their
  info, made lighter or darker where it would be hard to read
- Roles shown separately are groups of their own in the member list (*Admin — 2*), and a
  member's roles are chips under their name
- Roles only look: permissions stay Matrix's power levels. They are two state events of the
  space, so the Android app shows and edits the same, and Element simply ignores them

<p><img src="docs/images/roles.png" width="760" alt="The member list with the groups Admin and Moderator, the timeline with each name in its role's colour, a member's info with the chips Moderator and Regulars and a checkbox per role, and the space's settings → Roles with five roles in rank order"></p>

</details>

<details>
<summary><b>Messages</b></summary>

- Attachments wait above the composer: paste, drop or add pictures and files, keep typing,
  take one out again, and Enter sends them all, the pictures as one gallery with your text as
  the caption
- Paste and drop anywhere in a room, as on Discord: Ctrl+V with nothing focused goes to the
  message box, and files dropped anywhere in the window, the room list and the side panel
  included, go to the open room
- Pictures sent together are one gallery with a lightbox
- Pictures start uploading at once; a failed upload is tried once more
- A chat opens at its newest message, scrolled all the way down, also one you left scrolled up
  (*Remember where I was in each chat* brings back Element's way)
- Discord's way back: *You're viewing older messages* and **Jump to present** above the composer,
  *12 new messages since 14:32* and **Mark as read** along the top, which stays gone once read
- Links become quiet cards with the site's name, the page's title, a description and its
  picture, and cards that would only say the site's name are left out; YouTube, Vimeo and video
  links play in their card (Shorts upright and large) and pause when you leave the chat, waiting
  where they stopped; full screen from the card's corner, and a pop-out button beside it puts the
  video in a small player in a corner that stays while you change chats, upright for an upright
  video
- In encrypted chats, the preview each sender sent with their link, and your messages carry the
  previews of yours, so no server has to fetch the links
- A message with a link is in the chat the moment you send it; its card comes in under it

<p><img src="docs/images/link-previews.png" width="420" alt="Three messages with link cards: a news article with a wide picture, a YouTube video with a play button, and a wiki page with a small picture beside its text"></p>

</details>

<details>
<summary><b>App and updates</b></summary>

- Updates itself from these releases, before the window opens or with one click on the update
  button in the rail; a new release shows up within minutes, with what is new in it
- One quiet card over the user panel says that an update is ready, with **What's new ›**,
  *Later* and *Update*, readable at every width of the room list
- After an update, **What's new** shows the release's picture and its highlights under *New*,
  *Improved* and *Fixed*, with the full notes one click away
- Two near-black themes, Lattice Midnight and Lattice Dark in steps, the call following them,
  and a light one; own profile, installs next to Element
- The room's header and the side panel's are one height, with one line under both across the
  window, as the composer and the user panel are at the foot
- Settings over the whole window, one click from the cog, with their menu down the side; a call
  in its floating window stays above them
- A room you click answers in the same frame, with its name in place at once; its newest
  messages come first, and nothing in it moves once drawn

<p><img src="docs/images/update-card.png" width="760" alt="The update card at four widths for Lattice 1.12.36-intercom.20: ready with the first highlight, Later and Update; downloading with its bar; narrower; and the mark with Update alone"></p>

</details>

<details>
<summary><b>Android</b></summary>

- Native calls with screen sharing up to 1440p at 30 fps and the phone's audio in stereo, its
  quality changed while it runs (*Edit stream*) and held to the server's budget as the desktop's is
- Shared screens with sound, watched when you choose and with who is watching, as on the
  desktop, and several screens of one person each a tile of its own; a volume for every tile, an
  equal grid; mute and deafen that are kept across calls, with the app's own sounds and ringtone,
  and the desktop's sound when someone starts sharing
- Push to talk with a Talk button or a volume key, and voice activity with a level meter, as on
  the desktop; the phone's own noise suppression
- The desktop's message layout, everyone on the left in groups without bubbles (Element's bubbles
  to choose), and its rail of spaces beside their channels in categories, with a badge for what is
  new in each space
- The desktop's two near-black themes, Midnight and Dark, the call included; pictures sent
  together as one gallery, several sent at once
- Pictures and files wait above the message field while you type; Discord's bars for unread
  messages above and for the way back to the newest
- Calls as one tile in the chat; uploads with their progress and a retry; the connection's bars
  and card with a ping graph; a tile tapped large with the others in a strip; deafen in the
  small call bar; held sideways or on a tablet, nobody's name under the call's controls
- Voice channels, on by default as on the desktop: who is in each under its row, one tap to join
  without ringing anybody, new text and voice channels in a space
- The desktop's roles: names in their role's colour, roles shown separately as groups in the
  member list, a member's roles on their profile; made and given on the phone too
- Link previews, as on the desktop, made while you type so a message with a link goes at once; a
  card's video plays in the card and waits there when you leave the chat, pops out into a small
  window you drag to a corner (upright for a Short), or plays over the whole screen
- Invite links to copy or share, and a space's welcome screen, as on the desktop
- Notifications without ntfy or Google: a push connection of its own, used first where your
  server runs its own push server (as Lattice Server does) and wherever no distributor app is
  installed; a chat read on another device clears its notification
- The desktop's call controls: Decline on a ringing call, camera and screen share in the call
  bar, the share presets and one-tap sharing, mute and deafen without a call, a 1080p camera and
  a Calls section in Settings, the call's settings one tap on its gear; a call goes on without a
  microphone
- Updates itself and finds a release within minutes; after an update, What's new with the
  release's picture and highlights; no Firebase

</details>

## Compared to Element

| | | Element | Lattice |
| :-: | --- | --- | --- |
| <img src="docs/images/brand/icons/screen.svg" width="20" alt=""> | **Screen share** | 1080p at most, 5 Mbit/s, simulcast with a half-size layer | Native resolution (up to 1440p by default), presets, about 10–15 Mbit/s, egress budget; one click shares with the last settings, the dialog uses the whole window; another window or screen, or another quality, without stopping, sideways screens turned upright; streams watched only when you choose, with who is watching; up to three screens at once, each its own stream; zoom into a shared screen |
| <img src="docs/images/brand/icons/audio.svg" width="20" alt=""> | **Share audio** (desktop) | None | Linux: PipeWire / PulseAudio outputs, mixed live; Windows: system sound, switched while sharing, or single apps |
| <img src="docs/images/brand/icons/volume.svg" width="20" alt=""> | **Volume** | 0–100 % in a menu, forgotten | 0–200 % on the tile, +12 dB through a limiter, remembered |
| <img src="docs/images/brand/icons/grid.svg" width="20" alt=""> | **Layouts and windows** | Grid and spotlight | Equal grid, click to focus, fullscreen and pop-out per tile (kept on top if you like), the call above the chat |
| <img src="docs/images/brand/icons/voice.svg" width="20" alt=""> | **Voice** | Video rooms with a lobby; mute per call; the browser's noise suppression, on or off | Voice channels: one click, no ringing, who is in them; mute and deafen for the whole app, with shortcuts; voice activity or push to talk, on the desktop and Android; RNNoise as *Strong* noise suppression |
| <img src="docs/images/brand/icons/roles.svg" width="20" alt=""> | **Spaces and roles** | Invites by name, or a public space's address; power levels: Admin, Moderator, a number | Invite links that open private spaces too (with Lattice Server); a welcome screen for new members; roles with a name, colour and rank on top of the power levels: coloured names, groups in the member list, chips on a profile; on the desktop and Android |
| <img src="docs/images/brand/icons/messages.svg" width="20" alt=""> | **Links** | Previews from the homeserver in unencrypted rooms (Element X: none); videos open in the browser | Quiet cards, empty ones left out; YouTube, Vimeo and video links play in the card and wait there when you leave the chat, Shorts upright and large, full screen from the card, and a button that pops them out into a mini player, upright for upright videos; in encrypted chats the sender's own previews, and yours sent with your links; on the desktop and Android |
| <img src="docs/images/brand/icons/picture.svg" width="20" alt=""> | **Pictures and files** | A dialog per upload, one tile per picture | Attachments above the composer while you type, pasted or dropped anywhere in the room; galleries with a lightbox; faster uploads |
| <img src="docs/images/brand/icons/look.svg" width="20" alt=""> | **Look** | Element's themes | Two near-black themes, Midnight and Dark in steps, one accent, no shadows, a Discord-like arrangement, settings over the whole window |
| <img src="docs/images/brand/icons/desktop.svg" width="20" alt=""> | **Desktop app** | Squirrel updates on Windows and macOS | Self-updater on Linux and Windows that finds a release within minutes and shows what is new, call diagnostics, VA-API video on Linux |
| <img src="docs/images/brand/icons/android.svg" width="20" alt=""> | **Android** | Calls in a web view; the native path (off) shares 1280 px / 15 fps without audio | Native calls, 1440p / 30 fps share with phone audio, its quality changed while it runs, per-tile volume, deafen, push to talk, the desktop's look, message layout, rail of spaces and sounds, voice channels, galleries, push without Firebase or an extra app, a self-updater that finds a release within minutes |

Every change, with screenshots and the release that brought it:
[docs/CHANGES-FROM-ELEMENT.md](docs/CHANGES-FROM-ELEMENT.md).

## Download

Desktop and Android are released together, each as a release of its own with the same revision.
On the [releases page](https://github.com/c4g7-dev/Lattice/releases) their titles start with
**[Desktop]** or **[Android]**. A title that ends *(for … -intercom.20 and older)* is a release's
bridge for older installs: download from the release itself, whose version reads `lattice`.

| | Platform | File | How |
| :-: | --- | --- | --- |
| <img src="docs/images/brand/icons/linux.svg" width="20" alt=""> | **Linux** x64 | `Lattice-<version>-linux-x64.tar.gz` | Unpack and run `./intercom` (or `./lattice`) |
| <img src="docs/images/brand/icons/windows.svg" width="20" alt=""> | **Windows** x64 | `Lattice-Setup-<version>-x64.exe` | Per-user installer, not code signed: SmartScreen asks once (*More info* → *Run anyway*) |
| <img src="docs/images/brand/icons/android.svg" width="20" alt=""> | **Android** arm64 | `Lattice-Android-<version>-arm64-v8a.apk`, in the newest **[Android]** release | See [docs/ANDROID.md](docs/ANDROID.md) |

<details>
<summary>Version numbers, checksums and the files named <code>InterCom-…</code></summary>

- **Version numbers.** Desktop `1.12.36-lattice.N` (based on Element Web 1.12.36; 1.12.35 up to .18), Android
  `26.11.1-lattice.N` (based on Element X 26.11.1). The number after `lattice.` is Lattice's
  revision, the same on both from 14 on (Android went from 7 to 14). Up to .20 the versions read
  `intercom.N`; those installs read nothing else, so from .21 on each release also has a
  **bridge**, the same files under the tag `v…-intercom.N` (`android-v…-intercom.N`) of the same
  revision, which they update through ([how](docs/UPDATES.md#the-version-label)). For a download
  by hand, take the release, not its bridge.
- **Checksums.** Check a download against `SHA256SUMS` from the same release with
  `sha256sum -c SHA256SUMS --ignore-missing`.
- **`InterCom-…` files.** The desktop releases from 1.12.35-intercom.15 to .20 have each file a
  second time under the name from before the rename, and an Android bridge has its APK under
  that name: the same files, for the updaters that look for them. Take the `Lattice-…` ones.

</details>

Both apps then update themselves: [docs/UPDATES.md](docs/UPDATES.md).

## Quick start

```sh
tar -xzf Lattice-*-linux-x64.tar.gz
cd intercom-*/
./intercom
```

Sign in with any Matrix account; choose *Edit* on the sign-in screen for your own homeserver.
Settings and sessions are kept in `~/.config/InterCom` (`%APPDATA%\InterCom` on Windows), where
they were before the rename.

- In a call: **Ctrl+Shift+M** mutes, **Ctrl+Shift+D** deafens, **Ctrl+Shift+V** toggles the
  camera, **Ctrl+Shift+S** starts or stops the screen share, **Ctrl+Alt+D** shows the
  diagnostics.
- `intercom --toggle-mute` (also `--toggle-deafen`, `--toggle-camera`, `--toggle-screenshare`,
  `--leave-call`) does the same from outside, for example from a Wayland compositor's key binding.
- Push to talk (Settings → Voice & Video → *Input mode*) works with its key while Lattice has the
  focus. For a key that works in every window, let the compositor run `intercom --ptt-down` when
  it goes down and `intercom --ptt-up` when it comes up. In Hyprland, for the forward side button
  of the mouse:

  ```ini
  bind  = , mouse:276, exec, intercom --ptt-down
  bindr = , mouse:276, exec, intercom --ptt-up
  ```

  `mouse:275` is usually the back button (`wev` shows a button's number); a key is written as
  for any bind (`bind = , F13, …`). With `bindn` and `bindrn` the key also reaches the window
  that has the focus. Push to talk never unmutes: muted or deafened, the key sends nothing.
- `--no-hw-video` turns off hardware video, `--enable-quic` turns HTTP/3 back on, `--profile
  <name>` uses a separate profile, `--help` lists the rest.

Building from source: [docs/BUILDING.md](docs/BUILDING.md).

## Design

<p>
  <img src="docs/images/brand/lattice.svg" width="72" height="72" alt="The Lattice icon">
  &nbsp;
  <img src="docs/images/brand/lattice-loading.svg" width="72" height="72" alt="The mark while loading">
  &nbsp;
  <img src="docs/images/brand/lattice-connecting.svg" width="72" height="72" alt="The mark while connecting">
  &nbsp;
  <img src="docs/images/brand/lattice-speaking-tile.svg" width="72" height="72" alt="The speaking indicator">
</p>

Lattice is meant to be calm to sit in and easy to read when somebody shares text. The surfaces
are near black and neutral. In Lattice Midnight, the default, the room list, the chat and the call
are one surface with the rail a shade darker, parted by hairlines instead of shadows, what sits on
them a quiet step up, and what is chosen one more; Lattice Dark puts the rail, the room list and
the chat on steps of their own. One accent marks what is selected or unread; green marks who
speaks.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/brand/palette-dark.svg">
  <img src="docs/images/brand/palette-light.svg" alt="The colours of Lattice Midnight: base #070708, raised #131316, selected #222227, pressed #32323a, text #f0f0f3, secondary #8d8d97, accent #6875f5, speaking #129a78, leave #ff5b55">
</picture>

| Lattice Midnight | Lattice Light |
| --- | --- |
| ![A space in Lattice's dark theme](docs/images/overview.png) | ![The same space in Lattice Light](docs/images/light-theme.png) |

Surfaces are rounded, 8 px for rows and menus, 12 px for tiles, cards and the composer. The
arrangement is the one people know from Discord: a rail of spaces, text and voice channels,
grouped messages, the voice panel at the bottom left. The sounds are Lattice's own, made from
sine waves, the ringtone and the ringback too. The mark moves while the app loads, while a call
is joined and beside whoever speaks, and stands still with reduced motion. More, with the full
set of tokens: [docs/DESIGN.md](docs/DESIGN.md).

## Server requirements

Lattice talks to standard Matrix servers; nothing specific to it is needed, except for invite
links to private spaces, which need Lattice Server's invite service. Calls have the
requirements of Element Call.

**No server yet?** [Lattice Server](server/README.md) sets one up on a single Linux machine with
one interactive installer: Synapse, Matrix Authentication Service, LiveKit with the MatrixRTC
Authorization Service, TURN, ntfy for push, the service behind invite links and TLS, tuned for
Lattice and built only from the official upstream images (one command updates them). It
includes a doctor that checks any server from outside: `server/doctor example.org`.

<details>
<summary>What calls need</summary>

- a homeserver such as [Synapse](https://github.com/element-hq/synapse) with the MatrixRTC
  settings Element Call documents, and
  [Matrix Authentication Service](https://github.com/element-hq/matrix-authentication-service)
  where the homeserver signs in through it
- a [LiveKit](https://github.com/livekit/livekit) SFU with
  [lk-jwt-service](https://github.com/element-hq/lk-jwt-service), **advertised as a LiveKit
  transport with `livekit_service_url`** (in `.well-known/matrix/client` or the homeserver's
  MatrixRTC transports). A server that advertises only an `m.livekit` transport
  with the SFU's URL alone is not supported by the Android app's native calls.

Recommended: enable VP9 and AV1 in LiveKit (`room.enabled_codecs` in `livekit.yaml`), which need
far fewer bits for shared text, and give the SFU enough uplink for the share bitrates above.

Optional: tell Lattice how much the server can send to calls, and shares and cameras are held to
it, divided by the people watching (from .19):

```json
"io.lattice.media": { "server_egress_budget_mbps": 80 }
```

in `.well-known/matrix/client`, about 80 % of the server's uplink in Mbit/s.

</details>

## Status and known limitations

Lattice is an independent community fork, published as is.

<details>
<summary>The list</summary>

- No hardware video encoding on Linux with NVIDIA GPUs: Chromium has no NVENC backend there.
  Decoding works with `nvidia-vaapi-driver`.
- The builds are not code signed; updates are checked against the checksums of the release they
  come from, which is no proof of who made them.
- macOS is not built.
- Sharing an output's audio on Linux needs `pactl` and PipeWire (with `pipewire-pulse`) or
  PulseAudio. See [docs/AUDIO-LINUX.md](docs/AUDIO-LINUX.md).
- Voice channels are Lattice's reading of rooms of the type `org.matrix.msc3417.call`, on the
  desktop and on Android. Other clients (Element, Element X) show them as ordinary rooms with a
  call button: joining works, without the channel view, the list of people or the one-click join.
  The first person to join from another client still sends Matrix's call notification.
- Of somebody who shares several screens at once, Lattice before 1.12.36-lattice.24 and
  26.11.1-lattice.24, Element Call and Element X show one, the first.
- On Wayland a pop-out cannot stay on top of other windows (Wayland lets no window put itself
  there), and a stream whose window or screen gives less than the quality chosen in Edit stream
  (a lower frame rate, say) has to be shared again for more: the app cannot capture it again
  without the picker there.
- Attachments sent together carry Lattice's own marker (`io.intercom.gallery`); other clients
  show them as the separate messages they are.
- Roles are Lattice's own state events (`io.lattice.roles`, `io.lattice.member_roles`): other
  clients show no colours, groups or chips. Roles grant nothing (permissions stay the power
  levels).
- A space's welcome screen is Lattice's own state event too (`io.lattice.welcome`): other clients
  show none, and on Android it is shown but not set up. Invite links need Lattice Server's invite
  service (on another server Lattice offers a public space's address); on Android a space's links
  cannot be listed or revoked.
- Lattice for Android's own push connection, used where no distributor app such as ntfy is
  installed, goes through the homeserver's own ntfy where it names one (Lattice Server does),
  else through ntfy.sh unless another push server is set: that server sees when pushes arrive
  and their room and event IDs, never the text, the sender or the room's name.
- On Samsung Galaxy phones, **Auto Blocker** blocks installing the APK and the app's own
  updates until it is switched off (Settings → Security and privacy → Auto Blocker). See
  [docs/ANDROID.md](docs/ANDROID.md#if-the-apk-does-not-install).
- Push to talk outside Lattice's window needs the desktop to run `--ptt-down` and `--ptt-up`
  (see the Quick start). Electron's global shortcuts only say that a key was pressed, never that
  it was let go, so Lattice registers none for push to talk: on Windows it works while Lattice
  has the focus, or with a tool that runs the two commands.
- *Strong* noise suppression needs the microphone at 48 kHz, which is what the browser delivers
  whenever echo cancellation is on (the default). With echo cancellation off and a microphone at
  another rate, the settings say so and the browser's own suppression runs instead.
- Voice activity, push to talk and *Strong* need a Chromium-based browser (the desktop app is
  one): in Firefox and Safari the call sends the microphone as it is, and its settings say so.
- Some names did not change with the app's: the profile directory, the executable (`intercom`,
  `InterCom.exe`), the `INTERCOM_…` environment variables and the version numbers. That is on
  purpose, see [docs/UPDATES.md](docs/UPDATES.md#from-intercom-to-lattice).

</details>

Bugs in Lattice's changes belong in this repository's
[issues](https://github.com/c4g7-dev/Lattice/issues), not upstream.

## Documentation

| | |
| --- | --- |
| [What's different from Element](docs/CHANGES-FROM-ELEMENT.md) | Every change, with screenshots and the release that brought it |
| [Design](docs/DESIGN.md) | The reasoning, the mark and the tokens |
| [Updates](docs/UPDATES.md) | How both apps update themselves; from InterCom to Lattice |
| [Android](docs/ANDROID.md) | Features, push notifications, installing and troubleshooting |
| [Lattice Server](server/README.md) | Your own server for Lattice: installer, doctor, updates, backups |
| [Sharing audio on Linux](docs/AUDIO-LINUX.md) | Outputs, mixes and your own virtual devices |
| [Call diagnostics](docs/DIAGNOSTICS.md) | The log of a run and the script that reads it |
| [Building](docs/BUILDING.md) | Desktop, Android and releases |
| [Releasing](docs/RELEASING.md) | What belongs to a release besides the build |
| [Changelog](CHANGELOG.md) | Every release |

## Where the code is

This repository holds the documentation, the release tooling and links (git submodules) to the
forks that contain the app's code — GitHub's language bar above counts only this repository's
own small helper scripts (Shell, Python), which never run inside the app. Each link points to a
fork on its `intercom` branch (the branch kept its name):

| Fork | What | Language |
| --- | --- | --- |
| [lattice-element-web](https://github.com/c4g7-dev/lattice-element-web) | Desktop app, chat, channels, theme, updater | TypeScript / React |
| [lattice-element-call](https://github.com/c4g7-dev/lattice-element-call) | Calls, screen share, share audio, layouts | TypeScript / React |
| [lattice-element-x-android](https://github.com/c4g7-dev/lattice-element-x-android) | Android app | Kotlin |
| [lattice-element-call-android](https://github.com/c4g7-dev/lattice-element-call-android) | Android calls, phone screen share | Kotlin |
| [lattice-matrix-rust-rtc](https://github.com/c4g7-dev/lattice-matrix-rust-rtc) | Android call core (MatrixRTC, LiveKit) | Rust |

Media itself runs in native code: WebRTC inside Chromium on the desktop, the Rust core on
Android. Clone with `--recurse-submodules` to get everything.

## License and trademarks

Lattice is free software under the [GNU Affero General Public License v3.0](LICENSE).
It is based on Element Web, Element Desktop, Element Call and Element X Android, copyright New
Vector Ltd and Element Creations Ltd, used under AGPL-3.0; Lattice's modifications are released
under the same license. See [NOTICE](NOTICE).

"Element" is a trademark of New Vector Ltd and "Matrix" is a trademark of The Matrix.org
Foundation C.I.C. Lattice is not an Element product and is not affiliated with, endorsed by or
supported by Element or The Matrix.org Foundation.
