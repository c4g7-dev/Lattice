# Lattice for Android

Lattice for Android is based on [Element X Android](https://github.com/element-hq/element-x-android)
26.11.1. It is released together with the desktop app, as `android-v…` entries on the
[releases page](https://github.com/c4g7-dev/Lattice/releases), and installs next to Element X
without sharing data with it.

It was called InterCom for Android up to 26.11.1-intercom.14. [The same app under a new
name](#from-intercom-to-lattice): an update, not a new installation.

| The icon | Alone in a call | Loading |
| --- | --- | --- |
| ![The Lattice icon as a launcher icon, round, and as a themed icon](images/android-lattice-icon.png) | ![A call with the notice "You're alone in this call · disconnecting in 5:00", Stay and Leave now](images/android-call-alone.png) | ![The loading animation standing still, dark and light, and below it the ring of dots of a connecting call and the bars of somebody speaking](images/android-lattice-loading.png) |

<sub>The icon is drawn from the icon set, the rest from the app's own previews, with made-up people.</sub>

## Install

Download `Lattice-Android-<version>-arm64-v8a.apk` from the newest `android-v…-lattice.…` release
(an `android-v…-intercom.…` release beside it is its bridge for older installs) and open it;
allow your browser or file manager to install apps when Android asks. Android 7 or newer, on
64-bit ARM. Check the file against the release's `SHA256SUMS` if you like:

```sh
sha256sum -c SHA256SUMS --ignore-missing
```

After that the app [updates itself](UPDATES.md#android).

## What it does

- **Native calls.** Calls use the native MatrixRTC stack instead of a web view.
- **Screen share** at the phone's own resolution: up to 1440p on the long edge at 30 fps; 1080p,
  720p and 15 fps can be chosen in the sheet the share button opens, or the desktop's presets,
  *Text / sharp*, *Motion / smooth* and *Low bandwidth*. The choice is remembered, and after the
  first share the button goes straight to Android's prompt with it; a long press opens the sheet.
- **Edit stream**: while you share, the sheet changes the preset, the resolution, the frame rate
  and your phone's sound at once, without stopping the share, and the people watching keep
  watching. It opens from *Edit* on the *You're sharing your screen* banner, a long press on the
  share button, or More; its Stop button ends the share. The size and frame rate change on the
  capture you already allowed and the bitrate on the same stream, so viewers see the change
  without a gap; the phone's sound is a stream of its own, started again when its quality
  changes, with a short gap.
- **The server's budget, followed while you share**: where the server sets a budget for calls
  (`io.lattice.media` in its `.well-known`), your screen's sound, your screen and your camera
  divide it with the desktop's own sums, each at least what keeps it watchable and never above
  what you chose, and the phone works it out again as people join or leave and your camera goes
  on or off. *Limited by the server to …* in the sheet says what your share is held to.
- **Share phone audio** (Android 10 or newer, on by default): viewers also hear what the phone
  plays, music, videos, games, as stereo Opus at 160 kbit/s (128 or 192 under *Audio quality*).
  Apps that forbid being recorded (many streaming and banking apps) and phone calls stay silent;
  that is Android's rule. On the desktop the share's sound has its own volume slider.
- **Shared screens have sound**: the audio of a screen somebody else shares is played with the
  voices, through the call's output (earpiece, speaker, headset). When somebody else starts
  sharing, the desktop's short sound says so, at the call's sound level; not for your own share,
  and not while you are deafened.
- **Streams you choose to watch**, as on the desktop: somebody else's share shows their picture
  and *Watch stream*, and nothing of it reaches the phone until you tap it (it is paused on the
  call's server). In a call with one other person it shows at once, and *Watch streams
  automatically* in the call's Preferences shows every share at once. *Stop watching* is on the
  stream's tile, in full screen and in its long-press menu. An eye and a number on a stream, and
  in the *You're sharing your screen* banner, open the list of who watches; the desktop and the
  phone tell each other in end-to-end encrypted messages, so the counts agree.
- **Several screens from one person**: when someone on the desktop shares two or three screens or
  windows at once, each has a tile of its own, "Ada: screen 1", "Ada: screen 2", and is watched,
  stopped, counted and given a volume on its own; a screen you do not watch is paused on the
  call's server while the person's others go on. A fourth, or a second one under a number already
  shown, is ignored, as on the desktop. The phone itself shares one screen.
- **A volume for every tile**: press and hold a tile for a slider from 0 to 200 % and *Mute for
  me*; hold a shared screen's tile for the volume of its audio. Only your phone hears the
  difference, and it is remembered per person, as on the desktop.
- **The call's settings in one tap**: the gear at the top right of the call screen opens its
  Preferences at once, upright and held sideways (until 26.11.1-lattice.25 a menu with a single
  *Preferences* entry came first). In developer mode, *Developer options* is the last row of
  Preferences and opens in its place.
- **Equal grid**: in a call, settings → Layout → *Equal grid* shows every tile at
  the same size, shared screens included and uncropped, as large as the screen allows in either
  orientation. A double tap still fills the screen with one tile.
- **Deafen**, next to the microphone in a call: nobody is heard, voices and shared screens
  alike, and the microphone is muted with it; undeafen brings it back as it was. Mute and deafen
  are kept across calls: the next one is joined as the last was left.
- **Voice activity or push to talk**, as on the desktop, in Settings → Calls → *Voice* and in the
  call's Preferences sheet, which share them. *Voice activity* (the default) sends your voice only
  while you speak, with the desktop's numbers: the threshold sits 14 dB above the noise around
  you by itself, or is set by hand on a meter that shows your level live and turns green while
  you are heard; below it the call sends silence, and the speaking ring follows what is sent. *Push to talk* puts a
  wide *Talk* button above the call's controls (beside them held sideways), and can give a volume
  key the same job while the call screen is in front (*None*, *Volume up* or *Volume down*), with
  a release delay (200 ms by default) and two short sounds. Muted or deafened, holding sends
  nothing. *Noise suppression* is *Standard*, the phone's own for calls, or *Off*; echo
  cancellation and gain control can be turned off in the call's Developer options.
- **Alone in a private call, you stay for five minutes.** When the other person leaves a call in
  a direct chat, the call goes on with "You're alone in this call · disconnecting in 4:59",
  *Stay* (which starts the time over) and *Leave now*. If they come back the countdown goes
  away; if nobody does you are disconnected and told so the next time you look at the app. Only
  in direct chats: a room's call or a voice channel is never left for you. The time can be
  chosen in Settings → *Calls* or in a call under settings → *Alone in a private call*: 3, 5 or
  10 minutes, or never.
- **Settings → Calls** also has the call's layout (Auto or Grid) and the camera's quality: 720p,
  or 1080p at up to 6 Mbit/s as the desktop sends it, which makes the phone warmer.
- **Mute and deafen without a call**, two switches in Settings, as in the desktop's user panel:
  outside a call they set how the next one starts.
- **The call bar** at the top of the app during a call has the camera and the screen share beside
  mute and deafen.
- **The call held sideways** keeps every name, mute icon and button clear of its controls, which
  fade in and out where they are; on a tablet or in split screen the shared screen and the
  column of people sit together in the middle. On a small phone, or with push to talk beside the
  controls, the column beside a shared screen or a focused tile has slightly smaller tiles, the
  next one showing, and ends above the controls; the top bar and a share's own buttons keep clear
  of the column and of the minimise button.
- **Decline a ringing call** from its tile in the chat: a round red button beside *Join*, which
  stops the ringing on your other devices too.
- **Calls without a microphone**: a refused or missing microphone no longer ends the call; you
  join to listen, the microphone's button shows why, and a tap asks again or leads to the
  settings.
- **The camera button says when the camera cannot be used**: a small red badge on it when
  Android refused the permission (a tap asks again or leads to the settings) or the phone has no
  camera.
- **Lattice's own sounds**: the chimes for joining and leaving, cues for mute and deafen, the
  ringback of a call you start, and the ringtone of one that comes in (Settings →
  Notifications → *Call ringtone* also offers the phone's own). They are the desktop's.
- **Lattice's look**: the desktop's two near-black themes as two dark styles, chosen in Settings
  → *Dark style*: Midnight, the default (the chat list and the chat one near-black surface, what
  sits on them a quiet step up), and Dark, in steps (the chat list a step brighter than the chat).
  The call follows the style. Hairlines and a single accent, and a light variant.
- **Lattice's own animations**: the icon's bars rise and fall while the app starts and a room
  loads, its ring of dots turns while a call connects, and somebody speaking has three moving
  bars beside their name. They stand still when Android's animations are turned off.
- **The desktop's message layout**: everyone's messages on the left, yours too; a group starts
  with the sender's 40 dp avatar, their name in their role's colour and the time, and the text
  runs under it across the width, without bubbles. Groups follow the desktop's rules (the same
  person within five minutes of the message above, the same kind of message; a date or a room
  change ends one). A message's time shows in the avatars' column while you press it; replies are
  quoted behind a thin line in their writer's colour; pictures and videos are up to 360 dp wide.
  Settings → *Message layout* (under the theme and the dark style) goes back to Element's
  *Bubbles*.
- **Your spaces down the side**, as on the desktop: a rail with your account, Home (direct
  messages and the rooms in no space), your top-level spaces and "+", and beside it the channels
  of the space you pick in categories, *Invites*, *Favourites*, *People*, *Text channels*, *Voice
  channels* and *Low priority*, which fold with a tap. Each space has a badge with its
  notifications, red for a mention or an invite, counted as on the desktop; unread channels are
  bold with a marker at the edge. A conversation with one person shows their picture, or its own
  where it has one, as on the desktop (since 26.11.1-lattice.26; before, mostly a letter). The bar
  above the channels has the space's name, which opens the space's own screen. Settings → *Home
  layout* goes back to Element's single list, *Classic*.
- **Pictures sent together are one gallery**, as on the desktop: a grid of up to five tiles
  with "+N", and a tap pages through them. Several pictures can be chosen at once; they are
  sent as a message each, marked as one batch, so every client shows them and Lattice shows
  them together.
- **Pictures and files wait above the message field**, as on the desktop: what is picked with
  **+** (gallery, camera, files), pictures from the keyboard, pasted or dropped, and what another
  app shares into one chat become a card there, a thumbnail or the file's name and size,
  with a ✕, and you go on typing. *Send* sends it all: the files each as a message, then the
  pictures as one gallery with the text as its caption (without pictures the text comes after
  the files). A card that fails stays and is tried again with the next *Send*; one over the
  server's limit is marked *Too large*. The tray of each chat and thread is kept while you look
  elsewhere, until the app is closed. Labs → *Attachment tray* goes back to the preview screen
  per item.
- **Link previews**, as on the desktop: a card under a message with the site's name, the title,
  a description and a picture, loaded only from your own server, with a thin line round it; a
  YouTube Short stands upright in a card as wide as its frame, and a card that would say only the
  site's name (TikTok's, for one) is left out. In encrypted chats only the
  preview the sender's app sent is shown, and your messages carry the previews of your links
  (Settings → *Chat*). The previews are made while you type, so a message with a link goes the
  moment you send it; a link pasted and sent at once goes without a card of its own.
- **Videos in their card**: a YouTube, Vimeo or video-file link has a ▶ on its card, and the video
  plays right there; nothing is loaded from the video site before ▶. Leaving the chat pauses it
  and keeps its time, which the card shows in its corner with a thin bar of how far it got, and ▶
  goes on from there; scrolled out of the timeline it stops, keeping the time. The buttons in the
  top right corner of the card play it over the whole screen at once (the player's own full screen
  button works too), or pop it out into the **mini player**, a small window you drag to any corner
  that stays while you move between chats (an upright one for a Short, clear of the message field
  and the top bar); the card then shows the video's picture dimmed with *Bring back*. One video
  plays at a time, and the last 50 times are kept until the app is closed. Settings → *Chat* → *Pop out a playing video when I leave the
  chat* (off by default) sends a playing video on to the mini player when you leave its chat
  instead. A video you sent or received, minimised from the media viewer, plays in the mini player
  alone, as before.
- **Invite links**, as on the desktop: *Invite people* in a space's menu gives a link to copy or
  share, and *Join with an invite link* in the ⋮ menu of the Chats and Spaces tabs, a tap on an
  invite link in a message or the invite page's *Open in Lattice* show the space before you join,
  and its server when it is not yours.
  Private spaces need [Lattice Server](../server/README.md#invite-links).
- **A space's welcome screen**, set up on the desktop: a sheet with the space's description and
  the channels to start in, the first time you open the space, and again from its menu.
- **The desktop's roles**: names in their role's colour, roles shown separately as groups in the
  member list, a member's roles as chips on their profile. Those whose power level allows it make
  and give them on the phone too: *Roles* in a space's settings (and in those of a room in no
  space) to create, recolour, reorder and delete roles and to give them to members, and a Roles
  section with a checkbox per role on a member's profile. The events are the desktop's, so a
  change made on one shows on the other.
- **The bars of a chat**, as on the desktop: unread messages above are a bar along the top,
  *12 new messages since 14:32* and **Mark as read**; far back, a bar above the message field,
  *You're viewing older messages* and **Jump to present**.
- **The buttons of the message field are on the line of the text**: in the middle of a field of
  one line, whatever its height, and on the last line of several, at any font size.
- **No Firebase, no analytics, no bug report upload.**
- **Logs for calls**: warnings, errors and everything about calls are mirrored to logcat with
  access tokens and other secrets taken out, so a release build can be followed with
  `adb logcat -s InterComCall matrix-rtc InterCom`. Developer options → *Share logs* zips the
  app's logs for the share sheet; nothing is uploaded by the app.

| Lattice's look | Pictures sent together | The message field |
| --- | --- | --- |
| ![The chat list in Lattice's dark theme](images/android-theme.png) | ![Three pictures as one grid in a message bubble](images/android-gallery.png) | ![The message field with one line and with several](images/android-composer.png) |

| Attachments above the message field | Unread messages above | Far back |
| --- | --- | --- |
| ![Two pictures and a PDF as cards above the message field, the second picture with a spinner while it is sent](images/android-attachment-tray.png) | ![A dark bar along the top of a chat: "12 new messages since 12:34" and Mark as read](images/android-unread-bar.png) | ![A dark bar above the message field: "You're viewing older messages" and Jump to present](images/android-jump-to-present.png) |

<sub>Drawn from the app's own previews, with made-up people and text.</sub>

| Link previews | A space's welcome screen | Decline a ringing call |
| --- | --- | --- |
| ![A message with a link card from Example Harbour News with a small picture, and one with a YouTube card with a play button](images/android-link-previews.png) | ![A sheet from the bottom: Welcome to Weather Station Builders!, the description, and under Get started three channels, then Got it](images/android-welcome.png) | ![Call tiles: Ada started a call with Join, You started a call, Ben is calling with a round red hang-up button beside Join, Call ended](images/android-call-decline.png) |

| Invite friends to a space | Join with an invite link |
| --- | --- |
| ![Invite friends to Harbour Club: a search field, then Or send an invite link to a friend, the link https://matrix.example.org/invite/Ab3dE9xY, Copy and Share, Your invite link expires in 7 days., and Edit invite link](images/android-invite-link.png) | ![Join with an invite link: the link in its field, then You've been invited to join, Harbour Club, Boats, tides and the odd sea shanty., 42 members, and Join](images/android-join-invite.png) |

<sub>Drawn from the app's own previews, with made-up people, links and spaces.</sub>

Voice channels of the desktop app are rooms of the type `org.matrix.msc3417.call`. Since
26.11.1-lattice.24 the Android app shows them as the desktop does, with who is in each (speaking,
muted, sharing) and one tap to join that rings nobody, in a *Voice channels* category of their own
and on a space's screen. Labs → *Voice channels* turns that off (it was off by default up to
26.11.1-lattice.23), and they are listed as ordinary rooms with a call button.

## Push notifications

The app contains no Google Firebase. Since 26.11.1-lattice.21 it needs nothing else either: it
keeps **a connection of its own** to an ntfy server, and notifications arrive straight after
login. Since 26.11.1-lattice.26 this built-in connection comes first where your homeserver runs its
own push server, as [Lattice Server](../server/README.md#push-iolatticepush-in-well-known) does:
a new sign-in uses it even with ntfy, another
[UnifiedPush distributor](https://unifiedpush.org/users/distributors/) or Google's services
installed. Elsewhere a distributor that is installed is used as before, and the built-in connection
where there is none.

- **Which one a new sign-in gets.** The app asks your homeserver for its push server
  (`io.lattice.push` in `.well-known/matrix/client`). If it names one that is not known to be
  unusable, the built-in connection to it; otherwise, as before, Google (Play Store build), then a
  distributor such as ntfy, then the built-in connection with ntfy.sh, also when the homeserver
  cannot be reached at that moment. A sign-in that already has a provider keeps it, whether you
  chose it or the app did before 26.11.1-lattice.26; only when its distributor goes (the ntfy app
  uninstalled, say) does the app choose again, in the same order.
- **How it works.** Each account gets a random topic on the push server. Your homeserver posts to
  the server's Matrix gateway, and the app holds one long connection that receives the posts. A
  push names only the event to fetch, which the app then fetches from your homeserver: the push
  server never sees the text, the sender, the room's name or your Matrix ID, but it does see the
  topic, the phone's and the homeserver's IP addresses, when pushes arrive, and their event and
  room IDs and unread count.
- **The push server** is chosen in this order: the one you set under Settings → Notifications →
  Advanced → *Push server*; else the one your homeserver offers, as
  [Lattice Server](../server/README.md#push-iolatticepush-in-well-known) does with its own ntfy
  (`io.lattice.push` in `.well-known/matrix/client`, read again each time the app starts);
  else ntfy.sh. *Push server* says which: "From your server: ntfy.example.org", "Chosen by you:
  …" or "Default: ntfy.sh". A server you set is checked by asking for its Matrix gateway and
  subscribing once without an account; an empty field goes back to the automatic choice.
  *Push provider* shows "Lattice" for this connection.
- **When your homeserver's ntfy can't be used** (unreachable, no Matrix gateway, or refusing the
  subscription, as a private ntfy of an older Lattice Server does), the app uses ntfy.sh. It
  tries your homeserver's again when it starts, at most once a day, at once when the homeserver
  names another server, and when you empty *Push server*. A short outage of a server already in
  use moves nothing: the connection keeps trying, as before.
- **Several accounts** each use their own homeserver's ntfy; the connection keeps one
  subscription per server. A server set by hand applies to every account on the phone, each
  moving to it when it next registers.
- **Its notification.** While the connection runs, Android requires a notification, "Lattice is
  connected for notifications": silent, at the bottom. A tap on it, or *Hide the connection
  notification*, turns it off; the connection goes on.
- **Staying connected.** It reconnects after 5 seconds and then less often, up to every 2
  minutes, at once when the phone changes networks, and after a restart or an update; pushes
  sent while the phone was offline arrive when it is back, up to 12 hours later. Phones that stop
  apps in the background (Xiaomi, Huawei, Samsung and others) can cut it: *Allow running in the
  background* asks Android to exempt Lattice from battery optimisation, and on Xiaomi turn on
  Autostart for Lattice too.
- The troubleshooter (Settings → Notifications) offers *Use the built-in connection* when it finds
  no distributor (where Google comes first, it moves there, as a new sign-in would), checks the
  connection and running in the background, and says under *Current push provider* whether the
  provider in use is the one your homeserver recommends, or which one it does and where to switch.

To use a distributor instead: install [ntfy](https://f-droid.org/packages/io.heckel.ntfy/) (or
another), open it once, and choose it under Settings → Notifications → Advanced settings → *Push
notification provider*. Where your homeserver runs its own push server, the built-in connection is
marked there *Recommended: your server runs its own push server*, and nothing switches until you
choose. The homeserver must reach the distributor's Matrix gateway over HTTPS (for ntfy.sh:
`https://ntfy.sh/_matrix/push/v1/notify`).

**Read elsewhere.** A chat you read on the desktop, the web or another phone takes its
notifications off this phone: the homeserver sends a small push with the new unread count, and
the app syncs briefly and dismisses what is read. Missed calls stay, and so does a notification
the app cannot be sure about.

## Sign-in

Sign-in through Matrix Authentication Service works on servers whose MAS accepts the redirect
scheme `com.c4g7.intercom.android` for the client URI `https://c4g7.com`, which is MAS's default
policy. To build the app for another domain, see the README of the
[Android fork](https://github.com/c4g7-dev/lattice-element-x-android).

## Calls and the server

The native call path publishes on an advertised LiveKit transport that has a JWT service
(`livekit_service_url`, served by [lk-jwt-service](https://github.com/element-hq/lk-jwt-service)).
A server that advertises only an `m.livekit` transport with the SFU's URL alone (its token would
come from the homeserver's MSC4195 `get_token`, which the SDK's bindings cannot ask for) is not
supported by it: calls cannot connect. Advertise a `livekit` transport with
`livekit_service_url`, alone or next to the other.

## If the APK does not install

Android's "App not installed" does not say why. The usual reasons, most likely first:

### Samsung Auto Blocker

On Samsung Galaxy phones (One UI 6 and newer), **Auto Blocker** blocks apps from outside the
Galaxy Store and Play Store: the APK from the browser does not install, and neither do
Lattice's own updates. Turn it off under **Settings → Security and privacy → Auto Blocker**,
install, and leave it off if Lattice should keep updating itself.

From 26.11.1-intercom.14 the app says so itself when an update does not install on a Samsung
phone, with a button that opens Auto Blocker where the phone gives a way in, and the security
settings otherwise:

<p><img src="images/android-auto-blocker.png" width="280" alt="The dialog Lattice update failed, with the hint about Samsung Auto Blocker and the button Open security settings"></p>

### Other reasons

- **A 32-bit phone.** The APK is for 64-bit ARM (arm64-v8a) only. Some inexpensive phones run a
  32-bit Android on a 64-bit processor; an app such as "Device Info HW" shows "Supported ABIs",
  which must include `arm64-v8a`. There is no build for other processors.
- **Too little free storage.** The APK is about 125 MB and Android needs room for a copy of it
  and for the installed app: keep about 500 MB free.
- **An incomplete download.** Compare the file with `SHA256SUMS` of the release, or download it
  again; a file cut short installs as "package appears to be invalid" or not at all.
- **Play Protect or Advanced Protection.** Play Protect can block or silently stop the
  installation of an app it does not know: in the Play Store, tap your picture → Play Protect →
  settings, and try with "Scan apps with Play Protect" off, or choose "Install anyway" when it
  asks. With Google's Advanced Protection on (Android 16), or on a phone managed by an employer,
  installing from outside a store is not allowed at all.
- **The app that opens the APK may not install apps.** Allow it when asked ("Install unknown
  apps"), or open the APK from the Files app instead of the browser.
- **Another build of Lattice or InterCom is installed**, signed with another key (one you built
  yourself, for instance): uninstall it first. Element X is not in the way; Lattice has its own
  package name, `com.c4g7.intercom.android`, the same as InterCom's, which it replaces.
- **A newer version is installed.** Android does not install an older version over a newer
  one; going back means uninstalling first, which signs the app out.

To read the reason itself, install from a computer with
[adb](https://developer.android.com/tools/adb) (USB debugging on, under the developer options):

```sh
adb install -r Lattice-Android-<version>-arm64-v8a.apk
```

It answers with the installer's code, for instance `INSTALL_FAILED_NO_MATCHING_ABIS` (32-bit
phone), `INSTALL_FAILED_INSUFFICIENT_STORAGE`, `INSTALL_FAILED_UPDATE_INCOMPATIBLE` (another
key), `INSTALL_FAILED_VERSION_DOWNGRADE` or `INSTALL_PARSE_FAILED_NO_CERTIFICATES`. Please put
that line, the phone and its Android version into an
[issue](https://github.com/c4g7-dev/Lattice/issues).

## Known limitations

- arm64-v8a only.
- A gallery made of several picture messages is its first picture for everything you do to it:
  a reaction, a reply and removing it apply to that picture. The pictures of a batch appear in
  the chat when their upload is done, not while it runs.
- With another device of your own in the same call, being alone is noticed once the call's
  media shows only your devices.
- A phone that loses its connection mid-call is taken out of it by the server only where the
  server has delayed events (MSC4140); elsewhere it stays listed until its membership expires.
- Welcome screens are set up, and a space's invite links listed, revoked or turned off, on the
  desktop only. A `lattice://` invite link opened with no account signed in is not kept through
  the login.
- Replies, edits and messages in threads are sent without link previews, and a hidden card shows
  again after a restart. Moving a link's video between its card and the mini player loads it again
  there at the time it had reached, as a web player cannot be moved; a video's state is not known
  while YouTube shows an ad, and a video in that state stops rather than popping out.
- Your share's budget counts everyone in the call, watching or not, as the desktop's does;
  counting only those who watch is built into the call library but off, for both apps to turn on
  together.
- A shared screen's audio is played as part of the call, so over a Bluetooth headset it is in
  the headset's call mode, mono and narrow.
- A 1440p or 1080p share at 30 fps is demanding for a phone.
- The rail of spaces has neither the desktop's own sections nor its dragging of spaces, sections
  and rooms (Element X cannot read those settings), no *People* inside a space, and no subspaces
  in the rail: a subspace's rooms are listed with its parent's.
- The desktop's *Strong* noise suppression (RNNoise) is not on the phone; some phones keep their
  own suppression on with *Off*. In the message layout, read receipts stay at the right edge under
  a message rather than in a column of their own.

## From InterCom to Lattice

26.11.1-intercom.15 is the first version called Lattice. It is an ordinary update of InterCom:

- **What changed** is what you see: the name, the icon (launcher, round, themed, and the small
  one of notifications), the splash screen, the logo of the first screens, and the texts that
  named the app.
- **What did not**: the package name `com.c4g7.intercom.android`, the signing key, the sign-in
  (the redirect scheme `com.c4g7.intercom.android` for `https://c4g7.com`), the accounts and
  everything stored. So the update installs over InterCom and you stay signed in; nothing has to
  be set up again. New sign-ins show "Lattice" as the client's name on the server. The version
  read `26.11.1-intercom.<n>` up to .20 and reads `26.11.1-lattice.<n>` from 26.11.1-lattice.21 on
  ([how the older versions find it](UPDATES.md#the-version-label)), and
  `adb logcat -s InterComCall matrix-rtc InterCom` still names the logs.
- **The releases** are at `github.com/c4g7-dev/Lattice`, called `c4g7-dev/InterCom` until
  26.11.1-intercom.20 (GitHub forwards the old address). From .15 to .20 each carried the APK
  twice, as `Lattice-Android-…` and as `InterCom-Android-…`; since .21 a release has
  `Lattice-Android-…` alone, and its bridge for the versions up to .20 has the APK as
  `InterCom-Android-…`. From 26.11.1-intercom.15 on the app accepts
  both names of the APK and both names of the repository, which is what made the rename
  possible. InterCom 26.11.1-intercom.14 and older accept only addresses below
  `https://github.com/c4g7-dev/InterCom/releases/download/`, which GitHub no longer gives: they
  find no update any more and have to be updated once by hand, by installing the APK of a newer
  release. More in [UPDATES.md](UPDATES.md#from-intercom-to-lattice).

## Source

The app is the fork [lattice-element-x-android](https://github.com/c4g7-dev/lattice-element-x-android),
with the call library fork [lattice-element-call-android](https://github.com/c4g7-dev/lattice-element-call-android)
and the RTC core fork [lattice-matrix-rust-rtc](https://github.com/c4g7-dev/lattice-matrix-rust-rtc),
all on branch `intercom` and included here as the submodules `element-x-android`,
`element-call-android` and `matrix-rust-rtc`. Building: [BUILDING.md](BUILDING.md#android).
