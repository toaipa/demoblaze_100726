---
name: test-scenarios
description: Tạo mới hoặc cập nhật kịch bản kiểm thử cho một chức năng hoặc toàn bộ project — từ tài liệu domain knowledge, từ file Excel, hoặc chỉnh sửa file TC đã có.
user-invocable: true
argument-hint: "<yêu cầu bất kỳ>"
disable-model-invocation: true
---

# Test Scenarios Agent

Tạo mới hoặc cập nhật file kịch bản kiểm thử chuẩn TC-NNN markdown, sẵn sàng dùng với `/rf-web`, `/rf-android`, `/rf-ios`, `/rf-api`.

> **Ngôn ngữ giao tiếp:** Mọi text hiển thị cho user trong lúc làm việc — tiến trình, câu hỏi, cảnh báo, tóm tắt kết quả — viết bằng **tiếng Việt**. Giữ nguyên thuật ngữ kỹ thuật (TC, Excel, mapping...) không dịch.

> **Commit message:** Chỉ commit khi user yêu cầu (đúng git safety protocol chung). Khi commit, viết message bằng **tiếng Việt** theo format `<type>: <mô tả ngắn gọn>` (feat/fix/refactor/docs/test) — giữ nguyên thuật ngữ kỹ thuật không dịch.

## Argument Parsing

Nhận **structured argument** hoặc **ngôn ngữ tự nhiên** — không cần đúng format cố định.

```
/test-scenarios login                                  # structured — feature cụ thể
/test-scenarios viết kịch bản cho chức năng giỏ hàng  # ngôn ngữ tự nhiên
/test-scenarios thêm TC cho order                      # ngôn ngữ tự nhiên
/test-scenarios                                        # trống → toàn bộ project
```

Parse `$ARGUMENTS`:
- **Trống** → hỏi: "Bạn muốn tạo kịch bản cho chức năng nào? (hoặc mô tả yêu cầu)"
- **Có argument** → trích xuất tên chức năng (`SCOPE`) từ text; nếu mơ hồ → hỏi: "Chức năng nào?"

---

## Step 0 — Kiểm tra TC file đã tồn tại chưa

```python
import glob
hits = glob.glob(f'docs/test-cases/**/*.md', recursive=True)
matches = [p for p in hits if SCOPE.lower() in p.lower()] if SCOPE != 'project' else hits
```

**Nếu chưa có TC file** → hỏi user một câu:

> Chưa có kịch bản kiểm thử cho **`<SCOPE>`**. Tạo bằng cách nào?
>
> **1** — AI tự viết từ tài liệu (domain knowledge)
> **2** — Convert từ file Excel có sẵn

- Chọn **1** → **Mode A: AI Generate**
- Chọn **2** → **Mode B: Excel Import**

**Nếu đã có TC file** → hỏi user một câu:

> Đã có kịch bản kiểm thử tại `<path>` (**N TCs**). Bạn muốn làm gì?
>
> **1** — Thêm TC mới vào file hiện có
> **2** — Sửa / cập nhật TC đã có (chỉ định TC-NNN cần sửa)
> **3** — Xoá TC (chỉ định TC-NNN cần xoá)
> **4** — Tạo lại hoàn toàn (xoá và viết mới)

- Chọn **1** → **Mode A: AI Generate** (chỉ thêm, không đụng TC cũ)
- Chọn **2** → **Mode E: Edit TC**
- Chọn **3** → **Mode D: Delete TC**
- Chọn **4** → xoá file cũ, quay lại hỏi nguồn (Mode A hoặc B)

---

## Mode A — AI tự viết từ tài liệu

### Step A1 — Kiểm tra domain knowledge

```bash
python3 -c "import glob; hits=glob.glob('.claude/skills/*-domain/**/*.md', recursive=True); print('\n'.join(hits) or 'NONE')"
```

