import sys
import xml.etree.ElementTree as ET

KNOWN_ISSUE_MARKER = "[KNOWN_ISSUE]"


def recount_test_status(root):
    total_pass, total_fail, total_skip = 0, 0, 0
    for test in root.findall(".//test"):
        status_elem = test.find("status")
        if status_elem is not None:
            result = status_elem.attrib.get("status")
            if result == "PASS":
                total_pass += 1
            elif result == "FAIL":
                total_fail += 1
            elif result == "SKIP":
                total_skip += 1
    return total_pass, total_fail, total_skip


def convert_fail_to_skip(input_dir, output_dir):
    tree = ET.parse(input_dir + "/output.xml")
    root = tree.getroot()

    for test in root.findall(".//test"):
        status_elem = test.find("status")
        if status_elem is not None and status_elem.attrib.get("status") == "FAIL":
            fail_message = (status_elem.text or "").strip()
            if KNOWN_ISSUE_MARKER in fail_message:
                status_elem.attrib["status"] = "SKIP"

    total_pass, total_fail, total_skip = recount_test_status(root)
    for total in root.findall(".//total"):
        stat = total.find("stat")
        if stat is not None:
            stat.attrib["pass"] = str(total_pass)
            stat.attrib["fail"] = str(total_fail)
            stat.attrib["skip"] = str(total_skip)

    tree.write(output_dir + "/output.xml", encoding="UTF-8", xml_declaration=True)


if __name__ == "__main__":
    convert_fail_to_skip(sys.argv[1], sys.argv[2])
