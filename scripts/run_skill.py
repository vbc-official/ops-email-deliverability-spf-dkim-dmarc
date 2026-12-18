#!/usr/bin/env python3
"""Python runner and input validator for ops-email-deliverability-spf-dkim-dmarc."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "433",
  "slug": "ops-email-deliverability-spf-dkim-dmarc",
  "title": "Chuẩn hóa bản ghi SPF, DKIM, DMARC tránh email doanh nghiệp rơi vào Spam",
  "description": "Thiết lập và xác thực bộ ba tiêu chuẩn xác thực email SPF, DKIM, DMARC (kèm rDNS/PTR nếu tự vận hành SMTP) cho hệ thống email giao dịch (OTP, hóa đơn, thông báo) và email doanh nghiệp, đáp ứng yêu cầu chống giả mạo của Gmail và Yahoo.",
  "category": "Hạ tầng Cloud, VPS, DevOps & SecOps",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Tên miền gửi thư (Sending Domain)",
      "detail": "Tên miền chính hoặc subdomain riêng cho email giao dịch (ví dụ mail.example.com)."
    },
    {
      "field": "Danh sách dịch vụ được phép gửi mail",
      "detail": "Tất cả nhà cung cấp gửi email dưới tên miền (Google Workspace, AWS SES, Resend, CRM...)."
    },
    {
      "field": "Quyền quản trị DNS",
      "detail": "Quyền thêm/sửa bản ghi TXT, CNAME, MX trên Cloudflare hoặc nhà đăng ký tên miền."
    },
    {
      "field": "Email nhận báo cáo DMARC",
      "detail": "Hộp thư nội bộ (ví dụ dmarc-reports@example.com) để nhận báo cáo tổng hợp XML (rua)."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Kiểm kê toàn bộ nguồn gửi email và chuẩn hóa bản ghi SPF",
      "actions": [
        "Liệt kê tất cả máy chủ và dịch vụ được phép gửi mail cho tên miền; gộp thành DUY NHẤT một bản ghi TXT SPF ở gốc tên miền (hoặc subdomain gửi).",
        "Đảm bảo tổng số truy vấn DNS lồng nhau (DNS lookups) của SPF không vượt quá giới hạn 10 lần và kết thúc bằng ~all (SoftFail) khi thử nghiệm hoặc -all (Fail) khi ổn định."
      ]
    },
    {
      "stepTitle": "Cấu hình chữ ký số DKIM từ từng nhà cung cấp",
      "actions": [
        "Tạo cặp khóa DKIM (tối thiểu 2048-bit nếu nhà cung cấp hỗ trợ) trong bảng điều khiển Google Workspace, SES, Resend hoặc Postmark.",
        "Thêm bản ghi CNAME hoặc TXT tương ứng (selector._domainkey.example.com) vào DNS và bấm Verify để kích hoạt ký số mọi email gửi ra."
      ]
    },
    {
      "stepTitle": "Triển khai DMARC theo lộ trình tăng dần độ nghiêm ngặt",
      "actions": [
        "Giai đoạn 1 (Giám sát 2-4 tuần): tạo bản ghi _dmarc.example.com với v=DMARC1; p=none; rua=mailto:dmarc@example.com; để thu thập báo cáo và phát hiện nguồn gửi hợp lệ bị thiếu.",
        "Giai đoạn 2 & 3 (Siết chặt): sau khi tỷ lệ pass đạt gần 100%, nâng dần lên p=quarantine; pct=100; rồi p=reject; để chặn tuyệt đối email giả mạo."
      ]
    },
    {
      "stepTitle": "Tách subdomain email giao dịch và thiết lập rDNS (nếu dùng VPS)",
      "actions": [
        "Tách email marketing/thông báo sang subdomain riêng (ví dụ notify.example.com) để không ảnh hưởng uy tín tên miền chính.",
        "Nếu tự chạy SMTP trên VPS, thiết lập bản ghi PTR (Reverse DNS) khớp với hostname HELO/EHLO và kiểm tra IP không nằm trong danh sách đen (Blacklist)."
      ]
    },
    {
      "stepTitle": "Kiểm thử điểm uy tín và xác thực thực tế",
      "actions": [
        "Gửi email thử nghiệm tới công cụ kiểm tra (như mail-tester, MXToolbox hoặc hộp thư Gmail) để xem phần Show Original.",
        "Xác nhận cả 3 trạng thái SPF: PASS, DKIM: PASS và DMARC: PASS."
      ]
    }
  ],
  "rules": [
    "Quy tắc SPF đơn nhất: Một tên miền chỉ được phép có TỐI ĐA 1 bản ghi TXT bắt đầu bằng v=spf1; có 2 bản ghi sẽ làm SPF trả về lỗi PermError.",
    "Giới hạn SPF Lookup: Tổng số cơ chế include, a, mx, ptr, redirect trong SPF không được vượt quá 10.",
    "Nguyên tắc Căn chỉnh (Alignment) DMARC: Tên miền trong địa chỉ From: phải khớp (aligned) với tên miền của Return-Path (SPF) hoặc d= của DKIM."
  ],
  "pitfalls": [
    "Tạo nhiều bản ghi TXT v=spf1 khác nhau khi tích hợp thêm dịch vụ mới thay vì gộp chung vào một bản ghi.",
    "Đặt ngay DMARC p=reject từ ngày đầu tiên khi chưa kiểm kê hết các hệ thống gửi mail (CRM, kế toán, web cũ), làm mất email thật của công ty.",
    "Dùng trực tiếp IP VPS mới thuê để gửi email hàng loạt mà không qua dịch vụ SMTP chuyên dụng (SES/Resend/Postmark), dẫn đến bị chặn ngay lập tức."
  ],
  "checklist": [
    "Bản ghi TXT SPF duy nhất, hợp lệ (<= 10 DNS lookups).",
    "Các bản ghi DKIM đã xác minh (Verified) trên toàn bộ nền tảng gửi mail đang dùng.",
    "Bản ghi TXT _dmarc đã cấu hình đúng lộ trình kèm địa chỉ nhận báo cáo rua.",
    "Ảnh/log kết quả kiểm tra email thực tế đạt SPF PASS, DKIM PASS, DMARC PASS."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
