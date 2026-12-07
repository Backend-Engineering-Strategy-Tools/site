#!/usr/bin/env bash
# Hardware probe for the touchscreen HUD boxes.
#
# Run from a Debian live system, as root, with a writable output location:
#   sudo bash hw-probe.sh /mnt
#
# Writes one text file per probe to <out>/hw/<vendor>-<product>/.
# Read-only on the probed machine: installs nothing, writes only to <out>.
# Serial numbers, UUIDs, asset tags and MAC addresses are masked before
# anything is written.

set -u

if [ "$(id -u)" -ne 0 ]; then
  echo "run as root: sudo bash $0 <output-dir>" >&2
  exit 1
fi

OUT_ROOT="${1:?usage: sudo bash $0 <output-dir>}"

redact() {
  sed -E \
    -e 's/((Serial Number|SerialNumber|[Ss]erial|UUID|Asset Tag|Uniq)[[:space:]]*[:=][[:space:]]*).+/\1REDACTED/' \
    -e 's/([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}/xx:xx:xx:xx:xx:xx/g'
}

dmi() {
  local v
  v="$(cat "/sys/class/dmi/id/$1" 2>/dev/null)"
  printf '%s' "$v"
}

is_placeholder() {
  case "$1" in
    ""|*"O.E.M."*|*"Default string"*|*"System Product Name"*|*"Not Specified"*|*"To Be Filled"*) return 0 ;;
    *) return 1 ;;
  esac
}

slug() {
  printf '%s' "$*" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | sed -E 's/^-+|-+$//g'
}

vendor="$(dmi sys_vendor)"
product="$(dmi product_name)"
if is_placeholder "$vendor"; then vendor="$(dmi board_vendor)"; fi
if is_placeholder "$product"; then product="$(dmi board_name)"; fi
name="$(slug "$vendor $product")"
[ -n "$name" ] || name="unknown"

dir="$OUT_ROOT/hw/$name"
if [ -e "$dir" ]; then
  n=2
  while [ -e "$dir-$n" ]; do n=$((n + 1)); done
  dir="$dir-$n"
fi
mkdir -p "$dir" || exit 1

# section <file> <title> <command...>
# Appends the command's output (stdout+stderr) to <file>, redacted.
section() {
  local file="$dir/$1" title="$2"
  shift 2
  {
    echo "### $title"
    echo "\$ $*"
    if command -v "$1" >/dev/null 2>&1; then
      "$@" 2>&1
    else
      echo "($1: not installed)"
    fi
    echo
  } | redact >>"$file"
}

# show <file> <title> <path...>
# Appends file contents with a header per path, redacted.
show() {
  local file="$dir/$1" title="$2"
  shift 2
  {
    echo "### $title"
    local p
    for p in "$@"; do
      [ -e "$p" ] || continue
      echo "--- $p"
      cat "$p" 2>&1
    done
    echo
  } | redact >>"$file"
}

echo "probing into $dir"

# meta
if [ -d /sys/firmware/efi ]; then
  boot_mode="UEFI $(cat /sys/firmware/efi/fw_platform_size 2>/dev/null)-bit"
else
  boot_mode="BIOS (legacy)"
fi
{
  echo "date:      $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "kernel:    $(uname -r)"
  echo "arch:      $(uname -m)"
  echo "boot mode: $boot_mode"
  echo "cmdline:   $(cat /proc/cmdline)"
  echo "dmi:       vendor='$(dmi sys_vendor)' product='$(dmi product_name)' version='$(dmi product_version)'"
  echo "board:     vendor='$(dmi board_vendor)' name='$(dmi board_name)' version='$(dmi board_version)'"
  echo "bios:      vendor='$(dmi bios_vendor)' version='$(dmi bios_version)' date='$(dmi bios_date)'"
} | redact >"$dir/meta.txt"

# cpu
section cpu.txt "lscpu" lscpu
{
  echo "### 64-bit capable (lm flag)"
  if grep -qw lm /proc/cpuinfo; then echo "yes"; else echo "no"; fi
  echo
} >>"$dir/cpu.txt"
show cpu.txt "/proc/cpuinfo" /proc/cpuinfo

# dmi
section dmi.txt "dmidecode bios/system/baseboard/chassis/processor/memory" \
  dmidecode -t bios -t system -t baseboard -t chassis -t processor -t memory

# pci
section lspci.txt "lspci -nnk" lspci -nnk

# usb
section lsusb.txt "lsusb" lsusb
section lsusb.txt "lsusb -t" lsusb -t

# input / touch
show input.txt "/proc/bus/input/devices" /proc/bus/input/devices
section input.txt "libinput list-devices" libinput list-devices
{
  echo "### i2c devices"
  for d in /sys/bus/i2c/devices/*; do
    [ -e "$d" ] || continue
    printf '%s: %s\n' "$(basename "$d")" "$(cat "$d/name" 2>/dev/null)"
  done
  echo
  echo "### hid devices"
  ls -1 /sys/bus/hid/devices/ 2>/dev/null
  echo
} | redact >>"$dir/input.txt"

# modules (raw lsmod output, usable as LSMOD= for make localmodconfig)
lsmod >"$dir/lsmod.txt" 2>&1

# display
{
  echo "### DRM connectors"
  for c in /sys/class/drm/card*-*; do
    [ -e "$c" ] || continue
    echo "--- $(basename "$c")"
    echo "status:  $(cat "$c/status" 2>/dev/null)"
    echo "enabled: $(cat "$c/enabled" 2>/dev/null)"
    echo "modes:"
    sed 's/^/  /' "$c/modes" 2>/dev/null
  done
  echo
  echo "### framebuffers"
  cat /proc/fb 2>/dev/null
  echo
} | redact >"$dir/drm.txt"

# storage
section storage.txt "lsblk" lsblk -o NAME,SIZE,TYPE,TRAN,ROTA,RM,MODEL

# kernel log
dmesg 2>&1 | redact >"$dir/dmesg.txt"
grep -i firmware "$dir/dmesg.txt" >"$dir/firmware-missing.txt"

sync
echo "done: $(ls "$dir" | wc -l) files in $dir"
