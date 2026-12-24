umask 077
export TART_NO_AUTO_PRUNE=1
source "$root/scripts/vm-cli.sh"

vm_version() {
  local plugin
  plugin=$(/usr/bin/plutil -extract version raw -expect string -o - "$root/plugin.json")
  echo "screen-reader-lab plugin $plugin"
}

parse_local_cli "$@"
action=$1
vm=lab-local
template=screen-reader-lab-local-template
worker=/usr/local/bin/screen-reader-lab

fail() {
  echo "screen-reader-lab local $action: $*" >&2
  exit 1
}

[[ "$(uname -sm)" = 'Darwin arm64' ]] || fail 'Use an Apple silicon Mac.'
command -v tart >/dev/null || fail 'Install Tart on this Mac and make it available on PATH.'
if [[ "$action" = mcp ]]; then
  exec tart exec -i "$vm" "$worker" stdio
fi

prepare_template() {
  if tart get "$template" >/dev/null 2>&1; then return; fi
  local archive="$root/guest/screen-reader-lab-guest-darwin-arm64.zip"
  if [[ ! -f "$archive" ]]; then
    fail "Build $template with bash packages/screen-reader-lab-runtime/tart/build.sh --local PATH/TO/screen-reader-lab-guest-darwin-arm64.zip in the Screen Reader Lab repository, then retry setup."
  fi
  /bin/bash "$root/tart/build.sh" --local "$archive"
}

start_guest() {
  local state logs pid deadline
  state=$(tart get "$vm" --format json | /usr/bin/plutil -extract State raw -o - -) ||
    fail "Run ./scripts/screen-reader-lab local setup to create $vm."
  logs="$HOME/Library/Logs/AccessLint"
  case "$state" in
    stopped)
      mkdir -p "$logs"
      nohup tart run --no-clipboard --no-audio "$vm" </dev/null >>"$logs/$vm.log" 2>&1 &
      pid=$!
      ;;
    running) ;;
    *) fail "Cannot start $vm in state $state." ;;
  esac
  deadline=$((SECONDS + 180))
  until [[ "$(tart exec "$vm" /usr/bin/stat -f %Su /dev/console 2>/dev/null)" = admin ]]; do
    if [[ -n "${pid:-}" ]] && ! kill -0 "$pid" 2>/dev/null; then
      fail "Tart stopped during startup. Check $logs/$vm.log."
    fi
    (( SECONDS < deadline )) || fail "Sign in to the admin desktop in $vm and retry."
    sleep 2
  done
}

require_local() {
  if ! tart exec -i "$vm" /bin/sh -s -- "$action" <<'GUEST'
set -eu
root="$HOME/Library/Application Support/AccessLint/ScreenReaderLab"
test "$(cat "$root/clone-mode")" = local
test ! -e "$root/enrollment.json" && test ! -L "$root/enrollment.json" || exit 1
case "$1" in
  setup|reset|stop)
    for path in "$root/desktop/desktop.lease" "$HOME/Library/Caches/com.accesslint.voiceover/desktop.lock"; do
      test ! -e "$path" && test ! -L "$path" || exit 1
    done
    ;;
esac
GUEST
  then
    fail "Check that $vm is running, unpaired and set up with --local. Wait for verified session cleanup before setup, reset or shutdown."
  fi
}

case "$action" in
  setup|reset)
    if [[ "$action" = reset ]] || ! tart get "$vm" >/dev/null 2>&1; then
      prepare_template
      if [[ "$action" = reset ]]; then
        start_guest
        require_local
        tart stop "$vm"
        backup="$vm-backup-$(date +%Y%m%d-%H%M%S)"
        tart rename "$vm" "$backup"
        echo "Saved the old VM as $backup."
      fi
      tart clone "$template" "$vm"
    fi
    start_guest
    require_local
    echo "Follow the VoiceOver prompts inside $vm. On an empty desktop, open a Finder window for the cursor check."
    exec tart exec "$vm" "$worker" authorize
    ;;
  start) start_guest ;;
  stop)
    require_local
    exec tart stop "$vm"
    ;;
  doctor)
    require_local
    exec tart exec "$vm" "$worker" verify
    ;;
  forward)
    require_local
    address=$(tart ip "$vm" --resolver=agent --wait=30)
    [[ "$address" =~ ^([0-9]{1,3}\.){3}[0-9]{1,3}$ ]] || fail "Could not get an IPv4 address for $vm."
    echo "Enable Remote Login in $vm and verify the SSH host key. Press Ctrl-C to stop forwarding." >&2
    exec /usr/bin/ssh -NT -F none -o ExitOnForwardFailure=yes -o ConnectTimeout=15 -o ServerAliveInterval=15 \
      -R "127.0.0.1:$2:localhost:$2" "admin@$address"
    ;;
esac
