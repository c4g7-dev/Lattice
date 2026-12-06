#!/usr/bin/env bash
# Builds and publishes a Lattice desktop release. (The app was called InterCom up to
# 1.12.35-intercom.14, and its versions read "intercom" up to 1.12.36-intercom.20; the branches
# keep the name.)
#
#   tools/release.sh <version> --ci [--no-bridge]
#   tools/release.sh <version> [--skip-build] [--no-publish] [--no-bridge]
#
#   <version>      e.g. 1.12.36-lattice.21: the Element Web version Lattice is based on, then
#                  "lattice" and Lattice's revision, which goes on from the last release
#                  (1.12.36-intercom.20) and starts again at 1 with a new Element Web version.
#                  CHANGELOG.md must have a "## <version>" section.
#   --ci           build nothing here: commit the submodule pointers, tag and push, and let the
#                  release workflow (.github/workflows/release.yml) build both targets and
#                  publish the GitHub release and its bridge. Needs GitHub Actions to be usable
#                  for the account.
#   --skip-build   reuse the builds already in element-web/apps/desktop/{dist-release,dist-win}
#   --no-publish   build and collect the assets in release/<version>/, then stop: no commit, no
#                  tag, no push, no GitHub release
#   --no-bridge    publish the release alone, without its bridge (below). Only once no install
#                  up to 1.12.36-intercom.20 is left to update.
#
# The bridge. Installs up to 1.12.36-intercom.20 read versions and tags "<x.y.z>-intercom.<n>"
# alone: a release labelled lattice is not one to them. So each release also goes out as
# v<x.y.z>-intercom.<n>, the same revision under the old label, with the same two files under the
# names those installs ask for that version by (Lattice-<x.y.z>-intercom.<n>-linux-x64.tar.gz,
# Lattice-Setup-<x.y.z>-intercom.<n>-x64.exe) and their SHA256SUMS. They install it like any
# release and are then the release itself, which reads both labels, puts a release above its
# bridge, and takes no bridge for an update. The bridge is published after the release, and never
# as "latest". An install that is offline for a while still finds an older bridge: it asks for the
# 30 newest releases when the 5 newest hold no desktop release it can read.
#
# What it does without --ci:
#   1. builds Element Call (embedded), the web app, the Linux app and the Windows installer,
#      one heavy step at a time
#   2. collects Lattice-<version>-linux-x64.tar.gz, Lattice-Setup-<version>-x64.exe and their
#      SHA256SUMS in release/<version>/, and the bridge's in release/<version>/bridge-<bridge>/
#   3. commits the submodule pointers, tags this repository v<version> (and the bridge's tag on
#      the same commit) and the two forks lattice-v<version>, and pushes branches and tags
#   4. creates or updates the GitHub release with the notes from CHANGELOG.md; files already
#      on it are kept, and SHA256SUMS covers all of them. A new release is a draft until its
#      files are on it. Then the same for the bridge, with a line on what it is above the notes.
#
# The app updates itself from these releases (element-web/apps/desktop/src/intercom-updater.ts):
# it needs the tag v<version>, this platform's file under a name it knows and SHA256SUMS, and it
# knows its own version from INTERCOM_VERSION, which this script sets for the build. The files
# under the names from before the rename (InterCom-…), which the releases from 1.12.35-intercom.15
# to .20 also had, are left out: the installs that know only those names (up to .14) take no file
# from the renamed repository anyway, and every later one takes Lattice-… first.
#
# Before a release, go through docs/RELEASING.md: the changelog, the README, the list of changes
# and the screenshots are part of it. The script warns, and goes on, when README.md or
# docs/CHANGES-FROM-ELEMENT.md did not change since the last release tag.
#
# Needs: git, node and gh (logged in); for a local build also pnpm 12, wine (Windows installer)
# and sha256sum.
# The built application is never started.
#
# Environment:
#   INTERCOM_REPO      GitHub repository of the release (default: taken from the origin remote)
#   INTERCOM_WINEPREFIX  wine prefix for the Windows build
#                        (default: ~/.cache/electron-builder/intercom-wine-prefix, never ~/.wine)
#   WEBPACK_JOBS       caps the minifier's workers when memory is tight
set -euo pipefail

