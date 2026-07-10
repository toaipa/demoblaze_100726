import json
import os
import re
import ssl
import sys
import urllib.request

# ── Config — điền theo project ──────────────────────────────────────────────
VOPS_TOKEN        = "9Z3_z-1NZyR5MwXQgW8dHmskVTUR-scytDT5klt82uw"
VOPS_USER_ID      = "674369aeca10a9355d38f6b1"
VOPS_ROOM_ID      = "XiZW6QrpmNaq7yYnB"
VOPS_GROUP_NAME   = "IOS_Dev-Automation-Test-Status"
VOPS_GROUP_LINK   = "https://vops.viettel.vn/group/"

TELEGRAM_BOT_TOKEN = ""   # không dùng
TELEGRAM_CHAT_ID   = ""   # không dùng

MASTER_BRANCH     = "master_demoblaze"
# ────────────────────────────────────────────────────────────────────────────


def send_message_vops(message: str):
    import random, string
    url = "https://vops.viettel.vn/api/v1/method.call/sendMessage"
    headers = {
        "Content-Type": "application/json",
        "Referer": VOPS_GROUP_LINK,
        "X-Auth-Token": VOPS_TOKEN,
        "X-User-Id": VOPS_USER_ID,
    }
    random_id = "".join(random.choices(string.ascii_letters + string.digits, k=16))
    data = {
        "message": (
            '{"msg":"method","id":"65","method":"sendMessage",'
            '"params":[{"_id":"' + random_id + '","rid":"' + VOPS_ROOM_ID + '","msg":"' + message + '"}]}'
        )
    }
    req = urllib.request.Request(url, json.dumps(data).encode(), headers)
    try:
        urllib.request.urlopen(req, context=ssl._create_unverified_context())
    except Exception as e:
        print(f"Vops send failed: {e}")


def send_message_telegram(text: str):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    import urllib.parse
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": TELEGRAM_CHAT_ID, "text": text}).encode()
    try:
        urllib.request.urlopen(urllib.request.Request(url, data, method="POST"), timeout=10)
    except Exception as e:
        print(f"Telegram send failed: {e}")


def parse_result(raw: str) -> dict:
    lines = raw.split("---")
    env_map = {"PRO": "production", "UAT": "uat", "STA": "staging", "STO": "STORE"}
    env = env_map.get(lines[0].strip(), lines[0].strip())
    result = {
        "env": env,
        "account": lines[1].strip() if len(lines) > 1 else "",
        "screenshot_url": lines[2].strip() if len(lines) > 2 else "",
        "report_url": lines[3].strip() if len(lines) > 3 else "",
        "result": lines[4].strip() if len(lines) > 4 else "",
    }
    return result


def is_pass(description: str) -> bool:
    m = re.search(r'fail:\s?(\d+)', description)
    return bool(m and int(m.group(1)) == 0)


def get_failing_tests(output_xml_path: str) -> list:
    import xml.etree.ElementTree as ET
    results = []
    try:
        root = ET.parse(output_xml_path).getroot()
        for test in root.findall(".//test"):
            status = test[-1]
            if status.attrib.get("status") == "FAIL":
                results.append((test.attrib["name"], (status.text or "").strip()))
    except Exception as e:
        print(f"Không đọc được chi tiết lỗi: {e}")
    return results


def format_summary(data: dict, failing_tests: list = None, scenario_link: str = None) -> str:
    total = data["result"].replace(":", ": ").replace("total", "TOTAL") \
        .replace("pass", " - pass").replace("fail", " :white_check_mark: - fail") \
        .replace("skip", " :x: - skip") + " :warning:"
    lines = ["`" + data["account"] + "`"]
    if data.get("screenshot_url"):
        lines.append(data["screenshot_url"])
    if data.get("report_url"):
        lines.append(data["report_url"])
    if scenario_link:
        lines.append(scenario_link)
    lines.append(total)
    if failing_tests:
        lines.append("")
        for i, (name, msg) in enumerate(failing_tests):
            if i > 0:
                lines.append("")
            lines.append(f":x: - {name}")
            if msg:
                lines.append(msg)
    return "\\n".join(lines)


def add_text_to_image(image_path: str, label: str) -> str:
    from PIL import Image, ImageDraw
    img = Image.open(image_path)
    draw = ImageDraw.Draw(img)
    draw.rectangle([(0, img.height - 24), (img.width, img.height)], fill="black")
    draw.text((6, img.height - 20), label, fill="white")
    labeled_path = image_path[:-4] + "_labeled.png"
    img.save(labeled_path)
    img.close()
    return labeled_path


