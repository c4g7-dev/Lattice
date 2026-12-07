# What Lattice changes compared to Element

Lattice is Element Web / Desktop 1.12.36 with Element Call 0.29.0, and Element X Android
26.11.1 with element-call-android 0.1.2 and matrix-rust-rtc 0.5.0, changed in the places listed
here. Everything else is Element as it is.

- **Element** is what the upstream release does at that version. A dash means it has nothing of
  the kind.
- **Since** is the Lattice release that brought the change: `.4` is desktop 1.12.35-intercom.4,
  `A.2` is Android 26.11.1-intercom.2. The details are in the [changelog](../CHANGELOG.md).

The screenshots were taken from the real interface against a made-up homeserver. The people,
rooms, pictures and shared screens in them do not exist. There is no media server behind that
homeserver: in the pictures of the whole app during a call, the call's tiles and controls are a
stand-in drawn to match the real ones, and everything around them (and every dialog, card and
button shown on its own) is the app itself.

**Contents:** [Calls & screen share](#calls--screen-share) ·
[Audio](#audio) · [Layouts & windows](#layouts--windows) ·
[Channels & voice channels](#channels--voice-channels) ·
[Invite links & welcome screens](#invite-links--welcome-screens) · [Roles](#roles) ·
[Messages, galleries & uploads](#messages-galleries--uploads) · [Link previews & videos](#link-previews--videos) ·
[Look](#look) · [App, updates & diagnostics](#app-updates--diagnostics) · [Android](#android)

## Calls & screen share

| A received screen share, large | The share dialog, over the whole window |
| --- | --- |
| ![A call with a shared code editor large and the participants in a strip beside it](images/screen-share.png) | ![The "Share your screen" dialog in two columns over the dimmed app: presets, resolution, frame rate, audio sources in groups](images/share-dialog.png) |

| The share button: share at once, or open the settings | The same dialog in a small window |
| --- | --- |
| ![The call's controls: the microphone and the camera, each with a chevron for its devices, the share button in two parts, reactions and hang up](images/share-button.png) | ![The share dialog in one column in a narrow window](images/share-dialog-small.png) |

| Change | Element | Lattice | Since |
| --- | --- | --- | --- |
| Before a share | Straight to the system's picker. Quality only behind a developer setting, off by default | The share button has two parts. The button **shares at once** with the settings of the last share (the first time on a device it opens the dialog); the chevron opens **"Share your screen"**: *Optimise for* as cards, *Resolution*, *Frame rate*, *Advanced*, and *Share audio* with the sources in groups, a search, *All* / *None* and a volume per source. A line says what the share will be. Every choice is kept in the profile, over restarts | .1, .14 |
| A saved audio source that is gone | — | The share starts without it and says so in a notice; the source stays chosen for when it is back | .14 |
| The call's dialogs | Inside the call's frame, as small as the part of the window the call has | Over the **whole window**, the app dimmed behind: the share dialog, the audio sources of a running share, the call's settings, reactions, the device menus. The call stays in place and is not loaded again, and nothing in it moves while one is open: it keeps its size and its layout, the same tiles in the same places (until .15 the tiles were laid out anew for the window's size and went back on closing). In the pop-out, a browser tab or another client: inside the call, as before | .14, .16 |
| The share settings from the user panel | — | The chevron beside the share button in the user panel opens the share dialog over the whole window **where you are**, the rest dimmed, wherever the call is (its own room, the small picture in a corner, hidden); until .20 it took you to the call's room and moved the call | .21 |
| Changing a running share | To show another window or screen, the share is stopped and started again | **Edit stream**, the chevron beside the share button and in the user panel while you share: what is shared ("Screen: DP-3", "Window: …" where the app can tell), **Change window or screen**, which puts another one into the same stream without stopping it (the people watching keep watching, the sound you chose and the marks of a running share stay; a source that cannot be shared leaves the stream as it was, and the picker closed changes nothing), the turn of a screen, and the share's sound | .22 |
| A screen on its side | Sent as the system delivers it | **Turned upright** before it is encoded (on the graphics card where there is one), so viewers need nothing new: by itself on Hyprland before 0.57, which delivers a rotated monitor's picture on its side; anywhere else **Rotate** in Edit stream turns it by 90°, 180° or 270°, remembered per screen. A screen turned upright is not halved by the automatic size limit | .22 |
| Watching a share | Every share in the call is received by everyone in it | **Opt-in**, as on Discord: someone else's share shows their picture, "… is streaming" and **Watch stream**, and nothing of it is received until that is pressed (on the desktop it is not subscribed to; on Android it is paused on the server). **Stop watching** gives the bandwidth back, and while nobody watches the sharer sends nothing for it. Watched by itself with *Watch streams automatically* (the call's Preferences, off by default), in a call of two, and when the same person shares again within a minute of a share you watched; a share you stopped watching stays stopped | .23, A.23 |
| Who is watching | — | An **eye and a count** on every stream, and while you share beside the share button (on Android in the *You're sharing your screen* banner); pointed at or tapped, the names. People on older apps, which receive every share, are counted and marked *Older app*. Each device tells the call's other devices what it watches in `io.intercom.watching`, an end-to-end encrypted to-device message, `{"v": 1, "room_id": …, "device_id": …, "watching": [{"user_id": …, "device_id": …}]}`: the whole set each time (at most 32), sent a quarter of a second after a change and to each device that joins the call, never into the room, so people outside the call learn nothing. A device that has said nothing 10 s after joining counts as an older app | .23, A.23 |
| The microphone's and camera's menus | A long device name wraps over several lines; the system's scrollbar | A long device name is **cut off with "…"** and whole in its tooltip; the devices on the menu's own background, without dark bands under the section names and between the sections; a thin scrollbar of the menu's own; never taller than the window, the list fading out at the bottom while more is below | .16 |
| Presets | — | **Text / sharp** (30 fps, resolution never given up), **Motion / smooth** (60 fps), **Low bandwidth** (720p, 15 fps) | .1 |
| Resolution | 1920 × 1080 at most | **Auto (native, max 1440p)**: the screen's own size up to 1440 lines; a larger screen is scaled down by a whole factor, so 4K is sent at 1080p. **Native (no cap)**, 1440p, 1080p | .1 |
| Encoding | 5 Mbit/s, VP8, simulcast with a half-size layer, no content hint | One layer at full size: about 10 Mbit/s at 1080p and 15 Mbit/s at 1440p. The content hint of the preset is kept for every codec. A share, a fullscreen tile and a popped-out tile ask for the best layer; video keeps flowing while the window is in the background | .1 |
| Codec, bitrate, frame rate | Only through a developer setting | *Advanced*: codec Auto (VP8), VP8, H.264, VP9 or AV1 (every viewer must be able to decode it; nothing checks that); custom bitrate up to 80 Mbit/s; custom frame rate up to 120 | .1 |
| Server egress budget | — | `server_egress_budget_mbps` (bundled: 300). A share gets at most 80 % of the budget divided by the number of viewers, followed live; below a floor the frame rate drops, not the resolution. A custom bitrate ignores the budget, with a warning | .1 |
| The server's own budget | — | Read from the homeserver's `.well-known/matrix/client`, `"io.lattice.media": {"server_egress_budget_mbps": N}` (Lattice Server publishes 80 % of its uplink): what one person sends is held to N divided by the people watching: the share's sound counts first, then the share and the camera's full layer divide the rest in proportion to their quality (until .21 each took all of it), neither below the floor that keeps it readable (1.5 Mbit/s for 1080p), a camera turned off nothing, and none above what was chosen, a custom bitrate included; *Limited by the server to …* in the share dialog, whose estimate counts the camera and the sound, and the connection card. Without it, the bundled budget as before | .19, .22 |
| Camera | 720p, 1.7 Mbit/s | 1080p, 6 Mbit/s | .1 |
| Muted after joining | A failed first publication turns the microphone switch off: you show as muted | The switch stays on and publishing is tried again until it works; a microphone that drops out and comes back returns to what you chose | .1 |
| Large calls | Joins muted from eight participants on | Joins as your microphone switch says | .1 |
| Missing or blocked devices | The call greys out the microphone and camera button without saying why | **Four states, shown alike** in the call's controls, the lobby, the device menus and the user panel: on, muted, *no device*, *access blocked*. A device that is not there keeps its icon with a red no-entry badge, says why in its tooltip ("No microphone found", "Camera access blocked — check system settings") and cannot be pressed; your mute is left as it is. The call tells the app (`audio_state`, `video_state`, `can_share_screen`); without a call the app looks itself | .14 |
| Alone in a private call | A one-to-one call ends the moment the other side leaves | You stay for **5 minutes** (3, 5, 10 or never, in Settings → Lattice → Calls), with a countdown in the call and in the user panel, *Stay* and *Leave now*; somebody coming back cancels it, and when it runs out a notice says why you were disconnected. Private rooms only: voice channels and public rooms never count down | .14 |
| Deafen | — | Nothing of the call is heard (boosted tiles and shares included), the microphone is off, a banner says so | .1 |
| Shortcuts | `m`, `v`, space and others inside the call view | In addition **Ctrl+Shift+M** (mute), **Ctrl+Shift+D** (deafen), **Ctrl+Shift+V** (camera), **Ctrl+Shift+S** (screen share), in the call and in the app's window (there all but mute only during a call); global on Windows during a call (M and D). The same from the command line: `--toggle-mute`, `--mute`, `--unmute`, `--toggle-deafen`, `--toggle-camera`, `--toggle-screenshare`, `--leave-call`; push to talk with `--ptt-down` and `--ptt-up` | .1, .6, .14, .18 |
| Connection quality | — | The **signal bars** of the call strip show the quality (3 green / 2 amber / 1 red, from ping and packet loss: good under 120 ms and 2 %, fair under 250 ms and 6 %), and open a **connection card**: ping with a graph of the last minute, packet loss both ways, jitter, media server, transport (UDP / TCP / TURN relay), encryption, microphone codec and bitrate, the screen share's size, frame rate and bitrate, and "Open diagnostics". The call sends `io.intercom.conn_stats` (the quality on change; the details once a second only while the card is open, asked for with the call actions `connection-details-on` / `-off`); a call that does not send it shows plain connected bars. Level changes are logged as `conn_quality` | .14 |
| Diagnostics | Connection statistics on tiles, behind a developer setting | An overlay (**Ctrl+Alt+D**) with live statistics of every track and checks per member, a sharpness test pattern, a PNG snapshot of a share. See [DIAGNOSTICS.md](DIAGNOSTICS.md) | .1, .3, .4 |

## Audio

The tile volume is in the [Layouts & windows](#layouts--windows) screenshot, the share audio
sources in the share dialog above.

| Change | Element | Lattice | Since |
| --- | --- | --- | --- |
| Share audio on the desktop | Element Desktop asks the system for video only: a share has no sound | **Linux:** any PipeWire / PulseAudio output, listed with the apps playing into it, plus inputs; several sources mixed live, each with 0–200 % and mute, changeable while sharing (*Share audio sources*; the system's sound as a whole is not offered there, as the desktop's picker never gives it). **Windows:** the system's sound, without the call's own where Electron supports that, switched between *No audio* and *System audio* while sharing, without picking the window again; or **single apps** (Windows 10 version 2004 or later): *Chosen sources* lists the apps with windows, the app of the shared window first and ticked, which follows a change of window; each app is captured with the programs it starts and mixed like the sources on Linux, never with the call's own sound. See [AUDIO-LINUX.md](AUDIO-LINUX.md) | .1, .22, .23 |
| Share audio quality | Where a browser adds audio: mono, 48 kbit/s, silence left out | Stereo, 192 kbit/s, nothing left out, no echo cancellation, noise suppression or gain control | .1 |
| Volume per person and per share | 0–100 % in the tile's menu, forgotten after the call | **0–200 %** right on the tile, in fullscreen, in the pop-out and in the menus. 100–200 % is 0 to +12 dB through a limiter ("180% · +9.6 dB"); below 100 % on a curve the ear hears as even. Remembered per person and per share | .1, .3 |
| The system's microphone volume | WebRTC may turn it down | Never changed by a call | .1 |
| Automatic gain control | On | Off by default on the Linux desktop, where it lowers the input for every other app | .1 |
| Mute and deafen | Mute belongs to the call | **One state for the whole app**, as in Discord: works with or without a call, kept over restarts, every call is joined with it. Changed from the user panel, the call, the shortcuts, the command line and the tray | .6 |
| Sounds | Element Call's join and leave sounds; Element's ring and ringback | **Lattice's own**, made from sine waves: joining and leaving (you and others), mute, unmute, deafen, undeafen, and the ringtone of a call coming in and the ringback of a call going out, both soft loops. One chime for several arrivals within 1.5 s; deafened you hear only your own. Your own files `join`, `leave`, `mute`, `unmute`, `deafen`, `undeafen`, `ringtone`, `ringback` (.ogg, .mp3, .wav, up to 2 MB) in `<profile>/sounds/` replace them. The built-in files are in `element-web/apps/web/res/media/intercom/`, where the Android app takes them from | .7, .9, .14 |
| Input mode | The microphone is sent whenever it is on | **Voice activity** (the default) or **push to talk**, in the call's audio settings and in Settings → Voice & Video, which share them: a change in one shows in the other and applies to a call that is on. While the microphone is closed the call sends digital silence, so nobody hears the room and the speaking ring follows the voice | .18 |
| Voice activity | — | Opens on the first loud 2.5 ms of a word, without delaying anything, and stays open 220 ms after it, so that neither the start nor the end of a word is cut. **Automatically determine input sensitivity** (on by default) puts the threshold 14 dB above the room's noise, the quietest 100 ms of the last 1.6 s; off, a slider sets it. A live meter shows the level, the threshold and, in green, when the voice goes through | .18 |
| Push to talk | Hold space while muted, in the call's view | **Any key or mouse button** (middle and side buttons), recorded in the settings; a **release delay** (200 ms by default, 0–1000 ms) so that the last word is not cut; two short sounds of Lattice's own, a rising and a falling glide, at the volume of the call's other sounds. Works in the call and in the app's window while Lattice has the focus, and from anywhere with `--ptt-down` / `--ptt-up` run by the compositor's key binding (Hyprland: `bind` and `bindr`). Never unmutes: muted or deafened, the key sends nothing and plays nothing | .18 |
| Noise suppression | The browser's, on or off (a developer setting in the call; Element's switch does not reach Element Call) | **Off**, **Standard** (the browser's) or **Strong**: RNNoise 0.2 in a worker of its own, which takes out keyboards, fans and voices in the background. Only *Strong* adds delay, RNNoise's own 20 ms; *Off* and *Standard* send each 10 ms of sound as it comes (0.2 ms later, measured). *Strong* needs 48 kHz, which the browser delivers whenever echo cancellation is on; otherwise the browser's suppression runs and the settings say why | .18 |

## Layouts & windows

| Equal grid: every tile the same size, shares included | One click focuses a tile; volume to 200 %, pop-out, fullscreen |
| --- | --- |
| ![Seven tiles of one size: two screen shares and five people](images/equal-grid.png) | ![A focused screen share with its volume at 160 % and the pop-out and fullscreen buttons](images/tile-focus.png) |

| The call above the chat, with a bar to resize it |
| --- |
| ![A room with its call above the timeline and a bar to resize it](images/call-over-chat.png) |

| Change | Element | Lattice | Since |
| --- | --- | --- | --- |
| Equal grid | Grid and Spotlight; a screen share switches the call to Spotlight | A third layout, **Equal grid**: every tile 16:9 and the same size, screen shares included and uncropped, nothing promoted. Kept for the next call | .1 |
| Focus a tile | No click action on a tile | **One click** shows a tile large with the others in a strip; another click or Escape goes back. A camera clicked while a screen share is large becomes the large one, and every share that is not large gets a tile at the top of the strip, a click away; in the expanded view, a click on the picture-in-picture brings the strip back | .4, .21 |
| Fullscreen | Only the spotlight tile | Every tile that shows video: its button or a double click | .1 |
| Pop-out | — | **Open in a separate window**: any video tile in a window of its own, with volume and fullscreen | .1 |
| Call above the chat | The call fills the room; the chat is a side panel | **The call above the timeline and composer** of an ordinary room, with a bar to drag (or arrow keys, Home, End). The chevron folds the call away; *Call only* gives it the whole room. Height and choice are remembered. In a short call the controls fade in over it when pointed at and no tile moves; a wide, short call keeps the people beside the large tile, in a second column where one is not enough | .4, .21 |
| Room list during a call | Folds away when you join | Stays | .5 |

## Channels & voice channels

| The user panel: in a call, muted, without devices, in a narrow room list | The connection card | Alone in a private call |
| --- | --- | --- |
| ![Four states of the panel at the bottom left: Voice connected with Camera and Share screen; the microphone muted; microphone and camera with a red no-entry badge; icons only](images/user-panel-states.png) | ![The connection card over the user panel: ping with a graph, packet loss, jitter, server, transport, encryption](images/connection-card.png) | ![The call strip with "Alone · leaving in 4:59", Stay and Leave](images/alone-countdown.png) |

| In a voice channel: who speaks, who is muted, who shares (LIVE) | A space's "+" menu |
| --- | --- |
| ![The Lounge voice channel joined: its people under it, bars beside the one who speaks, a struck-out microphone beside the one who is muted, a LIVE badge beside the one who shares, the Voice connected panel, the call](images/voice-channel.png) | ![The room list with text and voice channels and the menu with New text channel and New voice channel](images/channels-menu.png) |

| Change | Element | Lattice | Since |
| --- | --- | --- | --- |
| Room list | Rooms and people | **Text channels** and **Voice channels** sections; a room has a `#`, a voice channel a speaker, a person their avatar with presence | .5, .7 |
| Voice channels | A video room opens its lobby | Rooms of the type `org.matrix.msc3417.call` (and video rooms) are voice channels: **one click joins**, without the lobby, and leaves the call you were in. Pointing at one says *Join voice* or *Connected* | .5, .7 |
| Who is in a voice channel | — | Listed under the channel, whether or not you are in it. While you are: a ring for who speaks, who is muted, **LIVE** for a screen share, your own deafen. Arrivals slide in, leavers fade out | .5, .7 |
| Ringing | The first to join sends a call notification; others get an incoming-call toast | A voice channel rings nobody: Lattice sends no notification and shows no toast for one (other clients still send it when they join first) | .7 |
| Creating | *New room*, *New video room* | In a space's "+" menu and context menu: **New text channel**, **New voice channel**, which every member of the space can join (anyone, if the space is public). Outside a space: *New voice room* | .7 |
| User panel | — | Under the room list: your avatar, name, presence, microphone and deafen. In a call, a **Voice connected** strip with the room (a way back to the call), camera, screen share (share at once, and a chevron for its settings) and leave. A settings button with a dot appears only while an update waits | .5, .6, .9 |

## Invite links & welcome screens

| Invite friends to a space | Join with an invite link from another server |
| --- | --- |
| ![Invite friends to Harbour: a search field, then Or send an invite link to a friend with the link and Copy, and Your invite link expires in 7 days. with Edit invite link](images/invite-link.png) | ![Join with an invite link: the link in its field, then You've been invited to join, Northshore Rowing, its topic, 31 members, This invite comes from lattice.example.net., and Join](images/join-invite-other-server.png) |

![The Welcome screen tab of a space's settings, with the switch on, the description and four channels to get started in, each picked from the space with an emoji and a title, and beside it the welcome screen it makes: the space's picture, Welcome to Weather Harbour!, the description, and under Get started a row per channel with its emoji, title and name, then Got it](images/welcome.png)

| Change | Element | Lattice | Since |
| --- | --- | --- | --- |
| Invite links | *Invite people* by name or email; a public space's address (`matrix.to`) to copy | **Invite links**, as on Discord: *Invite friends to …* shows a link (`https://<server>/invite/<code>`) to copy, by default for 7 days without a limit, and reuses it while at least half its time is left; *Edit invite link* sets 30 minutes to never and 1 to 100 uses. Whoever opens it joins the space, **a private one too**, from any homeserver. Needs [Lattice Server](../server/README.md#invite-links)'s invite service, which the homeserver names in its well-known (`io.lattice.invites`); elsewhere a public space gives its address, a private one says links need Lattice Server. *Turn on invite links* brings in the server's helper account, which only invites. Links are made, listed and revoked only with the user's own homeserver's service, at the homeserver's own address; joining hands the link's server a one-off OpenID token of its own, asked for only on *Join* | .21, A.21 |
| Joining with a link | A `matrix.to` address | **Join with an invite link** (the rail's + menu; on Android the ⋮ menu of the Chats and Spaces tabs) shows the space's name, topic and members before joining, and the invite's server when it is not yours; an invite link in a message opens it instead of the browser, and so does the invite page's *Open in Lattice* (`lattice://invite?url=…`) | .21, A.21 |
| A space's links | — | **Space settings → Invites**: the active links with who made them, their uses and expiry, *Revoke*, and *Turn off invite links*. Desktop only | .21 |
| Welcome screen | — | **A welcome screen per space**, as on Discord: the space's picture and name, a description and up to five channels to get started in, each with an emoji and a title; a click opens or joins the channel. Shown once per space and account, the first time it is opened after joining, and again from the space's menu; what was seen is kept in account data (`io.lattice.welcome_seen`), so the desktop and the phone welcome you once. A state event of the space, `io.lattice.welcome`; other clients ignore it | .21, A.21 |
| Setting it up | — | **Space settings → Welcome screen**, for those who may send the event: on or off, a description of up to 300 characters, up to five channels in order with a title of up to 40 characters and an emoji, *Preview*, *Save*. Android shows welcome screens and does not set them up | .21 |

## Roles

![The member list of a channel with the groups Admin — 1 and Moderator — 1 and then Members — 4, each name in its role's colour; the timeline with each sender's name in their role's colour; a member's info with the chips Moderator and Regulars and a Roles section with a checkbox per role; and the space's settings → Roles: Admin, Moderator, Regulars, Night owls and Bots in rank order, each with its dot, Display separately and its number of members](images/roles.png)

| Change | Element | Lattice | Since |
| --- | --- | --- | --- |
| Roles | Power levels: a number per member, shown as Admin, Moderator or a custom level | **Roles** on top of them, as on Discord: a name, a colour, a rank and *Display separately*. A space's roles apply to it and its rooms; a room outside any space can have its own. They only look: permissions stay the power levels. Two state events, `io.lattice.roles` and `io.lattice.member_roles` (one per member, state key `_@user:server`); other clients ignore them | .20, A.20 |
| A name's colour | Derived from the user ID | The colour of the member's **highest role that has one**, in the timeline, the member list and their info; made lighter (dark theme) or darker (light theme) where it would be below 3:1 against the background. Without a coloured role, Element's colour | .20, A.20 |
| The member list | Joined, then invited | Each role shown separately is a **group of its own** in rank order, *Admin — 2*; a member is listed once, under their highest such role. The others follow as before | .20, A.20 |
| A member's info | Their power level | Their roles as **chips** under their name, in rank order, each with its colour's dot | .20, A.20 |
| Making and giving roles | — | Desktop: **Space settings → Roles** (Room settings for a room outside any space) to create, colour (12 swatches readable on both themes, your own `#rrggbb` or none), order by dragging or with the arrow keys, edit and delete roles, and to see and change who has one; a **Roles** section with checkboxes in a member's info and in their right-click menu in the member list. Only for those the power levels let send the events. Android, from A.23: **Roles** in a space's settings (and a room's outside any space) to create, colour, move up and down, edit and delete roles and to see and change who has one, and a Roles section with checkboxes on a member's profile; the same events, so a change on one shows on the other | .20, A.23 |

## Messages, galleries & uploads

| Pictures sent together: one gallery | The lightbox steps through it |
| --- | --- |
| ![Five pictures from one sender shown as one gallery with reactions under it](images/gallery.png) | ![A picture opened in the lightbox, "2 of 5", with previous and next buttons](images/lightbox.png) |

<p><img src="images/call-tiles.png" width="560" alt="Call tiles in the timeline: a running call with Join, a ringing one, Call ended, Missed call"><br>
<sub>Calls in the timeline</sub></p>

| Attachments wait above the composer | While they upload |
| --- | --- |
| ![Three pictures and a file as cards above the composer, each with its name, size and a button to take it out, and a line of text being typed](images/attachment-tray.png) | ![The same cards, each with a bar that fills as it uploads](images/attachment-tray-progress.png) |

| Far back: the bar above the composer | Unread above: the bar along the top |
| --- | --- |
| ![You're viewing older messages, with Jump to present, a dark bar above the composer](images/jump-far.png) | ![12 new messages since 14:10, with Mark as read, a dark bar along the top of the timeline](images/jump-unread.png) |

| Change | Element | Lattice | Since |
| --- | --- | --- | --- |
| Pictures sent together | One tile per picture | **One gallery** of cropped previews, "+N" after nine. A click opens the lightbox with previous and next (also the arrow keys) and "2 of 5". In the classic timeline and in the labs *New timeline*. Every picture stays an ordinary image message for other clients | .4, .9 |
| What forms a gallery | — | Pictures confirmed together are marked as one batch (`io.intercom.gallery`, ignored by other clients) and grouped however long their uploads took; older pictures by time (one sender, within two minutes, nothing between) | .4, .5 |
| Adding pictures and files | A confirmation dialog per file, before anything else can be typed | **A tray above the composer**: what is pasted, dropped on the room or added with **+** waits there as a card (a thumbnail for pictures and videos, name and size for other files), and you go on typing. **Enter** sends all of it: pictures as one gallery with the text as the caption of the first, other files (or a mix) first and the text as a message after them. ✕ takes one out, **Esc** empties the tray (and only then cancels a reply), Backspace in an empty composer takes the last one out. While it uploads each card shows how far it is; a failed one stays, to be sent again or taken out. A tray per room and per thread, kept while you look elsewhere, never written to disk. Files over the server's limit are refused as before; encryption is the room's, as before. .4 to .14 had one dialog, *Upload N images*, instead | .15 |
| Sending a picture | The thumbnail is made and uploaded first, then the picture | The picture's upload starts at once and the thumbnail is made beside it; the blurhash comes from a 64 px copy; decoding is off the main thread | .4 |
| A failed upload | Fails | Tried once more after 1.5 s (no answer, 5xx, 408, 429); on servers with Matrix Authentication Service an upload renews an expiring sign-in token itself | .5, .6 |
| HTTP/3 | On | Off by default, because uploads stalled over it behind some proxies; `--enable-quic` turns it on | .5 |
| Call tiles in the timeline | Outlined boxes that differ by kind of call; a call announced twice gets two of them | Every call is **one filled tile** with a coloured status icon (running, ringing, ended, missed, declined), the people in it, a live clock, the length afterwards ("6 s", "4 min", "1 h 12 min") and Join / Leave / Call back; two tiles of the same call (same room and caller, within 30 seconds) are shown as one. In the classic timeline and in the labs *New timeline* | .14 |
| Back to the newest messages | A round button with a chevron and an unread badge | As in Discord: far back (more than one and a half screens, or the newest messages not loaded) a bar above the composer, *You're viewing older messages* or *N new messages*, with **Jump to present**; a little way up a small arrow with the count; nothing at the newest message. The bar is the room list's dark surface with a hairline, the button a raised one with the accent in its words; in a narrow column the text gives way and the button stays. In the classic timeline and in the labs *New timeline* | .12, .13 |
| Unread messages above | A round button with a dot, a small ✕ under it to mark them read | A dark bar along the top: *12 new messages since 14:32*, which leads to the first, and **Mark as read** in the accent. *Mark as read*, here and in the room list, moves the fully read marker as well as the read receipt, so the bar and the line in the timeline stay gone (until .15 they came back on the next visit); one that failed is sent again | .12, .13, .16 |
| Escape and Shift+Page Up in the labs *New timeline* | Do nothing | Mark everything read and jump to the newest message; jump to the first unread one | .12 |
| What is read, in the labs *New timeline* | — | Marked read only while the window has the focus; a room short enough to fit on the screen counts as seen; a gallery counts with all its pictures, also those added while it is open; what was read is kept when the app quits, restarts for an update or reloads, and when the room is left right after reading. The count on the jump button counts messages only, and reactions, edits and call joins after the marker leave no *New* line | .16 |
| Labs *New timeline* after a sync with a gap | Stays on the old timeline: a sent message vanishes, nothing new is shown | Follows the new live timeline | .11 |
| Account settings | Sections flash up and vanish on servers with Matrix Authentication Service | Drawn once the server has answered | .6 |

## Link previews & videos

| Link cards | The mini player |
| --- | --- |
| ![Three messages with link cards: a news article edged in orange with a wide picture of a sunset, a YouTube video with a play button, and a wiki page with a small picture beside its text](images/link-previews.png) | ![A YouTube card saying Playing in the mini player, and the mini player in the corner with the video's site and title, Back to the message, Full screen and Close](images/mini-player.png) |

| Change | Element | Lattice | Since |
| --- | --- | --- | --- |
| Link previews | A preview from the homeserver under a message in unencrypted rooms, off by default in encrypted ones (a setting per room); Element X: none | **Cards**: the site's name small and grey, the title (two lines), the description (three lines), a wide picture across the card or a small one beside the text, on the theme's card surface with a thin line all round (a bar down the side only in the site's own colour; until .22 every card had one); up to three a message, their size known before the picture loads, so the timeline does not jump. A card that says nothing but the site's name, as TikTok's and Instagram's login page do for a server, is left out | .21, A.21, .23, A.23 |
| Videos | The link opens in the browser | YouTube (watch, youtu.be, Shorts, live, with the start time), Vimeo and links to .mp4, .webm, .m4v or .mov files get a **▶** in their card, and nothing is loaded from the video site before it is pressed: YouTube from youtube-nocookie.com, Vimeo with "do not track". On the desktop the video plays in its card; on Android in the mini player. A Short stands in an upright 9:16 frame; before it plays a video shows its picture and one play button, and on the desktop one that has ended shows them again instead of YouTube's end screen | .21, A.21, .23, A.23 |
| Mini player | — | A playing video goes on in **a small window in a corner** when its message is scrolled away or another chat is opened, without starting over: *Back to the message*, *Full screen*, *Close*, dragged to another corner. One video at a time; leaving its chat closes it. On the desktop a video sent as a file does the same once played, and the mini player stays clear of a call's floating window | .21, A.21 |
| Previews in encrypted chats | Off; the senders' own previews (MSC4095) in Labs | **On, from the sender only**: the preview that came with the message is shown, and no server fetches the link; *In encrypted chats: only previews made by the sender* turned off lets your homeserver fetch the others. **Send previews with my links** (on) sends each link's preview with your message (`com.beeper.linkpreviews`), its picture encrypted in an encrypted chat. Settings → Preferences → *Chat* on the desktop, Settings → *Chat* on Android | .21, A.21 |
| Sending a link | — | The message is **in the chat at once**, as any message is, and its card comes in under it without the chat jumping. On the desktop a message whose preview is still being fetched waits there, marked as being sent, up to 1.5 s for it (in an encrypted chat 1.5 s more for its picture's upload), then goes with the previews that are in; sending also looks up a link pasted just before. On Android the previews are made while you type and the message never waits. A preview that misses the message is left to the readers' homeservers in unencrypted chats and to nobody in encrypted ones; a message is never edited to add one | .22, A.22 |

## Look

| Lattice Midnight | Lattice Light |
| --- | --- |
| ![A space with text and voice channels and a conversation in Lattice's dark theme](images/overview.png) | ![The same view in Lattice Light](images/light-theme.png) |

| Settings over the whole window |
| --- |
| ![User settings over the whole window: the menu down the side in a darker panel under User settings, App settings and Lattice, the Account page under its heading with Ada's picture, name and username, and a round close button with ESC under it at the top right](images/settings-full-window.png) |

| Change | Element | Lattice | Since |
| --- | --- | --- | --- |
| Themes | Light and Dark, following the system | **Lattice Midnight** (the default), **Lattice Dark** and **Lattice Light**, first in the picker. Following the system is off; turned on, it picks Lattice's themes (the dark one chosen, and Lattice Light). The default was called Lattice Dark up to .22; whoever had it, or no theme chosen, has Midnight | .1, .7, .23 |
| Surfaces | Element's palette, shadows on menus and dialogs | Near black. **Lattice Midnight**: the room list and the timeline one surface `#070708`, the rail a shade darker `#040405`, hairlines `#1d1d21`; the composer and the user panel a quiet step up `#131316`, link cards and code `#0d0d10`; what is chosen `#222227`. **Lattice Dark**, in steps: the rail `#060608`, the room list `#141417`, the timeline `#0a0a0c`. One accent `#6875f5`. No shadows; radii 6 / 8 / 12 / 16 px; every value in [DESIGN.md](DESIGN.md#tokens). The flat layer also applies to Element's own Light and Dark. Until .21 Lattice Dark had a grey per surface, in .22 three greys (`#0e0e11`, `#17171b`, `#212126`) | .1, .7, .22, .23 |
| Rail of spaces | Element's space icons | Round 40 px icons that turn into rounded squares for the open space, a marker at the edge for unread and open | .7 |
| Room list | Element's rows | 34 px rows, small section labels, quiet filter chips; unread is a bold name and a marker at the edge | .7 |
| Messages | Element's layout | A sender's first message with a 40 px avatar and the time beside the name, the following ones with the time in the gutter on hover; days parted by a hairline; the actions as a small bar on the message's edge | .5, .7 |
| Composer | Element's composer | One rounded bar with the upload button (+) first; as high as the user panel beside it (52 px at the default text size) and as far from the window's foot, so the two are one line | .7, .23 |
| Dialogs | Wide translucent frame | A hairline and a 16 px radius, the call's dialogs included | .7, .14 |
| Calls | Element Call's look | The call on the chat's colour of the theme you use, tiles one step up with a 12 px radius (Midnight `#070708` and `#131316`, Lattice Dark `#0a0a0c` and `#121215`), following a change of theme while it runs; the name a dark pill, the ring around who speaks green (until .21 the call was a shade darker than the app) | .7, .22, .23 |
| Settings | A dialog over the app | User, space and room settings **over the whole window**: a darker panel with the menu down the side, grouped under *User settings*, *App settings* and *Lattice* (a space's or room's avatar and name on top), the open page at most 740 px wide with its name as its heading, a round ✕ with *ESC* under it; Escape and the mouse's back button close them. Below 640 px the menu shows icons only. A call's floating window stays above them, usable. Dialogs opened from the settings dim them as they would the app. Not in the high-contrast and legacy themes. The cog at the bottom of the space rail opens them in one click (Element: a *Quick settings* menu first, kept here for developer mode) | .21 |
| Opening a room | The header shows over an empty space while the room's encryption is checked; pictures fade in again | **In the click's own frame** the room list marks the room and the new room's header covers the room you left; the room is drawn right after, its 12 newest messages first and the older ones above them once painted, fading in over 120 ms (not with reduced motion). Voice messages, reply quotes and link cards sent with a message are at their final size from the first frame, so nothing moves once drawn; pictures seen before in the session appear with the messages, without a spinner or fade. Rooms asked for faster than they can be drawn (a held arrow key) draw only the last | .21, .23 |

Why it looks like this: [DESIGN.md](DESIGN.md).

## App, updates & diagnostics

| The update button in the rail, with what is new | After an update: what's new |
| --- | --- |
| ![A download arrow with a red dot above the settings, and its card: Lattice 1.12.35-intercom.18, Ready to install, what is new in it, Click to restart and update](images/update-rail.png) | ![The What's new dialog after updating to 1.12.36-intercom.20: the release's picture across its top, What's new with the version and the day it was published, New with three items about roles and Improved with one about What's new, each a title in bold with a sentence under it, a row Also in 1.12.36-intercom.19, and at its foot Full release notes and Got it](images/whats-new.png) |

| Settings → Lattice | The update card over the user panel |
| --- | --- |
| ![The Lattice settings tab: version, the four switches, Restart to update, Check now, and what is new in the update](images/settings-updates.png) | ![The update card over the user panel at four widths: Update ready with Lattice 1.12.36-intercom.20 on a line of its own, two lines of the release's first highlight, What's new › and Later and Update across the card; a download with its bar; the same narrower; the mark and Update alone](images/update-card.png) |

| Change | Element | Lattice | Since |
| --- | --- | --- | --- |
| Name and profile | Element's (`~/.config/Element`) | Own name, icon, profile directory (`~/.config/InterCom`, `%APPDATA%\InterCom`) and URL scheme (`intercom://`, and `lattice://` from .21 for invite links): installs next to Element without sharing data with it. The name is **Lattice** from .15 on (InterCom before), with a new icon; the profile directory and the program file kept the old name, so an update keeps the sign-in ([details](UPDATES.md#from-intercom-to-lattice)). The version numbers read `-lattice.N` from .21 on (`-intercom.N` before); every release also has a bridge under the old label for the installs up to .20 ([details](UPDATES.md#the-version-label)) | .1, .15, .21 |
| The mark, moving | A spinner | Lattice's mark is the sign that something is on its way: its bars rise and fall while an update is put in place at the start and while the app loads; a light goes round a ring of dots while a call is joined; three bars move beside the name of whoever talks in a voice channel's list. Still with reduced motion | .15 |
| Tray icon on Linux | The app's icon | The mark alone in white, as panels show their other icons; `INTERCOM_TRAY_ICON=colour` for the app's icon | .15 |
| Launcher entry on Linux | The .deb's entry | The archive has none: an entry written for InterCom (`intercom.desktop`), and the autostart entry the app writes, get **the new name**, a description and the window class at every start; a name of your own, the command and the icon stay ([details](UPDATES.md#from-intercom-to-lattice)) | .22 |
| Updates | Element Desktop updates on Windows and macOS; on Linux not at all | **Updates itself** from this repository's GitHub releases, checked against `SHA256SUMS`: before the window opens, and while it runs, with a status bar and *Restart to update* (also in the tray). Linux swaps the install directory; Windows runs the installer silently. See [UPDATES.md](UPDATES.md) | .5 – .10 |
| How soon an update arrives | Squirrel's schedule, hourly | **Within minutes**: every five minutes, and when the window is focused again, the computer wakes or the network returns, one conditional request asks whether the releases feed changed; the GitHub API is asked only when it did, and every six hours. A rate limit is waited out. *Check for updates every few minutes* turns it off | .13 |
| Update button | A toast | In the **rail of spaces**, above the settings, while an update is available, downloading or ready: a download arrow with a red dot and a ring for the download. **One click** installs and restarts, at once or as soon as the download is verified | .13 |
| Notice of an update | A toast | **One card over the user panel**, on the panel's surface: the mark, a title that is never cut off (*Update ready*) with the release under it, two lines of what is new with **What's new ›**, *Later* and *Update* across the card (one above the other where it is too narrow), and the download's progress in the same card. No toast as well (.5 to .14 had both a toast and a bar). Narrowest, it is the mark and the button | .15, .17 |
| Toasts and a call | A toast is drawn under a widget where they meet | Toasts are over calls and widgets; dialogs and menus are over both, whichever was opened first, the call's own too: while a dialog or menu of the call (the share dialog, its settings) has the window, the toasts are under it, and over the call again once it closes | .15, .18 |
| Release notes | A link in the toast | **What's new** in the update button's card and in Settings → Lattice (every release that was skipped, newest first), and once in a dialog after an update. Shown as text: no HTML, no pictures loaded, links open in the browser. *Show what's new after updates* turns the dialog off | .13 |
| What's new | — | **Like a changelog**: the release's picture across the top (built into the app, nothing loaded), *What's new* with the version and the day, the release's highlights under **New**, **Improved** and **Fixed** in their colours, a title in bold and one sentence each; releases that were skipped as rows that open; **Full release notes ›** to GitHub and **Got it**. Notes without highlights show the lead and first sentence of each change under *What changed* | .20 |
| Hardware video on Linux | Chromium's defaults | VA-API decoding, and encoding where the driver has it (Intel, AMD; not NVIDIA). `--no-hw-video` leaves it to Chromium | .1 |
| Diagnostics log | Logs for bug reports | A JSON-lines log per run in `<profile>/logs/` (200 MB at most), *Open diagnostics folder* in the Help menu and the tray, and `tools/diag-summary.py`, which turns logs into a verdict per feature. Nothing is uploaded | .1 |
| Command line | `--profile`, `--hidden`, `--no-update` | Also the call shortcuts above, `--no-hw-video`, `--hw-video-zero-copy`, `--enable-quic`, `--no-global-shortcuts`, `--global-shortcuts-portal`; `--no-update` stops Lattice's updater too | .1 – .6 |
| Smaller things | | The window is dark while it loads; the Labs tab is shown; on Wayland only one screen picker opens at a time; on Windows a click on the tray icon hides the window | .1 |

## Android

| Lattice's look | The dot that says "update" | Update available |
| --- | --- | --- |
| ![The chat list in Lattice's dark theme](images/android-theme.png) | ![The chat list's top bar, a red dot on the avatar](images/android-update-dot.png) | ![The settings beginning with "Update available"](images/android-update-settings.png) |

| What is new, in the update dialog | After an update | When Android does not install it |
| --- | --- | --- |
| ![The dialog "Lattice 26.11.1-intercom.14 is available" with the notes of two releases](images/android-update-dialog.png) | ![What's new after updating to 26.11.1-intercom.20: a picture across the top, What's new with the version and the day, New with two items about roles, Improved and Fixed with one each, a row Also in 26.11.1-intercom.19, Full release notes and Got it](images/android-whats-new.png) | ![The dialog "Lattice update failed" with the hint about Samsung Auto Blocker and "Open security settings"](images/android-auto-blocker.png) |

| Pictures sent together | The message field |
| --- | --- |
| ![Three pictures as one grid in a message bubble](images/android-gallery.png) | ![The message field with one line and with several: the buttons on the line of the text](images/android-composer.png) |

| Link previews | A space's welcome screen | Decline a ringing call |
| --- | --- | --- |
| ![A message with a link card from Example Harbour News with a small picture, and one with a YouTube card with a play button](images/android-link-previews.png) | ![A sheet from the bottom: Welcome to Weather Station Builders!, the description, and under Get started three channels with an emoji, a # and a speaker, then Got it](images/android-welcome.png) | ![Call tiles: Ada started a call with Join, You started a call, Ben is calling with a round red hang-up button beside Join, Call ended](images/android-call-decline.png) |

| Names in their roles' colours | Roles as groups in the member list | A member's roles on their profile |
| --- | --- | --- |
| ![A conversation: Ada's name in red, Bruno's in green, Dmitri's in blue, Elif's in a colour made lighter to read on the dark theme, and Fiona, who has no role, in Element's colour for the user ID](images/android-roles-timeline.png) | ![The People screen: 1 Invited, then Admin — 1 with Ada in red, Moderator — 2 with Bruno and Chiara in green, then 3 People](images/android-roles-member-list.png) | ![Bruno's profile: the name in green, and under the user ID the chips Moderator, Regulars, Night owls and Event team, each with its colour's dot](images/android-roles-profile.png) |

The pictures are drawn from the app's own previews, with made-up people and text.

| Change | Element X | Lattice for Android | Since |
| --- | --- | --- | --- |
| The app | Element X | Own name, icon and package (`com.c4g7.intercom.android`): installs next to Element X. No analytics, no bug report upload | A.1 |
| Calls | Element Call in a web view; native calls and screen sharing off | **Native MatrixRTC calls**, with screen sharing | A.1 |
| Screen share | 1280 px on the long edge, 15 fps, simulcast, no sound | Up to **1440p at 30 fps**, one layer of up to 10 Mbit/s; 1080p, 720p and 15 fps can be chosen | A.2 |
| Phone audio | — | **Share phone audio** (Android 10 or newer): what the phone plays, in stereo Opus at 160 kbit/s (128 or 192 under *Audio quality*). Apps that forbid recording, and phone calls, stay silent | A.2, A.3 |
| A shared screen's sound | Not played | Played in stereo with the voices, through the call's output | A.3 |
| Volume per tile | — | Press and hold a tile: **0–200 %** and *Mute for me*, per person and for their share, remembered; the desktop's curve and limiter | A.3 |
| Equal grid | — | Call settings → Preferences → Layout → **Equal grid** | A.2 |
| Push | Firebase or UnifiedPush, depending on the build | UnifiedPush, and where no distributor app such as ntfy is installed, **a push connection of its own** to the homeserver's ntfy where it names one (`io.lattice.push` in `.well-known`, as Lattice Server does), else ntfy.sh, or a server set under *Push server*; kept in a quiet notification; no Firebase. A push names only the event to fetch | A.1, A.21 |
| Notifications of chats read elsewhere | Stay on the phone | Go when the chat is read on another device: on the homeserver's unread-count push, or as the read receipt arrives while the app syncs; when in doubt, kept | A.21 |
| Updates | Through the store | **Updates itself** from the GitHub releases: downloads on Wi-Fi unless mobile data is allowed, never during a call, checks the SHA-256 and the signing key | A.4, A.5 |
| Finding an update | — | Within minutes: the releases feed with its ETag when the app is opened, the network returns and every half hour; the GitHub API only when the feed changed | A.14 |
| Knowing of an update | — | A **red dot** on the avatar that leads to the settings, and **Update available** at their top | A.14 |
| What's new | — | The notes of the release and of those it skips, in the update dialog and once after an update; text and lists only, nothing loaded | A.14 |
| What's new, redesigned | — | As on the desktop: the release's picture built into the app, the highlights under **New**, **Improved** and **Fixed**, skipped releases as rows that open, **Full release notes ›** and **Got it** | A.20 |
| Roles | — | The desktop's roles, shown: names in their role's colour in the timeline, the member list and a profile; roles shown separately as groups in the member list; a member's roles as chips on their profile. From A.23 also made and given on the phone, as on the desktop: **Roles** in a space's settings (and a room's outside any space) and a Roles section with checkboxes on a member's profile, the change showing at once | A.20, A.23 |
| Link previews, invite links, welcome screens | — | As on the desktop: [link previews and the mini player](#link-previews--videos) (a card's video plays in the mini player, not in the card; Settings → *Chat*), [invite links and welcome screens](#invite-links--welcome-screens) (*Invite people* in a space's menu, with *Share*; *Join with an invite link* in the ⋮ menu of the Chats and Spaces tabs). A space's links are listed and revoked, and its welcome screen set up, on the desktop | A.21 |
| An update that does not install | — | Says what to do: **Samsung Auto Blocker** (with a button to the security settings), storage, an unsupported phone, another build | A.14 |
| Look | Compound: Element's greys and green | **Lattice's palette**, in the desktop's two dark themes, chosen in Settings → *Dark style*: **Midnight**, the default (the chat list and the chat `#070708`; the message field `#131316`; link cards and other people's messages `#0d0d10`; what is selected and your own messages `#222227`; the lines between surfaces `#1d1d21`), and **Dark** in steps (the chat list `#141417`, the chat `#0a0a0c`); one accent (`#6875f5`), a light variant; green only for success and speaking. The header of the Chats and Spaces tabs is flat, without Element X's gradient. In A.22 one dark style of three greys | A.14, A.21, A.22, A.23 |
| Pictures sent together | One bubble per picture; `m.gallery` messages as a grid | **One gallery** for consecutive pictures of one sender (within two minutes, or one batch), a tap pages through them; compatible with the desktop | A.14 |
| Choosing several items | One at a time; behind a labs switch, one `m.gallery` message | Several at once, sent as a message each, pictures marked as one batch (`io.intercom.gallery`) | A.14 |
| Deafen | — | A **deafen** button in the call: nobody is heard, the microphone is muted with it and comes back as it was | A.14 |
| Mute across calls | Every call starts unmuted | Mute and deafen are **kept across calls** | A.14 |
| Sounds | Element's chimes; the phone's ringtone | **Lattice's own**: join and leave, cues for mute and deafen, the ringback, and the ringtone for incoming calls (the phone's can be chosen) | A.14 |
| The message field's buttons | Lifted by a fixed distance: below the text's line with a larger font | In the middle of a field of one line whatever its height, on the last line of several; placed on the line the text reports as it is measured, in the same layout pass; 48 dp each | A.14, A.16, A.17 |
| Adding pictures and files | The preview screen per item | **A tray above the message field**: what is picked with **+** waits there as a card (a thumbnail, or the name and size) with a ✕ while you type. *Send* sends the files each as a message, then the pictures as one gallery with the text as its caption (or the text after the files); a spinner while it is sent, a failed card stays for the next *Send*, a file over the server's limit is marked *Too large*. Not while a message is edited; Labs → *Attachment tray* turns it off. From A.21 pictures from the keyboard, pasted or dropped, and media shared into a single chat, wait there too, and the tray is kept per chat and thread until the app is closed | A.17, A.21 |
| Unread messages above | A round button with a chevron | A bar along the top: *12 new messages since 14:32*, which shows the first, and **Mark as read**; below the pinned messages | A.17 |
| Back to the newest messages | A round button with a chevron | Far back (one and a half screens, or the newest not loaded) a bar above the message field, *You're viewing older messages* or *New messages below*, with **Jump to present**; closer, the round button | A.17 |
| Calls in the timeline | Element Call's notices, one per announcement | **One tile per call** with a coloured status: running with who is in it and **Join**, ringing, ended with its length, missed with **Call back**, declined; two announcements of one call are one tile | A.18 |
| Uploads | A failed upload is retried with the whole message | Each card of the tray and each picture or file of yours in the timeline shows its **percentage**; a failed one has its own **Retry** | A.18 |
| Connection quality | — | **Signal bars** beside the call's name (the desktop's limits); a tap opens a card with the ping and a graph of the last minute, loss and jitter of what you receive, the server, the encryption, the video codec, the camera's and the share's size, frame rate and bitrate | A.18 |
| Focus a tile | — | From three tiles on, a tap shows a tile **large with the others in a strip** (a column when held sideways); fullscreen and *back to everyone* in its corner; Back leaves fullscreen, then the focus, then minimises | A.18 |
| Watching a share | Every share is received | As on the desktop ([watching a share, who is watching](#calls--screen-share)): a share you do not watch is paused on the call's server, so nothing of it reaches the phone; **Watch stream** on its tile, **Stop watching** on the tile, in full screen and in the long-press menu; the count of your own share in the *You're sharing your screen* banner; *Watch streams automatically* in the call's Preferences | A.23 |
| The call screen | Compound's bluish dark greys (native calls are off) | **Lattice's greys**, as the desktop's call, in the dark style chosen: the call on the chat's colour, a tile one step up, the control bar's pill the selected step. **Held sideways**, the small tiles, the grid and the large tile's name and buttons stay clear of the control bar, shown or not, and the controls fade where they are instead of sliding off; on a tablet or in split screen the share and the column of people sit together in the middle, with a second column when there is room | A.22, A.23 |
| The minimised call | A bar with the microphone and leave | **Deafen** beside the microphone, as in the desktop's user panel; the **camera** and the **screen share** beside them | A.18, A.21 |
| A call ringing in a chat | Declined on the ringing screen | A round red **Decline** beside Join on the tile of a call that rings for you: it stops the ringing on your other devices and, in a direct chat, tells the caller | A.21 |
| Mute and deafen without a call | — | Two switches in Settings, as in the desktop's user panel: during a call they change it, outside one they set how the next call starts | A.21 |
| Call settings | In the call only | **Settings → Calls**: the call's layout (Auto or Grid), how long you stay alone in a private call, the camera's quality; the same in the call's Preferences | A.21 |
| Camera quality | 720p | 720p by default; **1080p** at up to 6 Mbit/s to choose, as the desktop sends | A.21 |
| The share sheet | Resolution and frame rate | The desktop's presets, **Text / sharp**, **Motion / smooth** and **Low bandwidth**, and *Limited by the server to …* when the server's budget holds the share lower. After the first share, the share button goes **straight to Android's prompt** with the last settings; a long press opens the sheet | A.21 |
| A call without a microphone | — | A refused or missing microphone no longer ends the call: you join to listen, the button shows why, and a tap asks again or leads to the settings; on Android 14 and newer the call goes on in the background | A.21 |
| Leaving when the phone drops out | Native calls: the membership stays until it expires (delayed events are not in the SDK's bindings) | The server takes you out of the call when it stops hearing from the app (MSC4140 delayed events, sent over the homeserver's API), on servers that have them | A.21 |
| Voice channels | A call room opens as a room | Labs → *Voice channels*: call rooms under **Voice channels** in a space with a speaker, **who is in each** under its row (speaking, muted, LIVE, deafened in a native call), **one tap joins** without ringing anybody, *New text channel* / *New voice channel* in a space's menu, made as the desktop makes them | A.18 |
| Version | — | The same revision as the desktop release of the round, from 14 on | A.14 |
| Name and icon | Element X | **Lattice** (InterCom up to A.14): its own icon, also themed and as the notification's, an animated splash screen; the package and the sign-in are unchanged, so it updates in place | A.15 |
| Loading | A spinner; an empty screen while the session is restored | The icon's bars rising and falling, at the start and while a room loads | A.15 |
| Alone in a direct chat's call | The call ends the moment the other person leaves | Stays **five minutes** (3, 5, 10 or never, in the call's Preferences) with a countdown, *Stay* and *Leave now*, then leaves and says why; never in a room's call | A.15, A.16 |
| The update dialog | — | A card in Lattice's look: the release, the first points of what is new, the progress in the card, one filled button | A.16 |
| An update asked for twice | — | One install attempt at a time: an earlier attempt's answer changes nothing, a waiting confirmation is asked again, an installation under way is waited for | A.16 |
| Mark as read | From the chat list, a chat's settings and a notification: the read receipt only, so the "new messages" line and the jump to it come back at the old place; in the chat: the line only, so the chat can stay unread in the list | Both, everywhere: the read receipt and the fully-read marker (`m.fully_read`) on the newest message | A.16 |
| A camera that cannot be used | Shown as off | The camera with a **red badge** when its permission was refused (a tap asks again or leads to the settings) or the phone has none | A.15 |
| Connecting and speaking | "Connecting…"; a microphone beside the name | The icon's ring of dots while a call connects; three moving bars beside the name of who speaks | A.15 |
| Release files | — | The APK as `Lattice-Android-…`; from .15 to .20 also as `InterCom-Android-…`, which the versions before the new name look for. The updater takes either, from `c4g7-dev/Lattice` or its old name `c4g7-dev/InterCom`. The version reads `-lattice.N` from .21 on, and each release has a bridge under the old label (`android-v…-intercom.N`) for the versions up to .20 ([details](UPDATES.md#the-version-label)) | A.15, A.21 |
| Call transport | Native calls (off by default) take the first advertised transport | Publishes on the advertised transport that has a JWT service (`livekit_service_url`) | A.7 |
| Logs | — | Call logs mirrored to logcat without secrets (`adb logcat -s InterComCall matrix-rtc InterCom`); Developer options → *Share logs* | A.7 |

Details, installing and troubleshooting: [ANDROID.md](ANDROID.md).
