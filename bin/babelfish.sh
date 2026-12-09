#!/usr/bin/env bash
#==============================================================#
# File      :   babelfish.sh
# Desc      :   build babelfish source tarball + antlr source zip
# Ctime     :   2026-02-18
# Path      :   bin/babelfish.sh
#==============================================================#
set -euo pipefail

BIN_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC_DIR="$(cd "${BIN_DIR}/../src" && pwd)"

PG_VERSION="${1:-17.11}"
PG_MAJOR="${PG_VERSION%%.*}"
ANTLR_VERSION="${5:-4.13.2}"
CORE_REPO=https://github.com/babelfish-for-postgresql/postgresql_modified_for_babelfish
PG_DIR_PREFIX=postgresql_modified_for_babelfish
case "${PG_MAJOR}" in
  17) BBF_VERSION="${2:-5.7.0}"; PG_REF="${3:-e4a93f6015a5710084453512ed5780b78881d86b}"; EXT_REF="${4:-14534b01bf8966bdf7b9690b0acb23282a7d7de7}" ;;
  18) BBF_VERSION="${2:-6.2.0}"; PG_REF="${3:-6ba0d0624a1dff8f6573e07fdf011a985c8a340b}"; EXT_REF="${4:-308c87e95f2b5a2735ce674d34773ab19b2ccad5}" ;;
  19)
    BBF_VERSION="${2:-7.0.0~alpha1}"
    PG_REF=REL_19_0
    EXT_REF=a6e79da1b28c72e4801abbc9b58f946c10fcb6f9
    [[ "${PG_VERSION}/${BBF_VERSION}/${3:-${PG_REF}}/${4:-${EXT_REF}}" == "19.0/7.0.0~alpha1/${PG_REF}/${EXT_REF}" ]] || {
      echo "Babelfish PG19 alpha1 requires its pinned PostgreSQL and extension sources" >&2; exit 1;
    }
    CORE_REPO=https://github.com/postgres/postgres
    PG_DIR_PREFIX=postgresql
    ;;
  *) echo "unsupported PostgreSQL major: ${PG_MAJOR}" >&2; exit 1 ;;
esac
EXT_DIR_PREFIX=babelfish_extensions
PACKAGE_NAME="babelfish-${PG_MAJOR}-${PG_VERSION}-${BBF_VERSION}"
PG_TARBALL_URL="https://codeload.github.com/babelfish-for-postgresql/postgresql_modified_for_babelfish/tar.gz/${PG_REF}"
if [[ ${PG_MAJOR} == 19 ]]; then
  PG_TARBALL_URL="https://ftp.postgresql.org/pub/source/v${PG_VERSION}/postgresql-${PG_VERSION}.tar.gz"
fi
EXT_TARBALL_URL="https://codeload.github.com/babelfish-for-postgresql/babelfish_extensions/tar.gz/${EXT_REF}"
ANTLR_ZIP="antlr4-cpp-runtime-${ANTLR_VERSION}-source.zip"
ANTLR_URL="https://www.antlr.org/download/${ANTLR_ZIP}"

if command -v gtar >/dev/null 2>&1; then
  TAR_BIN="gtar"
else
  TAR_BIN="tar"
fi
if ! "${TAR_BIN}" --version | grep -q 'GNU tar'; then
  echo '[FAIL] GNU tar is required for source archives' >&2
  exit 1
fi
export COPYFILE_DISABLE=1
if [[ -e "${SRC_DIR}/${PACKAGE_NAME}.tar.gz" ]]; then
  echo "[FAIL] source archive already exists: ${SRC_DIR}/${PACKAGE_NAME}.tar.gz" >&2
  exit 1
fi

TMP_DIR="$(mktemp -d)"
cleanup() {
  rm -rf "${TMP_DIR}"
}
trap cleanup EXIT

echo "[INFO] source dir: ${SRC_DIR}"
echo "[INFO] pg ref: ${PG_REF}"
echo "[INFO] ext ref: ${EXT_REF}"
echo "[INFO] pg major: ${PG_MAJOR}"
echo "[INFO] pg version: ${PG_VERSION}"
echo "[INFO] babelfish version: ${BBF_VERSION}"
echo "[INFO] antlr version: ${ANTLR_VERSION}"
download_archive() {
  curl --proxy http://127.0.0.1:8888 --noproxy '' -fLsS --retry 3 --connect-timeout 30 -o "$2" "$1"
}