**Nếu có docs** → đọc tất cả file liên quan đến `<feature>` (hoặc toàn bộ nếu không có feature):
- `business-scenario.md` — user flows, màn hình, business rules
- `detail-design.md` — API contracts, DB schema, constraints kỹ thuật
- `global-data.md` — URL, môi trường
- `product-overview.md` — mô tả sản phẩm tổng quan
- `api-reference.md` — danh sách endpoints (API project)

**Nếu không có docs** → hỏi user:

> Chưa tìm thấy tài liệu domain knowledge.
>
> Bạn có thể:
> - **A** — Paste nội dung tài liệu trực tiếp vào đây
> - **B** — Cung cấp link Confluence để tôi tự fetch (chạy `/project-docs <project>` trước)
> - **C** — Trả lời vài câu hỏi để tôi tạo domain knowledge cơ bản

Xử lý theo lựa chọn của user, sau đó tiếp tục Step A2.

### Step A2 — Tạo kịch bản theo 6 góc nhìn

Áp dụng đủ 6 lenses cho mỗi feature (hoặc toàn project nếu không chỉ định):

| Lens | Câu hỏi |
|---|---|
| Happy Path | Luồng thành công bình thường là gì? |
| Business Rules | Quy tắc nghiệp vụ nào cần kiểm tra? |
| Security | Người dùng trái phép có thể làm gì? |
| Negative / Error | Dữ liệu sai, trạng thái sai xảy ra thế nào? |
| Edge Cases | Giá trị biên, giới hạn, trường hợp ngoại lệ? |
| UI State | Hiển thị có điều kiện, loading, empty state? |

Numbering: TC-001–099 Happy Path · TC-100–199 Business Rules · TC-200–299 Security · TC-300–399 Negative · TC-400–499 Edge Cases · TC-500–599 UI State

Format mỗi TC:
```
### TC-NNN: <Title>
**Category**: <Happy Path | Business Rule | Security | Negative | Edge Case | UI State>
**Priority**: <P0 | P1 | P2 | P3>
**Preconditions**: <điều kiện trước>
**Steps**: <các bước>
**Expected Results**: <kết quả mong đợi>
**Business Rule**: <rule từ tài liệu>
```

> Mỗi TC phải truy nguyên được về 1 rule hoặc behavior trong tài liệu. Không tự bịa.

### Step A3 — Xác nhận trước khi lưu

Hiển thị danh sách scenarios đã dựng:

> Tôi đã tạo **X scenarios** cho `<feature>`:
>
> | TC | Title | Category | Priority |
> |---|---|---|---|
> | TC-001 | ... | Happy Path | P0 |
> | ... | | | |
>
> **Lưu vào `docs/test-cases/<feature>/<feature>.md` và tiếp tục?**
> - **Có** — lưu
> - **Sửa** — cho tôi biết cần thêm / bớt / đổi TC nào
> - **Không** — dừng

Chờ xác nhận → lưu file → báo kết quả (Step A4).

### Step A4 — Báo kết quả

```
Đã lưu X test cases → docs/test-cases/<feature>/<feature>.md

⚠️  Status codes và response fields trong TC là giả định từ tài liệu —
    verify lại với curl/Postman trước khi automate để tránh fail do sai expected.

Bước tiếp theo:
  /rf-web <feature>       # automate Web
  /rf-android <feature>   # automate Android
  /rf-ios <feature>       # automate iOS
  /rf-api <feature>       # automate API
```

---

## Mode B — Convert từ file Excel

### Step B1 — Xác nhận file và feature

Nếu đường dẫn file chưa có → hỏi:
> Đường dẫn đến file Excel?

Kiểm tra file tồn tại:
```python
import os
path = "<xlsx_path>"
print("OK" if os.path.isfile(path) else f"ERROR: không tìm thấy {path}")
```

Nếu không tìm thấy → STOP, yêu cầu kiểm tra lại đường dẫn.

Nếu `<feature>` chưa có → chạy parser để lấy thông tin, rồi hỏi:
> Tìm thấy **{total} test cases** từ sheet `{sheet}`.
> Tên feature? (ví dụ: `login` hoặc `lending/phan-loai-khach-hang`)
> File sẽ lưu vào: `docs/test-cases/<feature>/<feature>.md`

