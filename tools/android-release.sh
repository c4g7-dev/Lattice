#!/usr/bin/env bash
# Collects and publishes a release of Lattice for Android (called InterCom for Android up to 26.11.1-intercom.14,
# and its versions read "intercom" up to 26.11.1-intercom.20).
#
#   tools/android-release.sh <version> [--build] [--no-publish] [--prerelease] [--no-bridge]
#
#   <version>      e.g. 26.11.1-lattice.21: the Element X version the app is based on, then
#                  "lattice" and the revision (1 to 79, the same as the desktop release of the
#                  round; it goes on from 26.11.1-intercom.20). CHANGELOG.md must have a
#                  "## Android <version>" section.
#   --build        build the app first (element-x-android, :app:assembleFdroidRelease). The RTC
#                  core and the call library must already be in ~/.m2, see docs/BUILDING.md.
#                  Without it, the APK that is already built is taken.
#   --no-publish   collect the files in release/android-<version>/ and stop: no commit, no tag,
#                  no push, no GitHub release
#   --prerelease   mark the GitHub release as a pre-release; the app offers it only to those
#                  who turned on "Offer pre-releases"
#   --no-bridge    publish the release alone, without its bridge (below). Only once no install
#                  up to 26.11.1-intercom.20 is left to update.
#
# The bridge. Installs up to 26.11.1-intercom.20 read versions and tags "<yy.mm.n>-intercom.<r>"
# alone: a release labelled lattice is not one to them. So each release also goes out as
# android-v<yy.mm.n>-intercom.<r>, the same revision under the old label (the same version code),
# with the APK as InterCom-Android-<that version>-arm64-v8a.apk and an android-update.json that
# names that version and that file but the version code of the real APK, which is what they
# compare and what Android checks: the layout every release from 26.11.1-intercom.15 to .20 had.
# They install it like any release and are then the release itself, which reads both labels,
# puts a release above its bridge and takes the notes of the release, not the bridge's, for
# "What's new". The bridge is published after the release. (26.11.1-intercom.9 was a bridge of
# this kind for 26.11.1-intercom.7 and older, which read a revision of one digit; they and every
# version up to .14 take files only from c4g7-dev/InterCom and are out of reach since the rename.)
#
# What it does:
#   1. checks the APK: package, version name and version code as expected for <version>, one
#      signer, the same certificate as the release before (ANDROID_CERT_SHA256 below), arm64-v8a
#      only, and no path of this machine in InterCom's own native library
#   2. writes to release/android-<version>/:
#        Lattice-Android-<version>-arm64-v8a.apk    the APK
#        android-update.json   what the app's updater reads, see below
#        SHA256SUMS            over both
#        notes.md              the section of CHANGELOG.md
#      and the bridge's files to release/android-<version>/bridge-<bridge>/
#   3. commits the submodule pointers, tags this repository android-v<version> (and the bridge's
#      tag on the same commit) and the three forks lattice-android-v<version>, pushes branches
#      and tags
#   4. creates the GitHub release as a draft, uploads the files, then publishes it, never as
#      "latest": that is the desktop's newest release, which the desktop app's updater and
#      the README's download links follow.
#
# android-update.json (the app's updater, element-x-android/features/intercomupdate):
#   {
#     "schema": 1,
#     "package": "com.c4g7.intercom.android",
#     "versionCode": 2026110141,          what Android compares; read from the APK
#     "versionName": "26.11.1-lattice.21",   the tag's version
#     "abi": "arm64-v8a",
#     "minSdk": 24,
#     "apk": "Lattice-Android-26.11.1-lattice.21-arm64-v8a.apk",   a file of the same release;
#                                         from 26.11.1-intercom.15 on the app downloads whichever
#                                         of the two names this states. (Up to .20 it named the
#                                         InterCom-Android-… copy, the one name .14 and older
#                                         know; the bridges still do.)
#     "size": 130000000,
#     "sha256": "<of the APK, hex>",
#     "notes": "<plain text shown in the app>"
#   }
# The releases are in c4g7-dev/Lattice, called c4g7-dev/InterCom until 26.11.1-intercom.20
# (GitHub forwards the old address). From 26.11.1-intercom.15 on the app accepts both names;
# 26.11.1-intercom.14 and older accept only the old one and find no update since the rename.
#
# The app lists the repository's 30 newest releases, takes the tags android-v<version> (not
# drafts; pre-releases only on request), orders them by the version in the tag and reads this
# file of the newest one that is newer than itself. From 26.11.1-lattice.21 on it reads both
# labels, and of a release and its bridge takes the release. The version code in the file is
# what counts; the one derived from the tag, ((2000+yy)*10000 + mm*100 + n)*100 + 20 + revision,
# only orders the list, and has no label in it. (20 is the ABI digit of arm64-v8a, the only APK
# there is; a revision of two digits runs into it, which keeps the codes rising: 2026110127 for
# revision 7, 2026110141 for 21, up to revision 79.) A release without this file is still
# understood through SHA256SUMS.
#
# Needs: git, gh (logged in), sha256sum, python3, and the Android SDK build tools (aapt2,
# apksigner) under ANDROID_HOME. For --build also what docs/BUILDING.md lists, and the signing
# key in the environment (INTERCOM_ANDROID_STOREFILE and the three beside it).
# The app is never installed or started.
#
# Environment:
#   INTERCOM_REPO          GitHub repository of the release (default: from the origin remote)
#   ANDROID_CERT_SHA256    SHA-256 of the certificate every release is signed with
#   GRADLE_ARGS            extra arguments for the build, e.g. "--max-workers=4"
set -euo pipefail

