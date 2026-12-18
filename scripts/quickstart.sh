#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="433"
SKILL_SLUG="ops-email-deliverability-spf-dkim-dmarc"
REPO_URL="https://github.com/vbc-official/ops-email-deliverability-spf-dkim-dmarc.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Tên miền gửi thư (Sending Domain)" "Tên miền chính hoặc subdomain riêng cho email giao dịch (ví dụ mail.example.com)."
  printf '  - %s: %s\n' "Danh sách dịch vụ được phép gửi mail" "Tất cả nhà cung cấp gửi email dưới tên miền (Google Workspace, AWS SES, Resend, CRM...)."
  printf '  - %s: %s\n' "Quyền quản trị DNS" "Quyền thêm/sửa bản ghi TXT, CNAME, MX trên Cloudflare hoặc nhà đăng ký tên miền."
  printf '  - %s: %s\n' "Email nhận báo cáo DMARC" "Hộp thư nội bộ (ví dụ dmarc-reports@example.com) để nhận báo cáo tổng hợp XML (rua)."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Bản ghi TXT SPF duy nhất, hợp lệ (<= 10 DNS lookups)."
  printf '%s\n' "2. [ ] Các bản ghi DKIM đã xác minh (Verified) trên toàn bộ nền tảng gửi mail đang dùng."
  printf '%s\n' "3. [ ] Bản ghi TXT _dmarc đã cấu hình đúng lộ trình kèm địa chỉ nhận báo cáo rua."
  printf '%s\n' "4. [ ] Ảnh/log kết quả kiểm tra email thực tế đạt SPF PASS, DKIM PASS, DMARC PASS."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