usage() { sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; }

VERSION=""
SKIP_BUILD=0
PUBLISH=1
CI=0
BRIDGE_WANTED=1
for arg in "$@"; do
    case "$arg" in
        -h | --help) usage; exit 0 ;;
        --ci) CI=1 ;;
        --skip-build) SKIP_BUILD=1 ;;
        --no-publish) PUBLISH=0 ;;
        --no-bridge) BRIDGE_WANTED=0 ;;
        -*) echo "Unknown option: $arg" >&2; exit 2 ;;
        *) VERSION="$arg" ;;
    esac
done
VERSION_RE='^([0-9]+\.[0-9]+\.[0-9]+)-lattice\.([0-9]+)$'
if [[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+-intercom\.[0-9]+$ ]]; then
    echo "Versions read lattice since 1.12.36-lattice.21: tools/release.sh ${VERSION/-intercom./-lattice.}" >&2
    echo "publishes it, and v$VERSION as its bridge for the installs up to 1.12.36-intercom.20." >&2
    exit 2
fi
if [[ ! "$VERSION" =~ $VERSION_RE ]] || ((10#${BASH_REMATCH[2]} < 1)); then
    echo "Usage: tools/release.sh <version> [--ci | --skip-build | --no-publish] [--no-bridge]   (e.g. 1.12.36-lattice.21)" >&2
    exit 2
fi
if ((CI && (SKIP_BUILD || !PUBLISH))); then
    echo "--ci goes with neither --skip-build nor --no-publish" >&2
    exit 2
fi

ROOT="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
cd "$ROOT"
TAG="v$VERSION"
FORK_TAG="lattice-v$VERSION"
DESKTOP="$ROOT/element-web/apps/desktop"
OUT="$ROOT/release/$VERSION"
FORKS=(element-web element-call)
# The same release under the old label, for the installs up to 1.12.36-intercom.20
BRIDGE=""
if ((BRIDGE_WANTED)); then
    BRIDGE="${VERSION/-lattice./-intercom.}"
    BRIDGE_TAG="v$BRIDGE"
    BRIDGE_OUT="$OUT/bridge-$BRIDGE"
fi

step() { printf '\n==> %s\n' "$*"; }
die() { echo "release.sh: $*" >&2; exit 1; }

# What orders two versions or tags of either label: the Element Web version, then the revision
# (the label only tells a release from its bridge, which have the same revision)
rank() { sed -E 's/^v//; s/-(intercom|lattice)\./ /' <<<"$1"; }

# Whether release $1 is newer than release $2, by rank
newer() { [[ "$(rank "$1")" != "$(rank "$2")" && "$(printf '%s\n' "$(rank "$1")" "$(rank "$2")" | sort -V | tail -n 1)" == "$(rank "$1")" ]]; }

# The remote of a fork that the intercom branch is pushed to
fork_remote() {
    if git -C "$1" remote | grep -qx intercom; then echo intercom; else echo origin; fi
}

# The section of CHANGELOG.md for this version, without its heading
notes() {
    awk -v v="$VERSION" '
        /^## / { if (found) exit; if ($2 == v) { found = 1; next } }
        found { print }
    ' CHANGELOG.md | sed -e '/./,$!d'
}

step "Checks"
TOOLS=(git node)
((CI)) || TOOLS+=(pnpm sha256sum)
for tool in "${TOOLS[@]}"; do
    command -v "$tool" >/dev/null || die "$tool is not on the PATH"
done
[[ -n "$(notes)" ]] || die "CHANGELOG.md has no section '## $VERSION'"
BASE="$(node -p "require('$DESKTOP/package.json').version")"
[[ "$VERSION" == "$BASE"-lattice.* ]] || die "version $VERSION does not match Element Web $BASE"
if ((PUBLISH)); then
    command -v gh >/dev/null || die "gh is not on the PATH"
    gh auth status >/dev/null 2>&1 || die "gh is not logged in"
    [[ "$(git symbolic-ref --short HEAD)" == "main" ]] || die "not on the main branch"
    [[ -z "$(git status --porcelain --untracked-files=no --ignore-submodules=all)" ]] ||
        die "this repository has uncommitted changes"
    for fork in "${FORKS[@]}"; do
        [[ "$(git -C "$fork" symbolic-ref --short HEAD)" == "intercom" ]] ||
            die "$fork is not on the intercom branch"
        [[ -z "$(git -C "$fork" status --porcelain)" ]] || die "$fork has uncommitted changes"
    done
    if git rev-parse -q --verify "refs/tags/$TAG" >/dev/null; then die "tag $TAG exists already"; fi
    if [[ -n "$BRIDGE" ]] && git rev-parse -q --verify "refs/tags/$BRIDGE_TAG" >/dev/null; then
        die "tag $BRIDGE_TAG exists already: the bridge of $VERSION must be a tag of its own"
    fi
    # The installs compare the Element Web version and the revision: a release that is not above
    # every one before it, of either label, would never be offered
    NEWEST="$(git tag --list 'v[0-9]*' | grep -E '^v[0-9]+\.[0-9]+\.[0-9]+-(intercom|lattice)\.[0-9]+$' |
        while read -r tag; do printf '%s %s\n' "$(rank "$tag")" "$tag"; done | sort -V | tail -n 1 | cut -d' ' -f3 || true)"
    if [[ -n "$NEWEST" ]] && ! newer "$VERSION" "$NEWEST"; then
        die "$VERSION is not newer than the release $NEWEST: its revision must be above that one's"
    fi
    REPO="${INTERCOM_REPO:-$(git remote get-url origin | sed -E 's#^(https://github\.com/|git@github\.com:)##; s#\.git$##')}"
    [[ "$REPO" == */* ]] || die "cannot tell the GitHub repository; set INTERCOM_REPO=owner/name"
fi

# The public repository is part of a release (docs/RELEASING.md): a release that changes what a
# user sees changes these two files as well. Not an error: some releases change neither.
PREVIOUS="$(git tag --list 'v[0-9]*' --sort=-v:refname | grep -vxF -e "$TAG" -e "v${BRIDGE:-$VERSION}" | head -n 1 || true)"
if [[ -n "$PREVIOUS" ]]; then
    STALE=()
    for doc in README.md docs/CHANGES-FROM-ELEMENT.md; do
        if git diff --quiet "$PREVIOUS" HEAD -- "$doc"; then STALE+=("$doc"); fi
    done
    if ((${#STALE[@]})); then
        {
            echo "release.sh: warning: not changed since $PREVIOUS: ${STALE[*]}"
            echo "  If this release changes what a user sees, check before going on (docs/RELEASING.md):"
            echo "    - README.md: the highlights and the comparison table"
            echo "    - docs/CHANGES-FROM-ELEMENT.md: a row for each change, with its version under \"Since\""
            echo "    - docs/UPDATES.md, docs/ANDROID.md, docs/DESIGN.md, docs/DIAGNOSTICS.md: where affected"
            echo "    - docs/images/: screenshots of what looks different, with made-up data"
            echo "    - after the push: the links and pictures of the notes and the documents answer 200"
        } >&2
    fi
fi

export NODE_OPTIONS="${NODE_OPTIONS:---max-old-space-size=6144}"
# Written into the app's package.json: what the built app compares with the releases on GitHub
# when it looks for an update. A build without it never updates itself.
export INTERCOM_VERSION="$VERSION"

if ((CI)); then
    [[ -f .github/workflows/release.yml ]] || die "the release workflow is missing"
elif ((!SKIP_BUILD)); then
    command -v wine >/dev/null || die "wine is not on the PATH (needed for the Windows installer)"

    step "Element Call (embedded)"
    (cd element-call && scripts/build-intercom-embedded.sh)

    step "Web app and Linux app"
    # dist-release, so that a copy running from dist/ or dist-next/ is left alone
    rm -rf "$DESKTOP/dist-release"
    INTERCOM_DIST_DIR=dist-release "$DESKTOP/intercom/build.sh"

    step "Windows installer"
    rm -rf "$DESKTOP/dist-win"
    env -u DISPLAY -u WAYLAND_DISPLAY \
        WINEPREFIX="${INTERCOM_WINEPREFIX:-$HOME/.cache/electron-builder/intercom-wine-prefix}" \
        INTERCOM_TARGET=win INTERCOM_DIST_DIR=dist-win \
        "$DESKTOP/intercom/build.sh" --skip-web
fi

if ((!CI)); then
    step "Assets"
    LINUX_SRC="$DESKTOP/dist-release/intercom-$BASE.tar.gz"
    WIN_SRC="$DESKTOP/dist-win/Lattice-Setup-x64.exe"
    [[ -f "$LINUX_SRC" ]] || die "missing $LINUX_SRC"
    [[ -f "$WIN_SRC" ]] || die "missing $WIN_SRC"
    rm -rf "$OUT"
    mkdir -p "$OUT"
    LINUX_ASSET="Lattice-$VERSION-linux-x64.tar.gz"
    WIN_ASSET="Lattice-Setup-$VERSION-x64.exe"
    cp "$LINUX_SRC" "$OUT/$LINUX_ASSET"
    cp "$WIN_SRC" "$OUT/$WIN_ASSET"
    ASSETS=("$LINUX_ASSET" "$WIN_ASSET")
    (cd "$OUT" && sha256sum "${ASSETS[@]}" >SHA256SUMS)
    cat "$OUT/SHA256SUMS"
    ls -l "$OUT"

    # The bridge: the same two files under the names an install up to 1.12.36-intercom.20 asks
    # the release v$BRIDGE for (hard links: no second copy on the disk)
    if [[ -n "$BRIDGE" ]]; then
        mkdir -p "$BRIDGE_OUT"
        BRIDGE_ASSETS=("Lattice-$BRIDGE-linux-x64.tar.gz" "Lattice-Setup-$BRIDGE-x64.exe")
        ln "$OUT/$LINUX_ASSET" "$BRIDGE_OUT/${BRIDGE_ASSETS[0]}"
        ln "$OUT/$WIN_ASSET" "$BRIDGE_OUT/${BRIDGE_ASSETS[1]}"
        (cd "$BRIDGE_OUT" && sha256sum "${BRIDGE_ASSETS[@]}" >SHA256SUMS)
        cat "$BRIDGE_OUT/SHA256SUMS"
    fi

    if ((!PUBLISH)); then
        echo
        echo "Assets are in $OUT. Nothing was committed, tagged or pushed (--no-publish)."
        exit 0
    fi
fi

step "Submodule pointers"
# Only the two pointers, whatever else is staged
if ! git diff --quiet HEAD -- "${FORKS[@]}"; then
    git commit -m "Release $VERSION" -- "${FORKS[@]}"
fi

step "Tags"
for fork in "${FORKS[@]}"; do
    git -C "$fork" tag -a "$FORK_TAG" -m "Lattice $VERSION"
done
git tag -a "$TAG" -m "Lattice $VERSION"
TAGS=("refs/tags/$TAG")
if [[ -n "$BRIDGE" ]]; then
    git tag -a "$BRIDGE_TAG" "$TAG^{commit}" -m "Lattice $VERSION, for the installs up to 1.12.36-intercom.20"
    TAGS+=("refs/tags/$BRIDGE_TAG")
fi

step "Push"
for fork in "${FORKS[@]}"; do
    remote="$(fork_remote "$fork")"
    git -C "$fork" push "$remote" intercom "refs/tags/$FORK_TAG"
done
git push origin main "${TAGS[@]}"

if ((CI)); then
    echo
    echo "Pushed $TAG${BRIDGE:+ and its bridge $BRIDGE_TAG}. The release workflow builds and publishes it; follow it with"
    echo "  gh run watch --repo $REPO"
    echo "  https://github.com/$REPO/actions/workflows/release.yml"
    exit 0
fi

step "GitHub release"
# Files that are on the release already (put there by other means) are kept: every file is
# uploaded on its own, and SHA256SUMS is written anew from all the files of the release.
notes >"$OUT/notes.md"
# A new release stays a draft until its files and SHA256SUMS are on it: the apps that are out
# there look for a release with this platform's file and its checksum, and a release without
# them would be offered as one to fetch by hand.
DRAFT=0
if gh release view "$TAG" --repo "$REPO" >/dev/null 2>&1; then
    gh release edit "$TAG" --repo "$REPO" --title "[Desktop] Lattice $VERSION · Linux & Windows" --notes-file "$OUT/notes.md"
else
    gh release create "$TAG" --repo "$REPO" --verify-tag --draft \
        --title "[Desktop] Lattice $VERSION · Linux & Windows" --notes-file "$OUT/notes.md"
    DRAFT=1
fi
for asset in "${ASSETS[@]}"; do
    gh release upload "$TAG" --repo "$REPO" --clobber "$OUT/$asset"
done
ALL="$(mktemp -d)"
trap 'rm -rf "$ALL"' EXIT
gh release download "$TAG" --repo "$REPO" --dir "$ALL"
rm -f "$ALL/SHA256SUMS"
(cd "$ALL" && LC_ALL=C sha256sum -- * >"$OUT/SHA256SUMS")
(cd "$OUT" && sha256sum -c SHA256SUMS --ignore-missing)
gh release upload "$TAG" --repo "$REPO" --clobber "$OUT/SHA256SUMS"
if ((DRAFT)); then
    gh release edit "$TAG" --repo "$REPO" --draft=false --latest
fi
gh release view "$TAG" --repo "$REPO"

if [[ -n "$BRIDGE" ]]; then
    step "The bridge $BRIDGE_TAG"
    # After the release: an install that finds the bridge then finds the release in the same list,
    # and takes its notes for "What's new" once it is the release
    {
        echo "**This is Lattice $VERSION** under a tag that Lattice and InterCom up to 1.12.36-intercom.20 can read:"
        echo "they read versions labelled \`intercom\` alone, so they do not see \`$TAG\`. The files are those of"
        echo "[$TAG](https://github.com/$REPO/releases/tag/$TAG) under the names those versions ask for; installing"
        echo "one gives $VERSION, which then follows the ordinary releases. To install by hand, take $TAG."
        echo
        notes
    } >"$BRIDGE_OUT/notes.md"
    BRIDGE_TITLE="[Desktop] Lattice $VERSION · Linux & Windows (for 1.12.36-intercom.20 and older)"
    gh release create "$BRIDGE_TAG" --repo "$REPO" --verify-tag --draft --latest=false \
        --title "$BRIDGE_TITLE" --notes-file "$BRIDGE_OUT/notes.md"
    (cd "$BRIDGE_OUT" && sha256sum -c SHA256SUMS)
    for asset in "${BRIDGE_ASSETS[@]}" SHA256SUMS; do
        gh release upload "$BRIDGE_TAG" --repo "$REPO" --clobber "$BRIDGE_OUT/$asset"
    done
    gh release edit "$BRIDGE_TAG" --repo "$REPO" --draft=false --latest=false
    gh release view "$BRIDGE_TAG" --repo "$REPO"
fi