usage() { sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; }
die() { echo "android-release: $*" >&2; exit 1; }

# The certificate of android-v26.11.1-intercom.1 and every release since. An APK signed with
# another key does not install over them, so it is never published.
ANDROID_CERT_SHA256="${ANDROID_CERT_SHA256:-a823f39d8eddd31affbbee21ef8eeab99c4d36c7f3b119cdb559e6ef51c4d4cc}"
PACKAGE="com.c4g7.intercom.android"
ABI="arm64-v8a"

VERSION=""
BUILD=0
PUBLISH=1
PRERELEASE=0
BRIDGE_WANTED=1
while [[ $# -gt 0 ]]; do
    case "$1" in
        -h | --help) usage; exit 0 ;;
        --build) BUILD=1 ;;
        --no-publish) PUBLISH=0 ;;
        --prerelease) PRERELEASE=1 ;;
        --no-bridge) BRIDGE_WANTED=0 ;;
        --bridge) echo "--bridge is gone: every release has its bridge, <yy.mm.n>-intercom.<revision>, unless --no-bridge" >&2; exit 2 ;;
        -*) echo "Unknown option: $1" >&2; exit 2 ;;
        *) VERSION="$1" ;;
    esac
    shift
done
if [[ "$VERSION" =~ ^[0-9.]+-intercom\.[0-9]+$ ]]; then
    echo "Versions read lattice since 26.11.1-lattice.21: tools/android-release.sh ${VERSION/-intercom./-lattice.}" >&2
    echo "publishes it, and android-v$VERSION as its bridge for the installs up to 26.11.1-intercom.20." >&2
    exit 2
fi
VERSION_RE='^([0-9]{2})\.([0-9]{1,2})\.([0-9]{1,2})-lattice\.([1-9][0-9]?)$'
if [[ ! "$VERSION" =~ $VERSION_RE ]] || ((BASH_REMATCH[4] > 79)); then
    echo "Usage: tools/android-release.sh <version> [--build] [--no-publish] [--prerelease] [--no-bridge]   (e.g. 26.11.1-lattice.21; the revision is 1 to 79)" >&2
    exit 2
