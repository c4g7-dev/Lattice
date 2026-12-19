# Design

Lattice is meant to be calm to sit in for hours and easy to read when somebody shares text. The
look follows from that: dark, quiet surfaces that stay out of the way of what is on them, one
colour that means "this is active", and an arrangement people already know from Discord.

| Lattice Midnight | Lattice Light |
| --- | --- |
| ![A space in Lattice's dark theme](images/overview.png) | ![The same space in Lattice Light](images/light-theme.png) |

## Principles

- **Content first.** Messages, pictures and shared screens are the brightest things on screen;
  the frame around them is near black and neutral. A shared code editor or document reads best
  on a surface that does not compete with it, and a near-black call does not glow around a dark
  editor.
- **Steps instead of shadows.** Depth is a few greys a step apart. In Lattice Midnight, the
  default, the room list and the timeline are one near-black surface with the rail a shade
  darker, parted by one-pixel hairlines; what sits on it (the composer, menus) is a quiet step up;
  what is chosen one more. Lattice Dark gives the rail, the room list and the timeline a step each.
  Nothing floats on a blur or a shadow, so edges stay crisp at any scale and in screenshots of
  screenshots.
- **One accent.** `#6875f5` marks what is selected, unread or actionable, and nothing else. Green
  means "speaking" (in the room list and on call tiles alike), red is for your own muted
  controls, "LIVE" and "leave". Everything else is grey.
- **Neutral greys.** The greys have no blue in them, so pictures and shared screens keep their
  own colours next to them.
- **Rounded, not soft.** Corners are 6 px for small controls, 8 px for rows, buttons and menus,
  12 px for cards, tiles and the composer, 16 px for dialogs.
- **Quiet motion.** People joining a voice channel slide in, leavers fade. Menus and dialogs
  appear where they belong and fade in there, without Compound's slide towards their place, and
  never show first somewhere else (since 1.12.36-lattice.25). With reduced motion nothing moves.

## The mark

<p>
  <img src="images/brand/lattice.svg" width="96" height="96" alt="The Lattice icon: three upright bars between two rows of dots, on a near-black tile">
  &nbsp;
  <img src="images/brand/lattice-loading.svg" width="96" height="96" alt="The mark while loading: the bars rise and fall">
  &nbsp;
  <img src="images/brand/lattice-connecting.svg" width="96" height="96" alt="The mark while connecting: a light goes round a ring of dots">
  &nbsp;
  <img src="images/brand/lattice-speaking-tile.svg" width="96" height="96" alt="The speaking indicator: three bars moving, in green">
</p>

A lattice is a grid of points: the rooms and people of a network. The three bars in it are a
voice. The icon is a near-black surface with the one accent on it: the tile is `#101013` (the
room list's grey until Lattice Dark's three steps of 1.12.36-lattice.22) with a border of `#26262d`, the outer bars and the dots are the accent `#6875f5`, the
middle bar is `#eef0ff`. At 32 px and below the dots are left out and only the bars remain; in
the tray on Linux the bars stand alone in white.

The mark moves in three places, and nowhere else:

| | Where | What moves |
| --- | --- | --- |
| Loading | The small window of an update at the start, the app before it has loaded and while it signs in | The bars rise and fall out of step, the dots light up in turn |
| Connecting | A call that is being joined | One light goes round a ring of dots |
| Speaking | Beside the name of whoever talks, in a voice channel's list of people | The three bars alone, in the green of the speaker's ring |

With reduced motion each of them is a still picture. The set, with the rasters and the Android
adaptive icon, is in `element-web/apps/desktop/intercom/brand/`;
`element-web/apps/desktop/intercom/gen-icons.sh` makes every icon of the desktop and web app
from it. The app was called InterCom, with a speech bubble for an icon, up to 1.12.35-intercom.14.

## Arrangement

Lattice keeps everything Matrix and Element do, and arranges it the way people know from
Discord:

- **A rail of spaces** on the far left: round icons that become rounded squares for the open
  space, with a marker at the edge for unread and open. Android has it too since
  26.11.1-lattice.24, beside the open space's channels.
- **Text and voice channels.** A space's rooms are listed as text channels (`#`) and voice
  channels (a speaker); a conversation with one person shows their face and presence.
- **Voice channels you drop into.** One click joins, nobody is rung, and the people in the call
  are listed under the channel: who speaks, who is muted, who is live.
- **Grouped messages.** A sender's first message carries the avatar and the time; the following
  ones sit close under it, with the time in the gutter on hover. Days are parted by a hairline.
  Everyone is on the left, you included: a conversation reads down one edge. Android lays a room
  out the same way since 26.11.1-lattice.24, the time shown on a press instead of on hover.
- **A user panel at the bottom left**, with your microphone and deafen, and, while you are in a
  call, the call's own controls and a way back to it.
- **Bars that line up.** At the top, the room's header and the header of the side panel beside it
  (a thread, the room's info, its people, …) are one height, 48 px, with one hairline under both
  that runs across the window and meets at the panel's border without a step (since
  1.12.36-lattice.26; the side panel's was 64 px). At the foot, the composer and the user panel are
  as high as each other, 52 px at the default text size, and as far from the window's edge.
- **The whole room takes a drop.** While files are dragged over the window, *Drop file here to
  upload* covers the room, its header and side panel included, as wherever they are dropped they
  go to the room's attachments; an open thread shows its own over its card (since
  1.12.36-lattice.26).
- **The call above the chat**, so a shared screen and the conversation about it are on screen
  together.
- **Dialogs of the call over the whole window.** The call has a part of the window; what it
  asks (what to share, its settings) is laid over all of it, the app dimmed behind, drawn as
  the app's own dialogs are.
- **Buttons in two parts** where an action has settings: the button does it at once (mute,
  camera, share with the settings of the last time), the chevron beside it opens the choices.
- **Controls that give way in order.** On a narrow screen the call's controls first get smaller
  and closer together, then the least needed leave: who is watching beside the share button
  (your stream's tile still says it), raising a hand, the layout switch, and the share button
  last. Nothing runs past the window's edge, and the stream floating over the grid shrinks with
  the window.
- **Looking closer at a stream.** A focused or full-screen stream zooms up to 4× where the
  pointer is and is moved by dragging; a small bar centred at the tile's foot, on the call's
  background with a hairline and the controls' 8 px corners, says how far in ("2×") with
  *Reset zoom* beside it, and nothing else on the tile changes. A pop-out window can stay on top
  of the others, from a button in its own bar.
- **Your streams in a row of their own.** With two or three screens shared, a bar above the
  call's controls lists them, each with who watches it, *Edit* and *Stop*; the call gives it a row
  rather than letting it cover a tile.
- **Videos keep their shape.** A Short stands in an upright frame and its card is only as wide as
  it, the title wrapping above; an upright video goes on in an upright mini player, the wide one
  turned on its side. Full screen is a button in the card's top right corner rather than over the
  video, whose playing frame takes the pointer, and the pop-out button sits beside it, of the same
  kind.
- **One player per video, where it was posted.** A video plays in its card and waits there when
  you leave the chat, at the time it reached; the mini player is something you ask for. While it
  plays there, the card shows the video's picture dimmed with "Playing in the mini player" and
  *Bring back*, so the same video is never in two places. A video stopped part way shows its time
  in the card's corner and a thin bar of how far it got.

## Sound

The sounds are Lattice's own: short chimes for joining and leaving and cues for mute and
deafen, made from sine waves by a script in each fork (`apps/desktop/intercom/gen-sounds.py` in
the web fork, `scripts/intercom-sounds.py` in the call fork). None is taken from another product.
The mute and deafen cues are low and soft, so that they are heard but do not intrude.

Joining is two soft notes a major third apart going up (C, E), leaving the same two coming down
and quieter (about -18 dBFS against -15). Each is a third of a second: the second note begins in
the tail of the first, the attacks are rounded (some 12 ms), a note is a sine with very little of
its octave, and nothing is left above 4 kHz. They are of one family with the ringtone below.

Every coming and going is heard once. Your own join and leave are played by the app, also while
you are deafened; those of the others by the call. The end of a call is one sound whichever side
hung up: the call is quiet from the moment you leave, and where it has just played somebody
else's leave (or the sound of a call that was declined or not answered) the app keeps yours back
for two seconds. A change in who is in the call has to stand for 0.6 seconds before it is a
sound, so a membership that flaps makes none; nor do your own other devices, a second device of
somebody who is already there, or what your own reconnect does to the list. Several people
arriving within 1.5 seconds are one chime.

A call that is not answered yet has two more, made by the same scripts. The ringtone of a call
coming in is four soft notes going up (G, B, D, G) and a rest, 2.4 seconds a round. The ringback
you hear while your own call rings the other side is two slower notes (A, C sharp) and a longer
rest, 3 seconds a round, and quieter. Both are warm rather than bright: a sine with a little of
the octave below and above, rounded attacks, nothing above 4 kHz, and silence at both ends of
the file so that the loop has no click. They replace Element's ring and ringback, and whatever
silenced those silences these.

Your own files can replace any of them; see the [changes list](CHANGES-FROM-ELEMENT.md#audio).
The Android app takes its copies from `element-web/apps/web/res/media/intercom/`.

## Tokens

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/brand/palette-dark.svg">
  <img src="images/brand/palette-light.svg" alt="The colours of Lattice Midnight as swatches: base, raised, selected, pressed, text, secondary text, accent, speaking, leave">
</picture>

Lattice Midnight, Lattice Dark and Lattice Light are custom themes in the desktop configuration
(`element-web/apps/desktop/intercom/config.json`), on top of a flat layer of CSS shared by every
theme. Lattice Midnight is the default (its id is still `custom-InterCom Dark`, from before the
rename; it was called Lattice Dark up to .22). "Match system theme" picks Lattice's themes: the
dark one chosen (Midnight unless Lattice Dark was chosen) and Lattice Light. The call (Element
Call) takes the same values in `element-call/src/intercom.css`, following the host's theme.

Since 1.12.36-lattice.23 there are two dark themes, the same on Android since
26.11.1-lattice.23 (Settings, Dark style, next to the theme):

- **Lattice Midnight**, near-black: the rail `#040405`, the room list and the chat one surface
  `#070708`, parted by hairlines `#1d1d21`; what sits on them a quiet step up: the composer, the
  user panel and the search `#131316`, menus and the composer's suggestions `#141417`, link cards
  and code `#0d0d10`, a message pointed at `#0b0b0d`, a room pointed at and the filter chips
  `#111114`; what is selected `#222227`.
- **Lattice Dark**, in steps: the rail darkest `#060608`, the room list a visible step brighter
  `#141417`, the chat between `#0a0a0c`. On the list a room pointed at and the chips `#1b1b1f`,
  the user panel and the search sunk into it `#0e0e11`; on the chat the composer and link cards
  `#121215`, a message pointed at `#0f0f12`, menus `#1d1d22`; hairlines `#202025`; selected
  `#232328`.

`#32323a` is only pressed or pointed at on top of *selected*, in both. Before .22 Lattice Dark
had a grey per surface (rail `#0a0a0c`, list `#101013`, timeline `#151518`, …); in .22 three
greys, `#0e0e11`, `#17171b`, `#212126`. Lattice Light keeps its grey per surface.

| Role | Lattice Midnight | Lattice Dark | Lattice Light |
| --- | --- | --- | --- |
| Rail of spaces | `#040405` | `#060608` | `#eceef2` |
| Room list | `#070708` | `#141417` | `#f6f7f9` |
| Timeline | `#070708` | `#0a0a0c` | `#ffffff` |
| Composer | `#131316` | `#121215` | per surface, as before |
| User panel, room search | `#131316` | `#0e0e11` | the rail's colour |
| Link cards, code | `#0d0d10` | `#121215` | per surface, as before |
| Menus, suggestions | `#141417` | `#1d1d22` | per surface, as before |
| Row pointed at, filter chips | `#111114` | `#1b1b1f` | per surface, as before |
| Message pointed at | `#0b0b0d` | `#0f0f12` | `#f3f5f8` |
| Hairlines, separators | `#1d1d21` | `#202025` | `#e1e6ec` |
| Selected, menu focus | `#222227` | `#232328` | `#e9ecf1` |
| Text | `#f0f0f3` | `#f0f0f3` | `#1b1d22` |
| Secondary text | `#8d8d97` | `#8d8d97` | `#656d77` |
| Accent | `#6875f5` | `#6875f5` | `#4f5bd5` |
| Warning, muted, leave | `#ff5b55` | `#ff5b55` | `#d92d3a` |

The six colours beyond Element's custom-theme names are `lattice-hairline-color`,
`lattice-hover-color`, `lattice-card-color`, `lattice-panel-color`, `lattice-list-raised-color`
and `lattice-float-color` (with `lattice-raised-color`, `-selected-` and `-pressed-` from .22);
only the dark themes name them, and each rule that reads one falls back to what the surface has
in the other themes.

| Call | Lattice Midnight | Lattice Dark |
| --- | --- | --- |
| Call background (the chat's colour) | `#070708` | `#0a0a0c` |
| Tile (the raised step; 12 px radius, a one-pixel border instead of a shadow) | `#131316` | `#121215` |
| What is chosen in the call | `#222227` | `#232328` |
| Controls on a tile | 8 px radius | 8 px radius |
| Name on a tile | a dark pill, `rgb(10 10 12 / 72%)` | the same |
| Who speaks | a green ring, the room list's green | the same |

The call learns the host's theme from the theme it is given (the widget URL's `theme`, and the
widget API's theme changes while it runs), which is the theme's id; Lattice Dark's id gives the
call Lattice Dark's greys, anything else dark Midnight's.

| Radius | Used for |
| --- | --- |
| 6 px | small controls |
| 8 px | rows, buttons, menus |
| 12 px | cards, call tiles, the composer |
| 16 px | dialogs |

## Android

Lattice for Android has the same values as Compound's semantic colours
(`element-x-android/libraries/compound/…/theme/InterComPalette.kt`), which every component of
Element X reads, in two dark styles chosen in Settings (Dark style, next to the theme; Midnight by
default, either one whenever the app is dark, also when it follows the system): the chat list and
the chat as on the desktop (Midnight `#070708` for both; Dark `#141417` and `#0a0a0c`), what is
raised from the chat (the message field, the bars for older and new messages) the raised step
(`#131316`; `#121215`), link cards, other people's messages and reactions the card step
(`#0d0d10`; `#121215`) with the hairline (`#1d1d21`; `#202025`), the chat list's search field and
filters `#111114`/`#1b1b1f`, menus `#141417`/`#1d1d22`, your own messages and what is selected the
selected step (`#222227`; `#232328`), and Compound's accent roles the one accent. The native call
follows the style (`latticeCallColors` in `features/callnative/impl`): the call on the chat's
colour, a tile raised, the control bar's pill the selected step. Text in the accent is a step
lighter (`#8089f7`) for a contrast of 6:1 on the dark surfaces; a unit test holds text to WCAG AA
on every surface of both styles. Material's corners are 6, 8, 12 and 16 dp.

Since 26.11.1-lattice.24 the home screen and the timeline are arranged as on the desktop. The rail
of spaces is 72 dp wide and the darkest surface, as the desktop's (`#040405` in Midnight, `#060608`
in Dark, `#eceef2` in Light), with a hairline between it and the channel list in the dark styles;
its icons are 48 dp, the open space a square with 16 dp corners and a 40 dp marker at the edge, an
unread one an 8 dp marker. The timeline's measures are the desktop's fitted to a phone: a 40 dp
avatar 16 dp from the edge, the text 68 dp from it and 16 dp from the other edge, 14 dp above a
group and 2 dp around each message; pictures and videos up to 360 dp wide with 8 dp corners, voice
messages, files and polls on a card of the card colour with a hairline, up to 320 dp. Every colour
comes from the style's palette. A conversation with one person in the channel list shows its own
picture where it has one and that person's otherwise, as on the desktop (since 26.11.1-lattice.26;
before, only its own, which such a conversation rarely has).

Since 26.11.1-lattice.25 a link's video plays in its card on the phone too, with the desktop's
pop-out button beside full screen, the dimmed picture with *Bring back*, and the time and its thin
bar where it stopped. Held sideways, the column of people beside a shared screen keeps its usual
tiles where the call's controls are beside it; where they would reach under it, its tiles get
slightly smaller so that the top of the next one shows, and if they still would, the column ends
above the controls rather than letting a tile show through them. The top bar ends beside the
column where its settings button would sit on a tile.
