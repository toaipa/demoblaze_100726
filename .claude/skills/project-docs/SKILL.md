---
name: project-docs
description: Tạo mới hoặc cập nhật domain knowledge cho project — từ Confluence, từ file/text, hoặc AI tự tạo từ câu hỏi. Quản lý cấu trúc <project>-domain/ cho các skill rf-*.
user-invocable: true
argument-hint: "<yêu cầu bất kỳ>"
disable-model-invocation: true
---

# Project Docs Agent

Khởi tạo domain knowledge cho project mới. Chạy **một lần duy nhất** khi bắt đầu project.

> **Ngôn ngữ giao tiếp:** Mọi text hiển thị cho user trong lúc làm việc — tiến trình, câu hỏi, cảnh báo, tóm tắt kết quả — viết bằng **tiếng Việt**. Giữ nguyên thuật ngữ kỹ thuật (Confluence, API, endpoint...) không dịch.

> **Commit message:** Chỉ commit khi user yêu cầu (đúng git safety protocol chung). Khi commit, viết message bằng **tiếng Việt** theo format `<type>: <mô tả ngắn gọn>` (feat/fix/refactor/docs/test) — giữ nguyên thuật ngữ kỹ thuật không dịch.

## Argument Parsing

Nhận **tên project** hoặc **ngôn ngữ tự nhiên** — không cần đúng format cố định.

```
/project-docs viettelmoney                              # structured
/project-docs tạo tài liệu cho project shopee          # ngôn ngữ tự nhiên
/project-docs                                           # trống → hỏi tên project
```

Parse `$ARGUMENTS`:
- **Trống** → hỏi: "Tên project là gì? (vd: viettelmoney, shopee, saucedemo)"
- **Có argument** → trích xuất `PROJECT_NAME` (lowercase, dùng làm tên folder); nếu không xác định được → hỏi như trên

---

## Step 0 — Kiểm tra domain folder đã tồn tại chưa

```python
import glob
existing = glob.glob('.claude/skills/*-domain/SKILL.md')
```

**Nếu đã có** → hỏi:

> Đã tìm thấy domain folder: `<path>`
>
> **1** — Cập nhật / bổ sung thêm tài liệu
> **2** — Tạo mới hoàn toàn (xoá và tạo lại)

- Chọn **1** → bỏ qua Step 1, vào Step 2 ngay (thêm tài liệu vào folder hiện có)
- Chọn **2** → xoá folder cũ, tạo lại từ đầu

**Nếu chưa có** → tạo folder và tiếp tục Step 1:

```bash
mkdir -p ".claude/skills/<PROJECT_NAME>-domain"
```

Tạo `.claude/skills/<PROJECT_NAME>-domain/.gitignore` chứa `global-data.md` để bảo vệ credentials.

---

## Step 1 — Chọn nguồn tài liệu

Hỏi user **một câu**:

> Khởi tạo domain knowledge cho **`<PROJECT_NAME>`** — bạn có tài liệu spec không?
>
> **1** — Có trên Confluence (truyền link, tôi tự fetch)
> **2** — Có file hoặc text (paste nội dung vào đây, hoặc cho đường dẫn file)
> **3** — Chưa có — để AI hỏi và tạo

- Chọn **1** → **Mode A: Confluence**
- Chọn **2** → **Mode B: File / Text**
- Chọn **3** → **Mode C: AI Generate**

---

## Mode A — Từ Confluence

### Step A1 — Thu thập credentials (nếu chưa có)

Đọc `DOMAIN_DIR/global-data.md` tìm section `## Confluence`.

**Nếu chưa có credentials** → hỏi một lần:

> **Confluence Setup** — cần thông tin để kết nối:
>
> 1. **Base URL** — vd: `http://10.254.136.35:8090`
> 2. **Personal Access Token** — Settings → Personal Access Tokens

Lưu vào `global-data.md`:
```markdown
## Confluence
- **Base URL:** `<base_url>`
- **Token:** `<token>`
```

Bảo vệ token:
```bash
grep -qxF 'global-data.md' ".claude/skills/<PROJECT_NAME>-domain/.gitignore" \
  || echo 'global-data.md' >> ".claude/skills/<PROJECT_NAME>-domain/.gitignore"
```

### Step A2 — Nhận link và fetch

Hỏi:
> Paste link Confluence (có thể nhiều link, mỗi link 1 dòng):

Với mỗi link → chạy fetch script:

```bash
python3 .claude/skills/project-docs/scripts/confluence_fetch.py \
  --base-url "<base_url>" --token "<token>" \
  --url "<url>"
```

Nếu kết quả `"is_index": true` → tự fetch tất cả trang con:
```bash
python3 .claude/skills/project-docs/scripts/confluence_fetch.py \
  --base-url "<base_url>" --token "<token>" \
  --page-ids <id1> <id2> ...
```

Với mỗi trang fetched → auto-classify và lưu (xem Step A3).

### Step A3 — Classify và lưu

Auto-classify dựa trên title + ancestors + content:

| Tín hiệu | Doc type | Lưu vào |
|---|---|---|
| "API", "endpoint", "REST", "Swagger" | `api-reference` | `DOMAIN_DIR/api-reference.md` |
| "tổng quan", "overview", "giới thiệu sản phẩm" | `product-overview` | `DOMAIN_DIR/product-overview.md` |
| "kiến trúc", "architecture" | `system-overview` | `DOMAIN_DIR/system-overview.md` |
| "nghiệp vụ", "luồng", "user story", "kịch bản" | `business-scenario` | `DOMAIN_DIR/<feature>/business-scenario.md` |
| "thiết kế kỹ thuật", "technical design", "DB schema" | `detail-design` | `DOMAIN_DIR/<feature>/detail-design.md` |