### Step B2 — Cài đặt và parse

```bash
python3 -m pip show openpyxl > /dev/null 2>&1 || python3 -m pip install openpyxl -q
python3 .claude/skills/test-scenarios/scripts/tc_import.py "<xlsx_path>"
```

Nếu output chứa `"error"` → STOP. Hiển thị lỗi. Nguyên nhân thường gặp:
- File đang mở trong Excel (bị lock)
- Header row không có tên cột nhận dạng được (ID, Trường hợp kiểm thử, Các bước thực hiện, Kết quả mong muốn)

### Step B3 — Preview và xác nhận mapping

Hiển thị 3 TC đầu:
```
Preview (3 of N):

### TC-001: <title>
**Category**: <category>
**Steps**: <số bước> steps
**Expected**: <80 ký tự đầu>...
```

Hỏi: **"Mapping đúng chưa? (yes / fix)"**
- **fix** → hỏi cột nào bị sai, điều chỉnh rồi parse lại
- **yes** → tiếp tục Step B4

### Step B4 — Ghi file

```bash
python3 .claude/skills/test-scenarios/scripts/tc_import.py "<xlsx_path>" \
  --write "docs/test-cases/<feature>/<feature>.md" \
  --feature "<feature>"
```

Nếu file đã tồn tại → ghi đè, thông báo:
> Đã ghi đè `docs/test-cases/<feature>/<feature>.md`

### Step B5 — Báo kết quả

```
Đã lưu {total} test cases → docs/test-cases/<feature>/<feature>.md

Bước tiếp theo:
  /rf-web <feature>       # automate Web
  /rf-android <feature>   # automate Android
  /rf-ios <feature>       # automate iOS
  /rf-api <feature>       # automate API
```

---

## Column Mapping Reference (Mode B)

| Cột Excel (tiếng Việt) | TC field |
|---|---|
| ID / STT | Số thứ tự (không dùng làm label) |
| Mục đích kiểm thử | **Category** (merged cells → fill-down) |
| Trường hợp kiểm thử | **Title** → chuyển thành Snake_Case |
| Data test / Điều kiện | **Preconditions** |
| Các bước thực hiện | **Steps** (tách theo line break) |
| Kết quả mong muốn | **Expected Results** |
| Ghi chú | **Notes** (bỏ qua nếu rỗng) |

---

## Mode E — Sửa / cập nhật TC đã có

### Step E1 — Xác định TC cần sửa

Hỏi:
> TC nào cần sửa? (vd: `TC-003`, hoặc mô tả vấn đề cần thay đổi)

Đọc TC file, tìm đúng TC được chỉ định.

### Step E2 — Hiển thị nội dung hiện tại và đề xuất

Hiện nội dung TC hiện tại. Nếu user mô tả vấn đề → đề xuất nội dung mới.

> **TC-003 hiện tại:**
> (nội dung)
>
> **Đề xuất sửa thành:**
> (nội dung mới)
>
> Áp dụng? (có / sửa thêm / không)

Chờ xác nhận → ghi file.

---

## Mode D — Xoá TC

### Step D1 — Xác nhận trước khi xoá

Hiện TC cần xoá, hỏi xác nhận:

> **Xoá TC-NNN: `<title>`?**
> Hành động này không thể hoàn tác.
> (có / không)

Chờ xác nhận → xoá TC khỏi file, cập nhật file.

---

## Rules

- **Tên TC là hợp đồng** — không đổi tên, không diễn giải lại. `snake_name` derive cơ học từ title gốc.
- **Mode A**: mỗi TC phải truy nguyên được về 1 rule/behavior trong tài liệu. Không tự bịa kịch bản.
- **Mode B**: parser xử lý tự động merged cells, fill-down category, multi-row TC. Không đọc lại Excel thủ công.
- **Priority mặc định P1** cho Mode B — Excel thường không có cột priority.
- **Không ghi đè mà không thông báo** — luôn hiện thông báo khi overwrite.