if [[ ${PG_MAJOR} == 19 && -s "${SRC_DIR}/postgresql-${PG_VERSION}.tar.gz" ]]; then
  cp "${SRC_DIR}/postgresql-${PG_VERSION}.tar.gz" "${TMP_DIR}/pg.tar.gz"
else
  download_archive "${PG_TARBALL_URL}" "${TMP_DIR}/pg.tar.gz"
fi
if [[ -n "${BABELFISH_EXT_GIT:-}" ]]; then
  git -C "${BABELFISH_EXT_GIT}" archive --prefix="${EXT_DIR_PREFIX}-${EXT_REF}/" --format=tar.gz "${EXT_REF}" > "${TMP_DIR}/ext.tar.gz"
else
  download_archive "${EXT_TARBALL_URL}" "${TMP_DIR}/ext.tar.gz"
fi
if [[ -f "${SRC_DIR}/${ANTLR_ZIP}" ]]; then
  cp "${SRC_DIR}/${ANTLR_ZIP}" "${TMP_DIR}/${ANTLR_ZIP}"
else
  download_archive "${ANTLR_URL}" "${TMP_DIR}/${ANTLR_ZIP}"
fi

${TAR_BIN} -xzf "${TMP_DIR}/pg.tar.gz" -C "${TMP_DIR}"
${TAR_BIN} -xzf "${TMP_DIR}/ext.tar.gz" -C "${TMP_DIR}"

PG_DIR="$(find "${TMP_DIR}" -maxdepth 1 -type d -name "${PG_DIR_PREFIX}-*" | head -n 1)"
EXT_DIR="$(find "${TMP_DIR}" -maxdepth 1 -type d -name "${EXT_DIR_PREFIX}-*" | head -n 1)"
if [[ -z "${PG_DIR}" || -z "${EXT_DIR}" ]]; then
  echo "[FAIL] cannot locate extracted upstream directories (${PG_REF}, ${EXT_REF})" >&2
  exit 1
fi

ACTUAL_PG_VERSION="$(sed -n 's/^AC_INIT(\[PostgreSQL\], \[\([^]]*\)\].*/\1/p' "${PG_DIR}/configure.ac")"
if [[ "${ACTUAL_PG_VERSION}" != "${PG_VERSION}" ]]; then
  echo "[FAIL] source PostgreSQL version ${ACTUAL_PG_VERSION} differs from requested ${PG_VERSION}" >&2
  exit 1
fi

PACKAGE_ROOT="${TMP_DIR}/${PACKAGE_NAME}"
mkdir -p "${PACKAGE_ROOT}/postgresql_modified_for_babelfish" \
         "${PACKAGE_ROOT}/babelfish_extensions" \
         "${PACKAGE_ROOT}/third_party"

cp -a "${PG_DIR}/." "${PACKAGE_ROOT}/postgresql_modified_for_babelfish/"
cp -a "${EXT_DIR}/." "${PACKAGE_ROOT}/babelfish_extensions/"
cp -f "${TMP_DIR}/${ANTLR_ZIP}" "${PACKAGE_ROOT}/third_party/${ANTLR_ZIP}"
if [[ -e "${SRC_DIR}/${ANTLR_ZIP}" ]]; then
  cmp "${TMP_DIR}/${ANTLR_ZIP}" "${SRC_DIR}/${ANTLR_ZIP}"
else
  cp "${TMP_DIR}/${ANTLR_ZIP}" "${SRC_DIR}/${ANTLR_ZIP}"
fi

for ext in babelfishpg_money babelfishpg_common babelfishpg_tsql babelfishpg_tds; do
  rm -rf "${PACKAGE_ROOT}/postgresql_modified_for_babelfish/contrib/${ext}"
done

