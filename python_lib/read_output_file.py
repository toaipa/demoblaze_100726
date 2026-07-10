import json
import os
import sys
import xml.etree.ElementTree as ET


def get_xml_root(file_path):
    tree = ET.parse(file_path)
    return tree.getroot()


try:
    result_text = ""
    if len(sys.argv) >= 3 and sys.argv[1].strip() == "":
        root = get_xml_root(sys.argv[2])
        stat = root.find('stat')
        if stat is not None:
            for value in stat.attrib.values():
                result_text += f"{value}\n"
        print(result_text)

    elif len(sys.argv) >= 2:
        root = get_xml_root(sys.argv[1])
        total_data = root[1][0][0].attrib
        total = sum(int(v) for v in total_data.values())
        new_data = {"total": str(total)}
        new_data.update(total_data)

        root2 = get_xml_root(sys.argv[2])
        stat = root2.find('stat')
        if stat is not None:
            for key, value in stat.attrib.items():
                if key == "env":
                    result_text += f"{value[:-6].upper()}<br />\n"
                else:
                    result_text += f"{value}\n"
        result_text += json.dumps(new_data) + "\n"
        os.remove(sys.argv[2])
        print(result_text)
    else:
        raise ValueError("Not enough arguments")

except Exception:
    print(json.dumps({"total": "0", "pass": "0", "fail": "0", "skip": "0"}) + "\n")