def concatenate_images(image_paths: list, columns: int = 3):
    from PIL import Image
    images = [Image.open(p) for p in image_paths]
    col = min(columns, len(images))
    row = -(-len(images) // col)
    w = max(im.width for im in images)
    h = max(im.height for im in images)
    grid = Image.new("RGB", (w * col, h * row), color=(255, 255, 255))
    for i, im in enumerate(images):
        grid.paste(im, ((i % col) * w, (i // col) * h))
        im.close()
    return grid


def upload_image_vops(file_path: str, description: str):
    import mimetypes
    url = f"https://vops.viettel.vn/api/v1/rooms.upload/{VOPS_ROOM_ID}"
    headers = {
        "Origin": "https://vops.viettel.vn",
        "Referer": VOPS_GROUP_LINK,
        "X-Auth-Token": VOPS_TOKEN,
        "X-User-Id": VOPS_USER_ID,
    }
    boundary = "----jenkinsSkillBoundary"
    file_name = os.path.basename(file_path)
    content_type = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
    with open(file_path, "rb") as f:
        file_bytes = f.read()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="description"\r\n\r\n{description}\r\n'
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{file_name}"\r\n'
        f"Content-Type: {content_type}\r\n\r\n"
    ).encode() + file_bytes + f"\r\n--{boundary}--\r\n".encode()
    headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, context=ssl._create_unverified_context()) as resp:
        resp_body = resp.read().decode("utf-8", errors="replace")
        try:
            resp_json = json.loads(resp_body)
        except json.JSONDecodeError:
            resp_json = None
        if resp_json is not None and resp_json.get("success") is False:
            raise RuntimeError(f"Vops rejected upload: {resp_body}")
        print(f"Vops upload response: {resp_body[:300]}")


def push_image_telegram(file_path: str, caption: str = ""):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    import mimetypes
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
    boundary = "----jenkinsSkillBoundary"
    file_name = os.path.basename(file_path)
    content_type = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
    with open(file_path, "rb") as f:
        file_bytes = f.read()
    fields = [("chat_id", TELEGRAM_CHAT_ID)]
    if caption:
        fields.append(("caption", caption))
    body = b""
    for key, value in fields:
        body += (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'
        ).encode()
    body += (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="photo"; filename="{file_name}"\r\n'
        f"Content-Type: {content_type}\r\n\r\n"
    ).encode() + file_bytes + f"\r\n--{boundary}--\r\n".encode()
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            resp_body = resp.read().decode("utf-8", errors="replace")
            try:
                resp_json = json.loads(resp_body)
            except json.JSONDecodeError:
                resp_json = None
            if resp_json is not None and resp_json.get("ok") is False:
                print(f"Telegram từ chối ảnh: {resp_body}")
            else:
                print(f"Telegram photo response: {resp_body[:200]}")
    except Exception as e:
        print(f"Telegram photo send failed: {e}")


def push_merged_screenshots(failing_tests: list, result_dir: str):
    try:
        import PIL  # noqa: F401
    except ImportError:
        print("PIL/Pillow chưa cài trên agent — bỏ qua gộp ảnh lỗi (cài `pip3 install Pillow` nếu muốn dùng).")
        return
    originals = [
        (name, p) for name, _ in failing_tests
        if os.path.exists(p := os.path.join(result_dir, f"{name}.png"))
    ]
    if not originals:
        return
    merged_path = os.path.join(result_dir, "merged_failures.png")
    labeled_paths = []
    try:
        for name, path in originals:
            labeled_paths.append(add_text_to_image(path, name))
        concatenate_images(labeled_paths).save(merged_path)
        upload_image_vops(merged_path, "ảnh lỗi")
        push_image_telegram(merged_path, "ảnh lỗi")
    except Exception as e:
        print(f"Gộp/upload ảnh lỗi thất bại: {e}")
    finally:
        if os.path.exists(merged_path):
            os.remove(merged_path)
        for p in labeled_paths:
            if os.path.exists(p):
                os.remove(p)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: push_chat_apps.py <BUILD_TAG> <output_xml_path> <branch_name>")
        sys.exit(1)

    build_tag   = sys.argv[1]
    xml_path    = sys.argv[2]
    branch_name = sys.argv[3]

    data = parse_result(build_tag)
    failing_tests = get_failing_tests(xml_path) if xml_path and os.path.exists(xml_path) else []
    scenario_link = None
    message = format_summary(data, failing_tests, scenario_link)

    send_message_vops(message)
    send_message_telegram(message.replace("\\n", "\n"))

    if failing_tests and xml_path:
        push_merged_screenshots(failing_tests, os.path.dirname(xml_path))

    if xml_path and os.path.exists(xml_path):
        os.remove(xml_path)
