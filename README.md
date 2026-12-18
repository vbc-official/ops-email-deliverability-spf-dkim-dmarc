# Chuẩn hóa bản ghi SPF, DKIM, DMARC tránh email doanh nghiệp rơi vào Spam

> **Nhóm chuyên môn:** Hạ tầng Cloud, VPS, DevOps & SecOps | **Kho độc lập:** `vbc-official/ops-email-deliverability-spf-dkim-dmarc` | **Giấy phép:** MIT

Thiết lập và xác thực bộ ba tiêu chuẩn xác thực email SPF, DKIM, DMARC (kèm rDNS/PTR nếu tự vận hành SMTP) cho hệ thống email giao dịch (OTP, hóa đơn, thông báo) và email doanh nghiệp, đáp ứng yêu cầu chống giả mạo của Gmail và Yahoo.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Chuẩn hóa bản ghi SPF, DKIM, DMARC tránh email doanh nghiệp rơi vào Spam** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Email OTP, xác nhận đơn hàng hoặc email công ty gửi đi bị rơi vào mục Spam/Junk của Gmail, Outlook hoặc bị từ chối.
- Tích hợp nhà cung cấp gửi mail mới (AWS SES, Resend, Postmark, Mailgun, Google Workspace, Microsoft 365) vào tên miền.
- Cần bảo vệ tên miền không bị kẻ xấu giả mạo gửi email lừa đảo (Phishing/Spoofing) dưới danh nghĩa công ty.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `ops-email-deliverability-spf-dkim-dmarc` để thực hiện: Chuẩn hóa bản ghi SPF, DKIM, DMARC tránh email doanh nghiệp rơi vào Spam."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Chuẩn hóa bản ghi SPF, DKIM, DMARC tránh email doanh nghiệp rơi vào Spam."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Chuẩn hóa bản ghi SPF, DKIM, DMARC tránh email doanh nghiệp rơi vào Spam."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- RFC 7208 (SPF), RFC 6376 (DKIM) và RFC 7489 (DMARC) - bộ chuẩn xác thực email quốc tế.
- Google & Yahoo Email Sender Guidelines (áp dụng từ 2024): bắt buộc SPF + DKIM + DMARC và tỷ lệ spam < 0.3%.
- Nghị định 91/2020/NĐ-CP về chống tin nhắn rác, thư điện tử rác, cuộc gọi rác tại Việt Nam.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Tên miền gửi thư (Sending Domain)** | Tên miền chính hoặc subdomain riêng cho email giao dịch (ví dụ mail.example.com). |
| **Danh sách dịch vụ được phép gửi mail** | Tất cả nhà cung cấp gửi email dưới tên miền (Google Workspace, AWS SES, Resend, CRM...). |
| **Quyền quản trị DNS** | Quyền thêm/sửa bản ghi TXT, CNAME, MX trên Cloudflare hoặc nhà đăng ký tên miền. |
| **Email nhận báo cáo DMARC** | Hộp thư nội bộ (ví dụ dmarc-reports@example.com) để nhận báo cáo tổng hợp XML (rua). |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Tên miền gửi thư (Sending Domain)": "<Tên miền chính hoặc subdomain riêng cho email gi>",
  "Danh sách dịch vụ được phép gửi mail": "<Tất cả nhà cung cấp gửi email dưới tên miền (Goo>",
  "Quyền quản trị DNS": "<Quyền thêm/sửa bản ghi TXT, CNAME, MX trên Cloud>",
  "Email nhận báo cáo DMARC": "<Hộp thư nội bộ (ví dụ dmarc-reports@example.com)>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Kiểm kê toàn bộ nguồn gửi email và chuẩn hóa bản ghi SPF
  - Liệt kê tất cả máy chủ và dịch vụ được phép gửi mail cho tên miền; gộp thành DUY NHẤT một bản ghi TXT SPF ở gốc tên miền (hoặc subdomain gửi).
  - Đảm bảo tổng số truy vấn DNS lồng nhau (DNS lookups) của SPF không vượt quá giới hạn 10 lần và kết thúc bằng ~all (SoftFail) khi thử nghiệm hoặc -all (Fail) khi ổn định.