fi
# As plugins/src/main/kotlin/Versions.kt and app/build.gradle.kts of element-x-android compute it: the label is not in it.
EXPECTED_CODE=$(( ((2000 + 10#${BASH_REMATCH[1]}) * 10000 + 10#${BASH_REMATCH[2]} * 100 + 10#${BASH_REMATCH[3]}) * 100 + 20 + BASH_REMATCH[4] ))

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
TAG="android-v$VERSION"
FORK_TAG="lattice-android-v$VERSION"
FORKS=(matrix-rust-rtc element-call-android element-x-android)
REPO="${INTERCOM_REPO:-$(git remote get-url origin | sed -E 's#(git@github.com:|https://github.com/)##; s#\.git$##')}"
OUT="$ROOT/release/android-$VERSION"
# The APK under the app's name, which the manifest states.
APK_NAME="Lattice-Android-$VERSION-$ABI.apk"
# The same release under the old label, for the installs up to 26.11.1-intercom.20: the same revision,
# so the same version code, and the APK under the name those versions ask that version for.
BRIDGE=""
if ((BRIDGE_WANTED)); then
    BRIDGE="${VERSION/-lattice./-intercom.}"
    BRIDGE_TAG="android-v$BRIDGE"
    BRIDGE_OUT="$OUT/bridge-$BRIDGE"
    BRIDGE_APK="InterCom-Android-$BRIDGE-$ABI.apk"
fi

# The rank of a version or tag of either label: the Element X version and the revision, as the version code orders them.
rank() { sed -E 's/^android-v//; s/-(intercom|lattice)\./ /' <<<"$1"; }
# Whether release $1 is newer than release $2, by rank
newer() { [[ "$(rank "$1")" != "$(rank "$2")" && "$(printf '%s\n' "$(rank "$1")" "$(rank "$2")" | sort -V | tail -n 1)" == "$(rank "$1")" ]]; }

# A release must be newer than every one before it, of either label: the apps would never offer it otherwise. A
# tag of this release or its bridge that is there already is this release's from an earlier run, which must be
# on the same commit: the bridge's tag must never move a release that is there under that name.
if git rev-parse -q --verify "refs/tags/$TAG" >/dev/null; then
    if [[ -n "$BRIDGE" ]] && git rev-parse -q --verify "refs/tags/$BRIDGE_TAG" >/dev/null &&
        [[ "$(git rev-parse "$BRIDGE_TAG^{commit}")" != "$(git rev-parse "$TAG^{commit}")" ]]; then
        die "the tag $BRIDGE_TAG is on another commit than $TAG: it is not this release's bridge"
    fi
else
    if [[ -n "$BRIDGE" ]] && git rev-parse -q --verify "refs/tags/$BRIDGE_TAG" >/dev/null; then
        die "the tag $BRIDGE_TAG exists already: the bridge of $VERSION must be a tag of its own"
    fi
    NEWEST="$(git tag --list 'android-v*' | grep -E '^android-v[0-9]{2}\.[0-9]{1,2}\.[0-9]{1,2}-(intercom|lattice)\.[0-9]{1,2}$' |
        while read -r tag; do printf '%s %s\n' "$(rank "$tag")" "$tag"; done | sort -V | tail -n 1 | cut -d' ' -f3 || true)"
    if [[ -n "$NEWEST" ]] && ! newer "$VERSION" "$NEWEST"; then
        die "$VERSION is not newer than the release $NEWEST: its revision must be above that one's"
    fi
fi
BUILT_APK="element-x-android/app/build/outputs/apk/fdroid/release/app-fdroid-$ABI-release.apk"

# The section of CHANGELOG.md for this version, without its heading
notes() {
    awk -v h="## Android $VERSION" '
        $0 == h { on = 1; next }
        on && /^## / { exit }
        on { print }
    ' CHANGELOG.md | sed -e '/./,$!d'
}
[[ -n "$(notes)" ]] || die "CHANGELOG.md has no section '## Android $VERSION'"

BUILD_TOOLS="$(ls -d "${ANDROID_HOME:?ANDROID_HOME is not set}"/build-tools/* | sort -V | tail -1)"
[[ -x "$BUILD_TOOLS/aapt2" && -x "$BUILD_TOOLS/apksigner" ]] || die "no aapt2 and apksigner in $BUILD_TOOLS"

if [[ $BUILD == 1 ]]; then
    [[ -n "${INTERCOM_ANDROID_STOREFILE:-}" ]] || die "--build needs the signing key in the environment (INTERCOM_ANDROID_STOREFILE, ...)"
    # shellcheck disable=SC2086
    (cd element-x-android && ./gradlew :app:assembleFdroidRelease ${GRADLE_ARGS:-})
fi
[[ -f "$BUILT_APK" ]] || die "$BUILT_APK is not built (see docs/BUILDING.md, or pass --build)"

echo "== Checking $BUILT_APK"
badging="$("$BUILD_TOOLS/aapt2" dump badging "$BUILT_APK")"
field() { sed -n "s/^package:.* $1='\([^']*\)'.*/\1/p" <<<"$badging"; }
[[ "$(field name)" == "$PACKAGE" ]] || die "the APK is $(field name), not $PACKAGE"
[[ "$(field versionName)" == "$VERSION" ]] || die "the APK is version $(field versionName), not $VERSION"
VERSION_CODE="$(field versionCode)"
[[ "$VERSION_CODE" == "$EXPECTED_CODE" ]] || die "the APK has version code $VERSION_CODE, expected $EXPECTED_CODE for $VERSION"
MIN_SDK="$(sed -n "s/^minSdkVersion:'\([0-9]*\)'.*/\1/p" <<<"$badging")"
[[ "$(sed -n "s/^native-code: //p" <<<"$badging")" == "'$ABI'" ]] || die "the APK is not for $ABI alone"

signers="$("$BUILD_TOOLS/apksigner" verify --print-certs --verbose "$BUILT_APK")" || die "the APK's signature does not verify"
# One line per signature scheme, all of the same certificate.
cert="$(sed -n 's/^.*certificate SHA-256 digest: //p' <<<"$signers" | sort -u)"
[[ "$cert" == "$ANDROID_CERT_SHA256" ]] || die "the APK is signed with $cert, the releases with $ANDROID_CERT_SHA256: it would not install over them"
grep -q '^Number of signers: 1$' <<<"$signers" || die "the APK does not have exactly one signer"
for scheme in "v2 scheme (APK Signature Scheme v2)" "v3 scheme (APK Signature Scheme v3)"; do
    grep -q "^Verified using $scheme: true" <<<"$signers" || die "the APK is not signed with the $scheme"
done

# InterCom's own native library must not name this machine. (The libraries of other projects
# name the machines of their own builds, GitHub's runners.)
if unzip -p "$BUILT_APK" "lib/$ABI/libmatrix_rtc_ffi.so" | LC_ALL=C grep -a -q -e "$HOME" -e "/home/"; then
    die "libmatrix_rtc_ffi.so names a directory of this machine; rebuild the core with matrix-rust-rtc/scripts/build-intercom-android.sh"
fi
if unzip -p "$BUILT_APK" | LC_ALL=C grep -a -q -F -e "$HOME/"; then
    die "the APK contains the path $HOME/"
fi

echo "== Collecting the files in $OUT"
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$BUILT_APK" "$OUT/$APK_NAME"
notes >"$OUT/notes.md"
VERSION="$VERSION" VERSION_CODE="$VERSION_CODE" MIN_SDK="$MIN_SDK" PACKAGE="$PACKAGE" ABI="$ABI" APK_NAME="$APK_NAME" OUT="$OUT" python3 - <<'PY'
import hashlib, json, os, re

out = os.environ["OUT"]
apk = os.path.join(out, os.environ["APK_NAME"])
digest = hashlib.sha256()
with open(apk, "rb") as f:
    for block in iter(lambda: f.read(1 << 20), b""):
        digest.update(block)

# The app shows the notes as plain text: the items of the changelog's list, without their
# markup, up to the known limitations.
lines = []
for line in open(os.path.join(out, "notes.md"), encoding="utf-8").read().split("\n"):
    if re.match(r"- (Known limitations|\*\*Not tested)", line):
        break
    lines.append(line)
text = "\n".join(lines)
text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text).replace("`", "")
paragraphs = [" ".join(p.split()) for p in re.split(r"\n\s*\n|\n(?=- )", text) if p.strip()]
notes = "\n\n".join(p.replace("- ", "• ", 1) for p in paragraphs if p.startswith("- "))

manifest = {
    "schema": 1,
    "package": os.environ["PACKAGE"],
    "versionCode": int(os.environ["VERSION_CODE"]),
    "versionName": os.environ["VERSION"],
    "abi": os.environ["ABI"],
    "minSdk": int(os.environ["MIN_SDK"]),
    "apk": os.environ["APK_NAME"],
    "size": os.path.getsize(apk),
    "sha256": digest.hexdigest(),
    "notes": notes,
}
with open(os.path.join(out, "android-update.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)
    f.write("\n")
PY
(cd "$OUT" && sha256sum "$APK_NAME" android-update.json >SHA256SUMS)
ls -l "$OUT"
cat "$OUT/SHA256SUMS"

# The bridge: the same APK under the name an install up to 26.11.1-intercom.20 asks the tag it can read for
# (a hard link: no second copy on the disk).
if [[ -n "$BRIDGE" ]]; then
    mkdir -p "$BRIDGE_OUT"
    ln "$OUT/$APK_NAME" "$BRIDGE_OUT/$BRIDGE_APK"
    VERSION="$VERSION" BRIDGE="$BRIDGE" BRIDGE_APK="$BRIDGE_APK" OUT="$OUT" BRIDGE_OUT="$BRIDGE_OUT" python3 - <<'PY'
import json, os

manifest = json.load(open(os.path.join(os.environ["OUT"], "android-update.json"), encoding="utf-8"))
version, bridge = os.environ["VERSION"], os.environ["BRIDGE"]
# The version code, the size and the checksum stay those of the real APK.
manifest["versionName"] = bridge
manifest["apk"] = os.environ["BRIDGE_APK"]
manifest["notes"] = f"This installs Lattice {version}.\n\n" + manifest["notes"]
with open(os.path.join(os.environ["BRIDGE_OUT"], "android-update.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)
    f.write("\n")
PY
    {
        echo "**This is Lattice $VERSION** under a tag that Lattice for Android up to 26.11.1-intercom.20 can read:"
        echo "they read versions labelled \`intercom\` alone, so they do not see \`$TAG\`. The APK is the same file as"
        echo "[\`$APK_NAME\`](https://github.com/$REPO/releases/tag/$TAG); installing it gives $VERSION, which then"
        echo "follows the ordinary releases. For a new installation take [$TAG](https://github.com/$REPO/releases/tag/$TAG)."
        echo
        cat "$OUT/notes.md"
    } >"$BRIDGE_OUT/notes.md"
    (cd "$BRIDGE_OUT" && sha256sum "$BRIDGE_APK" android-update.json >SHA256SUMS)
    cmp -s "$OUT/$APK_NAME" "$BRIDGE_OUT/$BRIDGE_APK" || die "the bridge's APK is not the release's"
    # What 26.11.1-intercom.15 to .20 require of the bridge, which no later change may break: its tag's version, the
    # APK under a name they know for it, and the real version code, which Android checks the APK against.
    python3 - "$BRIDGE_OUT/android-update.json" "$BRIDGE" "$BRIDGE_APK" "$VERSION_CODE" <<'PY'
import json, sys
manifest = json.load(open(sys.argv[1], encoding="utf-8"))
expected = {"versionName": sys.argv[2], "apk": sys.argv[3], "versionCode": int(sys.argv[4])}
for key, value in expected.items():
    if manifest[key] != value:
        sys.exit(f"the bridge's android-update.json has {key} {manifest[key]!r}, the installs up to 26.11.1-intercom.20 need {value!r}")
PY
    ls -l "$BRIDGE_OUT"
fi

if [[ $PUBLISH == 0 ]]; then
    echo "== Not publishing (--no-publish)"
    exit 0
fi

echo "== Tagging and pushing"
for fork in "${FORKS[@]}"; do
    [[ -z "$(git -C "$fork" status --porcelain)" ]] || die "$fork has uncommitted changes"
    git -C "$fork" tag -f "$FORK_TAG"
    git -C "$fork" push origin HEAD:refs/heads/intercom "refs/tags/$FORK_TAG"
done
# Only the three pointers: the desktop's submodules and files may be in the middle of their own
# work in this checkout, which is also why the pull stashes what is not committed.
git add "${FORKS[@]}"
git diff --cached --quiet -- "${FORKS[@]}" || git commit -m "Android $VERSION: submodule pointers" -- "${FORKS[@]}"
# The release notes are this version's section, which must be committed as it is here; the
# desktop's sections of the same file may be in the middle of their own work.
# awk reads to the end: leaving at the next heading would end `git show` with a broken pipe, which pipefail takes
# for a failure whenever the file is longer than the pipe holds.
committed_notes="$(git show HEAD:CHANGELOG.md | awk -v h="## Android $VERSION" '$0 == h && !seen { on = 1; seen = 1; next } on && /^## / { on = 0 } on { print }' | sed -e '/./,$!d')"
[[ "$committed_notes" == "$(notes)" ]] || die "the section '## Android $VERSION' of CHANGELOG.md is not committed as it is; the release notes come from it"
# The desktop's releases are pushed to the same branch.
git pull --rebase --autostash origin main
git tag -f "$TAG"
git push origin HEAD:main "refs/tags/$TAG"

echo "== Publishing $TAG on $REPO"
if gh release view "$TAG" --repo "$REPO" >/dev/null 2>&1; then
    gh release edit "$TAG" --repo "$REPO" --title "[Android] Lattice $VERSION · arm64" --notes-file "$OUT/notes.md"
else
    # A draft until its files are on it: the app must never find a release without them.
    gh release create "$TAG" --repo "$REPO" --verify-tag --draft --latest=false \
        --title "[Android] Lattice $VERSION · arm64" --notes-file "$OUT/notes.md"
fi
gh release upload "$TAG" --repo "$REPO" --clobber "$OUT/$APK_NAME" "$OUT/android-update.json" "$OUT/SHA256SUMS"
if [[ $PRERELEASE == 1 ]]; then
    gh release edit "$TAG" --repo "$REPO" --draft=false --prerelease --latest=false
else
    gh release edit "$TAG" --repo "$REPO" --draft=false --latest=false
fi
gh release view "$TAG" --repo "$REPO"

if [[ -n "$BRIDGE" ]]; then
    echo "== Publishing the bridge $BRIDGE_TAG"
    git tag -f "$BRIDGE_TAG" "$TAG^{commit}"
    git push origin "refs/tags/$BRIDGE_TAG"
    BRIDGE_TITLE="[Android] Lattice $VERSION · arm64 (for 26.11.1-intercom.20 and older)"
    if gh release view "$BRIDGE_TAG" --repo "$REPO" >/dev/null 2>&1; then
        gh release edit "$BRIDGE_TAG" --repo "$REPO" --title "$BRIDGE_TITLE" --notes-file "$BRIDGE_OUT/notes.md"
    else
        gh release create "$BRIDGE_TAG" --repo "$REPO" --verify-tag --draft --latest=false \
            --title "$BRIDGE_TITLE" --notes-file "$BRIDGE_OUT/notes.md"
    fi
    gh release upload "$BRIDGE_TAG" --repo "$REPO" --clobber "$BRIDGE_OUT/$BRIDGE_APK" "$BRIDGE_OUT/android-update.json" "$BRIDGE_OUT/SHA256SUMS"
    if [[ $PRERELEASE == 1 ]]; then
        gh release edit "$BRIDGE_TAG" --repo "$REPO" --draft=false --prerelease --latest=false
    else
        gh release edit "$BRIDGE_TAG" --repo "$REPO" --draft=false --latest=false
    fi
    gh release view "$BRIDGE_TAG" --repo "$REPO"
fi
