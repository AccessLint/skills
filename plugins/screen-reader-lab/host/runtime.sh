runtime_cache="$HOME/Library/Application Support/AccessLint/ScreenReaderLab/runtimes"
guest_zip=guest/screen-reader-lab-guest-darwin-arm64.zip

install_component() (
  local name=$1 version=$2 digest=$3 destination=$4
  local deadline=$((SECONDS + 120)) url
  lock="$destination.lock"
  mkdir -p "$runtime_cache"
  until shlock -p "$$" -f "$lock"; do
    if [[ -d "$destination" ]]; then exit 0; fi
    (( SECONDS < deadline )) || fail "Timed out waiting for the $name download."
    sleep 0.1
  done
  trap 'rm -f "$lock"' EXIT
  if [[ -e "$destination" || -L "$destination" ]]; then exit 0; fi
  staging=$(mktemp -d "$runtime_cache/.download.XXXXXXXX")
  trap 'rm -rf "$staging"; rm -f "$lock"' EXIT
  case "$name" in
    tart) url="https://github.com/openai/tart/releases/download/$version/tart.tar.gz" ;;
    template) url="https://github.com/AccessLint/skills/releases/download/screen-reader-lab-v$version/screen-reader-lab-$version.zip" ;;
  esac
  echo "Downloading Screen Reader Lab $name tools ($version)…" >&2
  curl -q --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$url" -o "$staging/archive" ||
    fail "Could not download $name. Check your connection and retry."
  printf '%s  %s\n' "$digest" "$staging/archive" | shasum -a 256 --status -c - ||
    fail "Checksum verification failed for $name. Retry the download."
  mkdir "$staging/files"
  case "$name" in
    tart)
      tar -xf "$staging/archive" -C "$staging/files" tart.app LICENSE
      codesign --verify --strict --deep "$staging/files/tart.app" || fail 'Tart signature verification failed.'
      ;;
    template)
      tar -xf "$staging/archive" -C "$staging/files" "$guest_zip" "$guest_zip.sha256" \
        tart/build.sh tart/install.sh tart/screen-reader-lab deploy/runtime-dependencies.json \
        deploy/start-voiceover.sh deploy/voiceover-preferences.sh
      ;;
  esac
  mv -n "$staging/files" "$destination"
)

component_directory() {
  set -e
  local name=$1 version digest destination
  version=$(plutil -extract "$name.version" raw -expect string -o - "$root/host/runtime.json")
  digest=$(plutil -extract "$name.archiveSha256" raw -expect string -o - "$root/host/runtime.json")
  [[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ && "$digest" =~ ^[a-f0-9]{64}$ ]] ||
    fail "Invalid $name version or checksum. Reinstall the plugin."
  destination="$runtime_cache/$digest"
  if [[ ! -e "$destination" && ! -L "$destination" ]]; then
    install_component "$name" "$version" "$digest" "$destination"
  fi
  [[ -d "$destination" && ! -L "$destination" ]] || fail "Invalid $name cache at $destination."
  printf '%s\n' "$destination"
}

use_bundled_tart() {
  local runtime="$root/runtime" bin
  if [[ ! -e "$runtime" && ! -e "$root/release.json" ]]; then
    runtime=$(component_directory tart)
  fi
  bin="$runtime/tart.app/Contents/MacOS"
  [[ -f "$bin/tart" && -x "$bin/tart" && ! -L "$bin/tart" ]] ||
    fail "Incomplete Tart bundle at $runtime. Reinstall the plugin or move the incomplete cache aside."
  export PATH="$bin:$PATH"
}

build_local_template() {
  local files=$root
  if [[ ! -e "$root/$guest_zip" && ! -e "$root/release.json" ]]; then
    files=$(component_directory template)
  fi
  [[ -f "$files/tart/build.sh" && -f "$files/$guest_zip" && -f "$files/$guest_zip.sha256" ]] ||
    fail "Incomplete local template tools at $files."
  /bin/bash "$files/tart/build.sh" --local "$files/$guest_zip"
}
