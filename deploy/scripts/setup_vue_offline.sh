#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

PORTAL_VENDOR_DIR="${REPO_ROOT}/services/portal_service/static/vendor/vue"
CMDB_VENDOR_DIR="${REPO_ROOT}/services/cmdb_service/static/vendor/vue"
GRAPH_AGENTS_VENDOR_DIR="${REPO_ROOT}/services/graph_agents_service/static/vendor/vue"
LOCAL_BIN_DIR="${REPO_ROOT}/.local/bin"
VUE_TARGET_NAME="vue.global.prod.js"

usage() {
    cat <<'EOF'
Usage:
  ./deploy/scripts/setup_vue_offline.sh --vue-js /path/to/vue.global.prod.js
  ./deploy/scripts/setup_vue_offline.sh --vue-tar /path/to/vue-runtime-package.tar.gz

What this script does:
  1. Validates Ubuntu runtime prerequisites.
  2. Creates local static directories for the portal, cmdb, and graph_agents services.
  3. Copies an offline Vue runtime bundle into all active services.
  4. Writes an environment helper file for local uvicorn commands.

Expected offline assets:
  --vue-js   A pre-downloaded Vue runtime file named vue.global.prod.js
  --vue-tar  A tar.gz that contains vue.global.prod.js somewhere inside

Notes:
  - This script does not download anything from the internet.
  - Run it on the build host or workspace before docker build.
EOF
}

log() {
    printf '[setup-vue-offline] %s\n' "$1"
}

fail() {
    printf '[setup-vue-offline] ERROR: %s\n' "$1" >&2
    exit 1
}

require_command() {
    local command_name="$1"
    command -v "${command_name}" >/dev/null 2>&1 || fail "Missing required command: ${command_name}"
}

VUE_JS_SOURCE=""
VUE_TAR_SOURCE=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --vue-js)
            [[ $# -ge 2 ]] || fail "--vue-js requires a file path"
            VUE_JS_SOURCE="$2"
            shift 2
            ;;
        --vue-tar)
            [[ $# -ge 2 ]] || fail "--vue-tar requires a file path"
            VUE_TAR_SOURCE="$2"
            shift 2
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            fail "Unknown argument: $1"
            ;;
    esac
done

[[ -n "${VUE_JS_SOURCE}" || -n "${VUE_TAR_SOURCE}" ]] || {
    usage
    fail "You must provide either --vue-js or --vue-tar"
}

if [[ -n "${VUE_JS_SOURCE}" && -n "${VUE_TAR_SOURCE}" ]]; then
    fail "Use only one of --vue-js or --vue-tar"
fi

require_command uname
require_command mkdir
require_command cp
require_command tar
require_command find
require_command python3

if [[ "$(uname -s)" != "Linux" ]]; then
    fail "This script is intended for Linux hosts"
fi

if [[ -f /etc/os-release ]]; then
    # shellcheck disable=SC1091
    source /etc/os-release
    log "Detected OS: ${PRETTY_NAME:-unknown}"
fi

mkdir -p "${PORTAL_VENDOR_DIR}" "${CMDB_VENDOR_DIR}" "${GRAPH_AGENTS_VENDOR_DIR}" "${LOCAL_BIN_DIR}"

TMP_DIR="$(mktemp -d)"
cleanup() {
    rm -rf "${TMP_DIR}"
}
trap cleanup EXIT

VUE_SOURCE_FILE=""

if [[ -n "${VUE_JS_SOURCE}" ]]; then
    [[ -f "${VUE_JS_SOURCE}" ]] || fail "Vue JS file not found: ${VUE_JS_SOURCE}"
    VUE_SOURCE_FILE="${VUE_JS_SOURCE}"
fi

if [[ -n "${VUE_TAR_SOURCE}" ]]; then
    [[ -f "${VUE_TAR_SOURCE}" ]] || fail "Vue tarball not found: ${VUE_TAR_SOURCE}"
    tar -xzf "${VUE_TAR_SOURCE}" -C "${TMP_DIR}"
    VUE_SOURCE_FILE="$(find "${TMP_DIR}" -type f -name "${VUE_TARGET_NAME}" | head -n 1)"
    [[ -n "${VUE_SOURCE_FILE}" ]] || fail "Could not find ${VUE_TARGET_NAME} inside tarball"
fi

[[ -f "${VUE_SOURCE_FILE}" ]] || fail "Resolved Vue runtime file is missing"

cp "${VUE_SOURCE_FILE}" "${PORTAL_VENDOR_DIR}/${VUE_TARGET_NAME}"
cp "${VUE_SOURCE_FILE}" "${CMDB_VENDOR_DIR}/${VUE_TARGET_NAME}"
cp "${VUE_SOURCE_FILE}" "${GRAPH_AGENTS_VENDOR_DIR}/${VUE_TARGET_NAME}"

cat > "${LOCAL_BIN_DIR}/webapp-env.sh" <<EOF
#!/usr/bin/env bash

export WEBAPP_ROOT="${REPO_ROOT}"
export PORTAL_VUE_RUNTIME="${PORTAL_VENDOR_DIR}/${VUE_TARGET_NAME}"
export CMDB_VUE_RUNTIME="${CMDB_VENDOR_DIR}/${VUE_TARGET_NAME}"
export GRAPH_AGENTS_VUE_RUNTIME="${GRAPH_AGENTS_VENDOR_DIR}/${VUE_TARGET_NAME}"
EOF
chmod +x "${LOCAL_BIN_DIR}/webapp-env.sh"

log "Vue runtime copied to:"
log "  ${PORTAL_VENDOR_DIR}/${VUE_TARGET_NAME}"
log "  ${CMDB_VENDOR_DIR}/${VUE_TARGET_NAME}"
log "  ${GRAPH_AGENTS_VENDOR_DIR}/${VUE_TARGET_NAME}"
log "Environment helper written to ${LOCAL_BIN_DIR}/webapp-env.sh"
log "Offline Vue setup completed successfully"
