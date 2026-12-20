umask 077

version=0.6.5
sha256=4cdbf589b36b2b8da0a9876543d5d3b11b2e24442b4b16b773c3047f3bdabe38
source "$root/scripts/vm-cli.sh"

vm_version() {
  local plugin
  if ! plugin=$(/usr/bin/plutil -extract version raw -expect string -o - "$root/plugin.json" 2>/dev/null) || [[ -z "$plugin" ]]; then
    echo 'screen-reader-lab --version: Missing plugin version. Reinstall Screen Reader Lab.' >&2
    exit 1
  fi
  echo "screen-reader-lab plugin $plugin (ZIP $version)"
}

parse_local_cli "$@"
runtimes="$HOME/Library/Application Support/AccessLint/ScreenReaderLab/runtimes"
runtime="$runtimes/$sha256"

if [[ "$(uname -sm)" != "Darwin arm64" ]]; then
  echo 'Screen Reader Lab requires an Apple silicon Mac.' >&2
  exit 1
fi

check_runtime() {
  local path=$1
  if [[ -L "$path" || ! -x "$path/scripts/screen-reader-lab" || ! -x "$path/runtime/bun" ||
        ! -x "$path/runtime/tart.app/Contents/MacOS/tart" || ! -f "$path/host/local.sh" ||
        ! -f "$path/host/tart-mcp.cjs" ]]; then
    echo "Incomplete Screen Reader Lab runtime. Move \"$runtime\" aside and retry." >&2
    exit 1
  fi
}

install_runtime() (
  mkdir -p "$runtimes"
  lock="$runtimes/$sha256.lock"
  deadline=$((SECONDS + 120))
  until /usr/bin/shlock -p "$$" -f "$lock"; do
    if [[ -e "$runtime" || -L "$runtime" ]]; then exit 0; fi
    if (( SECONDS >= deadline )); then
      echo 'Timed out waiting for the Screen Reader Lab download. Retry setup.' >&2
      exit 1
    fi
    sleep 0.1
  done
  trap 'rm -f "$lock"' EXIT
  if [[ -e "$runtime" || -L "$runtime" ]]; then exit 0; fi
  staging=$(mktemp -d "$runtimes/.download.XXXXXXXX")
  trap 'rm -rf "$staging"; rm -f "$lock"' EXIT
  cd "$staging"
  echo "Downloading Screen Reader Lab $version (64 MB)…" >&2
  curl -q --proto '=https' --proto-redir '=https' -fsSL --retry 2 \
    "https://github.com/AccessLint/skills/releases/download/screen-reader-lab-v$version/screen-reader-lab-$version.zip" \
    -o runtime.zip || {
    echo "screen-reader-lab local $1: Download failed. Check your connection and retry." >&2
    exit 1
  }
  printf '%s  runtime.zip\n' "$sha256" | shasum -a 256 --status -c - || {
    echo 'Screen Reader Lab failed checksum verification. Retry the download.' >&2
    exit 1
  }
  unset UNZIP UNZIPOPT
  unzip -q runtime.zip -d "$sha256" || {
    echo "screen-reader-lab local $1: Extraction failed. Check available disk space and retry." >&2
    exit 1
  }
  check_runtime "$sha256"
  mv -n "$sha256" "$runtime"
)

if [[ ! -e "$runtime" && ! -L "$runtime" ]]; then
  install_runtime "$1"
fi
check_runtime "$runtime"
exec "$runtime/scripts/screen-reader-lab" local "$@"