if [[ ${PG_MAJOR} == 19 ]]; then
  git -C "${PACKAGE_ROOT}/postgresql_modified_for_babelfish" apply --whitespace=nowarn "${BIN_DIR}/babelfish/postgresql-19.0.patch"
  git -C "${PACKAGE_ROOT}/babelfish_extensions" apply "${BIN_DIR}/babelfish/extensions-pg19.0.patch"
fi

echo "[INFO] applying babelfish tsql build fix (antlr4 runtime include path)..."
perl -0pi -e 's/PG_CPPFLAGS \+= -I\$\(TSQLSRC\) -I\$\(PG_SRC\) -DFAULT_INJECTOR -Wfloat-conversion/PG_CPPFLAGS += -I\$(ANTLR4_RUNTIME_INCLUDE_DIR) -I\$(TSQLSRC) -I\$(PG_SRC) -DFAULT_INJECTOR -Wfloat-conversion/g' "${PACKAGE_ROOT}/babelfish_extensions/contrib/babelfishpg_tsql/Makefile"

echo "[INFO] applying babelfish tds build fix (exclude fault injection test source)..."
if ! grep -q 'fault_injection/fault_injection_tests.c' "${PACKAGE_ROOT}/babelfish_extensions/contrib/babelfishpg_tds/Makefile"; then
  cat >> "${PACKAGE_ROOT}/babelfish_extensions/contrib/babelfishpg_tds/Makefile" <<'EOS'

# Exclude fault injection test source; it fails with strict -Werror flags on PG17 builds.
tds_exclude_files += $(tds_top_dir)/src/backend/fault_injection/fault_injection_tests.c
EOS
fi

# Pin the alpha bundle to the timestamp of its upstream extension commit.
if [[ ${PG_MAJOR} == 19 ]]; then
  SOURCE_DATE_EPOCH=1795777870
fi
SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(date +%s)}"
BUILD_DATE_UTC="$(python3 -c 'import datetime, sys; print(datetime.datetime.fromtimestamp(int(sys.argv[1]), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))' "${SOURCE_DATE_EPOCH}")"
cat > "${PACKAGE_ROOT}/SOURCE_MANIFEST" <<EOS
name=babelfish-${PG_MAJOR}
pg_version=${PG_VERSION}
babelfish_version=${BBF_VERSION}
build_date_utc=${BUILD_DATE_UTC}
core_repo=${CORE_REPO}.git
core_ref=${PG_REF}
core_url=${PG_TARBALL_URL}
ext_repo=https://github.com/babelfish-for-postgresql/babelfish_extensions.git
ext_ref=${EXT_REF}
ext_url=${EXT_TARBALL_URL}
antlr_runtime_source=${ANTLR_ZIP}
EOS

if [[ ${PG_MAJOR} == 19 ]]; then
  (cd "${BIN_DIR}/babelfish" && shasum -a 256 postgresql-19.0.patch extensions-pg19.0.patch) >> "${PACKAGE_ROOT}/SOURCE_MANIFEST"
fi

echo "[INFO] patch verification:"
grep -n 'PG_CPPFLAGS += -I\$(ANTLR4_RUNTIME_INCLUDE_DIR)' "${PACKAGE_ROOT}/babelfish_extensions/contrib/babelfishpg_tsql/Makefile"
grep -n 'fault_injection/fault_injection_tests.c' "${PACKAGE_ROOT}/babelfish_extensions/contrib/babelfishpg_tds/Makefile"

${TAR_BIN} --sort=name --mtime="@${SOURCE_DATE_EPOCH}" --owner=0 --group=0 --numeric-owner --no-xattrs --no-acls --exclude='.git' --exclude='.DS_Store' --exclude='._*' \
  -czf "${TMP_DIR}/${PACKAGE_NAME}.tar.gz" -C "${TMP_DIR}" "${PACKAGE_NAME}"
cp -n "${TMP_DIR}/${PACKAGE_NAME}.tar.gz" "${SRC_DIR}/${PACKAGE_NAME}.tar.gz"

echo "[ OK ] created ${SRC_DIR}/${PACKAGE_NAME}.tar.gz"
echo "[ OK ] created ${SRC_DIR}/${ANTLR_ZIP}"
