#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function renderFullPlaybook(payload) {
  const val = validateInput(payload || {});
  const out = [
    `# Playbook: [${SKILL_SPEC.id}] ${SKILL_SPEC.title}`,
    `Ready: ${val.ready} (${val.readinessPercent}%)`,
    "",
    "## Steps",
  ];
  SKILL_SPEC.workflowSteps.forEach((s, i) => {
    out.push(`${i + 1}. ${s.stepTitle}`);
    s.actions.forEach((a) => out.push(`   - ${a}`));
  });
  out.push("", "## Rules");
  SKILL_SPEC.rules.forEach((r) => out.push(`- ${r}`));
  return out.join("\n");
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
