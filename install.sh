#!/usr/bin/env bash
set -euo pipefail

THEME_NAME="midnight-frost-plush"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
THEME_SRC="${SCRIPT_DIR}/${THEME_NAME}"
GRUB_DEFAULT_FILE="/etc/default/grub"
GFXMODE="1920x1200,1920x1080,auto"
ACTION="install"

usage() {
  cat <<EOF
Usage: sudo $0 [OPTIONS]

Options:
  --gfxmode <MODE>   Set GRUB_GFXMODE (default: ${GFXMODE})
  --uninstall        Remove theme and revert GRUB_THEME in ${GRUB_DEFAULT_FILE}
  -h, --help         Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --gfxmode)
      GFXMODE="${2:-}"
      shift 2
      ;;
    --uninstall)
      ACTION="uninstall"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage
      exit 1
      ;;
  esac
done

if [[ "${EUID}" -ne 0 ]]; then
  echo "Error: Please run as root (e.g. sudo $0)." >&2
  exit 1
fi

# Detect GRUB directories (Fedora uses /boot/grub2, Debian/Ubuntu/Arch use /boot/grub)
if [[ -d /boot/grub2 ]]; then
  GRUB_DIR="/boot/grub2"
  MKCONFIG_BIN="grub2-mkconfig"
elif [[ -d /boot/grub ]]; then
  GRUB_DIR="/boot/grub"
  MKCONFIG_BIN="grub-mkconfig"
else
  echo "Error: Could not find /boot/grub2 or /boot/grub." >&2
  exit 1
fi

THEMES_DEST="${GRUB_DIR}/themes/${THEME_NAME}"
GRUB_CFG="${GRUB_DIR}/grub.cfg"

# Backup /etc/default/grub before making changes
if [[ -f "${GRUB_DEFAULT_FILE}" ]]; then
  BACKUP_FILE="${GRUB_DEFAULT_FILE}.bak.$(date +%Y%m%d-%H%M%S)"
  cp -a "${GRUB_DEFAULT_FILE}" "${BACKUP_FILE}"
  echo "Backed up ${GRUB_DEFAULT_FILE} -> ${BACKUP_FILE}"
fi

set_grub_var() {
  local key="$1"
  local val="$2"
  if grep -qE "^#?\s*${key}=" "${GRUB_DEFAULT_FILE}"; then
    sed -i -E "s|^#?\s*${key}=.*|${key}=${val}|" "${GRUB_DEFAULT_FILE}"
  else
    printf '\n%s=%s\n' "${key}" "${val}" >> "${GRUB_DEFAULT_FILE}"
  fi
}

rebuild_grub_cfg() {
  if command -v update-grub >/dev/null 2>&1 && [[ "${GRUB_DIR}" == "/boot/grub" ]]; then
    update-grub
  elif command -v "${MKCONFIG_BIN}" >/dev/null 2>&1; then
    "${MKCONFIG_BIN}" -o "${GRUB_CFG}"
  else
    echo "Warning: Neither update-grub nor ${MKCONFIG_BIN} found; please regenerate grub.cfg manually." >&2
  fi
}

if [[ "${ACTION}" == "uninstall" ]]; then
  rm -rf "${THEMES_DEST}"
  if [[ -f "${GRUB_DEFAULT_FILE}" ]]; then
    sed -i -E "s|^GRUB_THEME=.*|# GRUB_THEME removed by ${THEME_NAME} uninstaller|" "${GRUB_DEFAULT_FILE}"
  fi
  rebuild_grub_cfg
  echo "Uninstalled ${THEME_NAME}."
  exit 0
fi

if [[ ! -f "${THEME_SRC}/theme.txt" ]]; then
  echo "Error: Theme directory not found at ${THEME_SRC}" >&2
  exit 1
fi

echo "Installing ${THEME_NAME} to ${THEMES_DEST}..."
mkdir -p "${GRUB_DIR}/themes"
rm -rf "${THEMES_DEST}"
cp -a "${THEME_SRC}" "${THEMES_DEST}"
chown -R root:root "${THEMES_DEST}"
if command -v restorecon >/dev/null 2>&1; then
  restorecon -RF "${THEMES_DEST}" >/dev/null 2>&1 || true
fi

set_grub_var "GRUB_TERMINAL_OUTPUT" '"gfxterm"'
set_grub_var "GRUB_GFXMODE" "\"${GFXMODE}\""
set_grub_var "GRUB_THEME" "\"${THEMES_DEST}/theme.txt\""

echo "Regenerating ${GRUB_CFG}..."
rebuild_grub_cfg

echo "Done! Reboot to see '${THEME_NAME}' in GRUB."
