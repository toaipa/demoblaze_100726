import os
import re
import sys
import xml.etree.ElementTree as ET

KNOWN_ISSUE_MARKER = "[KNOWN_ISSUE]"


def read_detail_report(output_xml_path):
    results = []
    try:
        root = ET.parse(output_xml_path).getroot()
        for test in root.findall(".//test"):
            name = test.attrib["name"]
            status_elem = test[-1]
            status = status_elem.attrib["status"]
            if status == "PASS":
                results.append(f"{status}--{name}")
            else:
                results.append(f"{status}--{name}--{status_elem.text}")
    except Exception as e:
        print(e)
    return results


def extract_run_id(result_dir):
    last_dir = os.path.basename(os.path.normpath(result_dir))
    match = re.match(r"results_[^_]+_(.+)$", last_dir)
    return match.group(1) if match else None


def create_index_file(result_dir, link_address, test_suite):
    detail_report = read_detail_report(result_dir + "/output.xml")
    with open(result_dir + "/index.html", "w", encoding="utf-8") as f:
        f.write(
            '<html><head><meta http-equiv="Content-Type" content="text/html; charset=UTF-8">'
            "<style>table{border-collapse:collapse;width:100%}th,td{border:1px solid black;"
            "padding:8px;text-align:center}th{font-size:30px;background-color:#f2f2f2}"
            "h1{text-align:center}p.wrap{word-wrap:break-word;word-break:break-all}</style>"
            "</head><body><h1>Summary Report</h1><hr>"
        )
        run_id = extract_run_id(result_dir)
        if run_id:
            f.write(f'<h2 style="color:blue;">RUN ID: {run_id}</h2><hr>')

        f.write("<ul>")
        for filename in os.listdir(result_dir):
            if not filename.endswith(".png"):
                f.write(f'<li><a href="{link_address}{filename}">{filename}</a></li><br>')
        f.write("</ul>")

        failing = [
            row for row in detail_report
            if (parts := row.split("--"))[0] == "FAIL"
            or (parts[0] == "SKIP" and len(parts) > 2 and KNOWN_ISSUE_MARKER in parts[2])
        ]
        if failing:
            f.write("<table><tr><th>Test Case</th><th>Screenshot</th></tr>")
            for row in failing:
                parts = row.split("--")
                status, name = parts[0], parts[1]
                log = parts[2] if len(parts) > 2 else ""
                color = "red" if status == "FAIL" else "orange"
                log_html = f'<p class="wrap" style="font-family:courier;color:{color};">{log}</p>'
                img_path = f"{link_address}{name}.png"
                f.write(
                    f"<tr><td><h3>{name}</h3>{log_html}</td>"
                    f'<td><img src="{img_path}" alt="{name}" style="max-width:500px;width:100%;height:auto;"></td></tr>'
                )
            f.write("</table>")
        f.write("</body></html>")


if __name__ == "__main__":
    create_index_file(sys.argv[1], sys.argv[2], sys.argv[3])