**Nếu ambiguous** → hỏi user classify. **Nếu rõ ràng** → lưu thẳng, thông báo:
> Auto-saved: `<path>` (classified as `<type>`)

Sau khi fetch hết → báo tổng kết và tiếp tục Step 3.

---

## Mode B — Từ file hoặc text

### Step B1 — Nhận nội dung

Hỏi:
> Paste nội dung tài liệu vào đây, hoặc cho đường dẫn file (`.md`, `.txt`, `.pdf`, `.docx`):

**Nếu là đường dẫn file:**
```python
import os
path = "<input>"
exists = os.path.isfile(path)
ext = os.path.splitext(path)[1].lower()
```

- `.md` / `.txt` → đọc trực tiếp
- `.pdf` → dùng `pdfminer` hoặc `pypdf2`:
  ```bash
  python3 -m pip install pypdf2 -q
  python3 -c "import PyPDF2; r=PyPDF2.PdfReader('<path>'); print('\n'.join(p.extract_text() for p in r.pages))"
  ```
- `.docx` → dùng `python-docx`:
  ```bash
  python3 -m pip install python-docx -q
  python3 -c "import docx; d=docx.Document('<path>'); print('\n'.join(p.text for p in d.paragraphs))"
  ```

**Nếu là text paste** → dùng trực tiếp.

### Step B2 — Classify và lưu

Phân tích nội dung → auto-classify → lưu vào đúng file trong `DOMAIN_DIR/`.

Nếu một đoạn text chứa nhiều loại (vd: vừa có tổng quan vừa có API list) → tách thành nhiều file.

Thông báo mỗi file đã lưu. Hỏi:
> Bạn có thêm tài liệu nào khác không? (paste tiếp, hoặc gõ **xong**)

Lặp lại đến khi user gõ "xong" → tiếp tục Step 3.

---

## Mode C — AI tự tạo

### Step C1 — Hỏi 5 câu trong 1 message

> **Tạo domain knowledge cho `<PROJECT_NAME>`**
>
> Trả lời những gì bạn biết — gõ **skip** để bỏ qua:
>
> 1. **Mô tả sản phẩm** — sản phẩm này làm gì, đối tượng người dùng là ai?
> 2. **Base URL** — URL của môi trường test (vd: `https://staging.example.com`)
> 3. **Xác thực** — cách login: username/password? OAuth? API key? Không cần auth?
>    - Nếu có login: endpoint login, field username, field password, field token trong response
> 4. **Tính năng chính** — liệt kê các module/feature chính của project (vd: login, products, cart, checkout)
> 5. **Thông tin bổ sung** — platform (web/android/ios/api), môi trường, bất kỳ context nào thêm

Chờ user trả lời.

### Step C2 — Tạo domain files

Từ câu trả lời → tạo các file:

**`DOMAIN_DIR/global-data.md`**:
```markdown
# Global Data — <PROJECT_NAME>

## Environment
- **Base URL:** `<base_url>`
- **Platform:** <web | android | ios | api>

## Authentication
- **Login endpoint:** `<ep_login>` (hoặc `none` nếu không cần)
- **Username field:** `<field>`
- **Password field:** `<field>`
- **Token field:** `<field>`

## Test Credentials
- **Username:** `<username>`
- **Password:** `<password>`
```

**`DOMAIN_DIR/product-overview.md`** (nếu user cung cấp mô tả):
```markdown
# Product Overview — <PROJECT_NAME>

<tóm tắt từ câu trả lời Q1>

## Tính năng chính
<list từ Q4>
```

**`DOMAIN_DIR/SKILL.md`** (router index):
```markdown
---
name: <PROJECT_NAME>-domain
description: Domain knowledge for <PROJECT_NAME>.
user-invocable: false
---

# <PROJECT_NAME> Domain Knowledge

## Global
- Environment & credentials → `global-data.md`
- Product overview → `product-overview.md` (nếu có)
- API reference → `api-reference.md` (nếu có)

## Features
<!-- Thêm vào đây khi import thêm tài liệu feature -->
```

---

## Step 3 — Báo kết quả và hướng dẫn bước tiếp

```
✅ Domain knowledge đã sẵn sàng cho project <PROJECT_NAME>

Files đã tạo:
  .claude/skills/<PROJECT_NAME>-domain/
    SKILL.md
    global-data.md          ← credentials & environment
    product-overview.md     ← (nếu có)
    api-reference.md        ← (nếu có)
    <feature>/
      business-scenario.md  ← (nếu có)
      detail-design.md      ← (nếu có)

Bước tiếp theo:
  /test-scenarios <feature>    ← tạo kịch bản kiểm thử
  /test-strategy <feature>       ← phân tích & chiến lược
  /rf-web <feature>              ← automate (hoặc /rf-api / /rf-android / /rf-ios)
```

---

## Rules

- **Không ghi đè global-data.md mà không xác nhận** — file này chứa credentials thật.
- **gitignore global-data.md ngay khi tạo** — không để token bị commit.
- **Auto-classify khi đủ tín hiệu** — chỉ hỏi user khi thực sự ambiguous.
- **Mode B hỗ trợ nhiều lần paste** — user có thể truyền từng tài liệu một cho đến khi gõ "xong".
- **Mode A có thể nhận nhiều link** — fetch và classify từng link, không giới hạn số lượng.
- **Tên domain folder = PROJECT_NAME + "-domain"** — phải khớp glob `*-domain` để rf-* skills tự tìm thấy.