### Bước 2: Cấu hình chữ ký số DKIM từ từng nhà cung cấp
  - Tạo cặp khóa DKIM (tối thiểu 2048-bit nếu nhà cung cấp hỗ trợ) trong bảng điều khiển Google Workspace, SES, Resend hoặc Postmark.
  - Thêm bản ghi CNAME hoặc TXT tương ứng (selector._domainkey.example.com) vào DNS và bấm Verify để kích hoạt ký số mọi email gửi ra.

### Bước 3: Triển khai DMARC theo lộ trình tăng dần độ nghiêm ngặt
  - Giai đoạn 1 (Giám sát 2-4 tuần): tạo bản ghi _dmarc.example.com với v=DMARC1; p=none; rua=mailto:dmarc@example.com; để thu thập báo cáo và phát hiện nguồn gửi hợp lệ bị thiếu.
  - Giai đoạn 2 & 3 (Siết chặt): sau khi tỷ lệ pass đạt gần 100%, nâng dần lên p=quarantine; pct=100; rồi p=reject; để chặn tuyệt đối email giả mạo.

### Bước 4: Tách subdomain email giao dịch và thiết lập rDNS (nếu dùng VPS)
  - Tách email marketing/thông báo sang subdomain riêng (ví dụ notify.example.com) để không ảnh hưởng uy tín tên miền chính.
  - Nếu tự chạy SMTP trên VPS, thiết lập bản ghi PTR (Reverse DNS) khớp với hostname HELO/EHLO và kiểm tra IP không nằm trong danh sách đen (Blacklist).

### Bước 5: Kiểm thử điểm uy tín và xác thực thực tế
  - Gửi email thử nghiệm tới công cụ kiểm tra (như mail-tester, MXToolbox hoặc hộp thư Gmail) để xem phần Show Original.
  - Xác nhận cả 3 trạng thái SPF: PASS, DKIM: PASS và DMARC: PASS.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Quy tắc SPF đơn nhất: Một tên miền chỉ được phép có TỐI ĐA 1 bản ghi TXT bắt đầu bằng v=spf1; có 2 bản ghi sẽ làm SPF trả về lỗi PermError.
- Giới hạn SPF Lookup: Tổng số cơ chế include, a, mx, ptr, redirect trong SPF không được vượt quá 10.
- Nguyên tắc Căn chỉnh (Alignment) DMARC: Tên miền trong địa chỉ From: phải khớp (aligned) với tên miền của Return-Path (SPF) hoặc d= của DKIM.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Tạo nhiều bản ghi TXT v=spf1 khác nhau khi tích hợp thêm dịch vụ mới thay vì gộp chung vào một bản ghi.
- [!] Đặt ngay DMARC p=reject từ ngày đầu tiên khi chưa kiểm kê hết các hệ thống gửi mail (CRM, kế toán, web cũ), làm mất email thật của công ty.
- [!] Dùng trực tiếp IP VPS mới thuê để gửi email hàng loạt mà không qua dịch vụ SMTP chuyên dụng (SES/Resend/Postmark), dẫn đến bị chặn ngay lập tức.

### Checklist đầu ra bắt buộc
- [ ] Bản ghi TXT SPF duy nhất, hợp lệ (<= 10 DNS lookups).
- [ ] Các bản ghi DKIM đã xác minh (Verified) trên toàn bộ nền tảng gửi mail đang dùng.
- [ ] Bản ghi TXT _dmarc đã cấu hình đúng lộ trình kèm địa chỉ nhận báo cáo rua.
- [ ] Ảnh/log kết quả kiểm tra email thực tế đạt SPF PASS, DKIM PASS, DMARC PASS.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/ops-email-deliverability-spf-dkim-dmarc.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\ops-email-deliverability-spf-dkim-dmarc` (Windows) hoặc `~/.gemini/config/plugins/ops-email-deliverability-spf-dkim-dmarc` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/ops-email-deliverability-spf-dkim-dmarc/` vào `.agents/skills/ops-email-deliverability-spf-dkim-dmarc` hoặc `.claude/skills/ops-email-deliverability-spf-dkim-dmarc`.

### Cấu trúc tệp trong Repository
```text
ops-email-deliverability-spf-dkim-dmarc/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/ops-email-deliverability-spf-dkim-dmarc/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
