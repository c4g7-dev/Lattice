# Releasing

A release is the built apps and the public repository saying what they do. `tools/release.sh`
(desktop) and `tools/android-release.sh` (Android) do the first; this list is the second. Go
through it before the tag: the release notes and the pictures in them are taken from the tagged
commit.

## Names

The app is Lattice; it was InterCom up to desktop 1.12.35-intercom.14. Versions have the form
`<Element version>-lattice.<N>` since 1.12.36-lattice.21 (`-intercom.<N>` up to .20), the tags
`v…` / `android-v…`. Every install compares them and finds the releases by them, and the ones up
to .20 read the old label alone: so each release also goes out as its **bridge**, the same files
under the tag of the same revision labelled `intercom` (`v1.12.36-intercom.21`), which the scripts
publish after it unless they are given `--no-bridge`; leave a bridge out only once no install up
to .20 is left ([why](UPDATES.md#the-version-label)). `<N>` goes on from the last release, of
either label, and the scripts refuse a version that is not above it. The release titles say
"[Desktop] Lattice <version> · Linux & Windows". The repository is `c4g7-dev/Lattice`, called
`c4g7-dev/InterCom` until 1.12.36-intercom.20 ([why it waited](UPDATES.md#from-intercom-to-lattice));
the forks are `lattice-…`, their branch `intercom`, their tags `lattice-v<version>` and
`lattice-android-v<version>` (`intercom-v…`, `intercom-android-v…` up to .20).

## Before the tag

1. **`CHANGELOG.md`** has a section `## <version>` (`## Android <version>` for Android): what
   changed, for the people who use the app, the most visible first. It becomes the notes of the
   GitHub release, and the desktop app shows it under "What's new" as text and lists; pictures
   and tables of pictures are left out there, so no sentence may depend on one. Say how each
   change was checked, and what was not.
2. **`README.md`**: if the change is one a user sees, the highlights ("What you get") and the
   comparison table still say what the app does.
3. **`docs/CHANGES-FROM-ELEMENT.md`**: a row for every change in behaviour compared to Element,
   or the changed row, with the version in **Since** (`.13`, `A.8`).
4. The document of the part that changed, when it did:
   [`UPDATES.md`](UPDATES.md) (how the apps update), [`ANDROID.md`](ANDROID.md),
   [`DESIGN.md`](DESIGN.md) (colours, surfaces, arrangement),
   [`DIAGNOSTICS.md`](DIAGNOSTICS.md) (new records or fields),
   [`AUDIO-LINUX.md`](AUDIO-LINUX.md), [`BUILDING.md`](BUILDING.md).
5. **Screenshots** in `docs/images/` for what looks different: new ones, or the old ones
   replaced. Taken from the real interface with made-up people on `example.org` only, never
   from a real account. Look at each before committing it. Pictures in the changelog are linked
   by the tag (`https://raw.githubusercontent.com/c4g7-dev/Lattice/v<version>/docs/images/…`),
   so that old notes keep their pictures.
6. Everything is committed: this repository on `main`, the forks on `intercom`.

`tools/release.sh` warns, and goes on, when `README.md` or `docs/CHANGES-FROM-ELEMENT.md` has
not changed since the last release tag. A release that changes nothing a user sees is the one
case where that is right.

## The release

```sh
tools/release.sh 1.12.36-lattice.21          # builds here, tags, pushes, publishes it and its bridge
tools/release.sh 1.12.36-lattice.21 --ci     # tags and pushes; the workflow builds and publishes
```

`tools/release.sh --help` has the rest; Android is in [BUILDING.md](BUILDING.md#releasing). The
running apps find a release within minutes of its publication, so it is published only with
all its files on it (the script keeps it a draft until then).

## After the push

1. The release has its files under their names (`Lattice-<version>-linux-x64.tar.gz`,
   `Lattice-Setup-<version>-x64.exe`, `SHA256SUMS` of both), and `sha256sum -c SHA256SUMS` passes
   on a fresh download. Its bridge `v<Element version>-intercom.<N>` is published, not as
   "latest", with the same two files as `Lattice-<Element version>-intercom.<N>-…` and their
   `SHA256SUMS`, which passes too. (Up to .20 a release also had the two files as `InterCom-…`.)
   The same for Android: `android-v<version>` with `Lattice-Android-<version>-arm64-v8a.apk`, and
   its bridge with `InterCom-Android-<bridge>-arm64-v8a.apk` and an `android-update.json` naming
   the bridge's version and the release's version code.
2. `intercomVersion` in the `package.json` inside `resources/app.asar` is the version (labelled
   `lattice`), on both platforms, `intercomBrand` is `Lattice` and `productName` is still `InterCom` (the profile
   directory and the keyring entry are named after it, see
   [UPDATES.md](UPDATES.md#from-intercom-to-lattice)), and neither `app.asar` nor `webapp.asar`
   holds a path of the build machine.
3. The links and pictures answer 200: the release page, the pictures of its notes, and the
   pictures of every document that changed, as GitHub shows them.
