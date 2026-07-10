import os
import shutil
import subprocess


class Utilities:
    project_path = ""
    env_run = ""
    account = ""
    test_suite = ""
    test_cases = ""
    run_on_device_farm = ""
    re_run = ""
    url_link_app = ""
    debug_video = ""
    transactionID = ""
    os_name = ""
    package_app = ""
    common_result_path = ""
    link_screenshot_base = ""
    link_screenshot = ""
    link_report = ""
    run_datestr = ""
    patterns_media_files = [".html", ".png", ".mp4"]

    MINIO_ACCESS_KEY = "minioadmin"
    MINIO_SECRET_KEY = "minioadmin123"

    @staticmethod
    def identify_os_running():
        Utilities.os_name = Utilities.project_path.split('_')[-1]

    @staticmethod
    def init_variables(**kwargs):
        for key, value in kwargs.items():
            setattr(Utilities, key, value)
        Utilities.common_result_path = f"{Utilities.project_path}/results/results_{Utilities.env_run}_{Utilities.account}"
        os.makedirs(Utilities.common_result_path, exist_ok=True)

    @staticmethod
    def delete_media_files(path, patterns):
        if not os.path.isdir(path):
            return
        for filename in os.listdir(path):
            if filename.endswith(tuple(patterns)):
                os.remove(os.path.join(path, filename))

    @staticmethod
    def execute_test(**kwargs):
        # kwargs -> robot -v key:value, để test .robot truy cập qua ${key}
        # Quote {value} — account là free-text do user đặt, có thể chứa dấu cách.
        robot_vars = " ".join(f'-v {key}:"{value}"' for key, value in kwargs.items())
        # Không dùng "-t *" — chạy qua shell=True, dấu * sẽ bị shell glob-expand.
        testcases_name = "" if Utilities.test_cases in ("*", None) else \
            " ".join(f"-t {tc}" for tc in Utilities.test_cases.split(","))
        rerun_flag = f'--rerunfailed "{Utilities.common_result_path}/output.xml"' if Utilities.re_run == "true" else ""
        command = (
            f'robot --output "{Utilities.common_result_path}/output.xml" --loglevel TRACE '
            f'-d "{Utilities.common_result_path}" {robot_vars} {rerun_flag} {testcases_name} '
            f'"{Utilities.project_path}/tests/{Utilities.test_suite}"'
        )
        print("=======================         ROBOT COMMAND          =======================")
        print(command)
        subprocess.run(command, shell=True)

    @staticmethod
    def test_result_reporting():
        subprocess.run(
            f'python3 "{Utilities.project_path}/python_lib/convert_fail_to_skip.py" '
            f'"{Utilities.common_result_path}" "{Utilities.common_result_path}"',
            shell=True,
        )
        subprocess.run(
            f'python3 "{Utilities.project_path}/python_lib/create_index_file_table.py" '
            f'"{Utilities.common_result_path}" "{Utilities.link_screenshot_base}" "{Utilities.test_suite}"',
            shell=True,
        )

    @staticmethod
    def set_report_links():
        # Chỉ tính chuỗi URL — KHÔNG upload gì ở đây. Phải chạy TRƯỚC
        # test_result_reporting() vì create_index_file_table.py cần
        # link_screenshot_base để nhúng đúng link ảnh vào index.html.
        import urllib.parse
        import time
        # Timestamp riêng cho mỗi lần chạy — tránh đè mất report build trước và
        # tránh browser cache nhầm nội dung cũ trên cùng 1 URL.
        Utilities.run_datestr = time.strftime("%Y_%m_%d_%H_%M_%S")
        result_dir_name = Utilities.common_result_path.rstrip("/").split("/")[-1]
        dest_prefix_url = f"{Utilities.env_run}/{urllib.parse.quote(Utilities.account)}/{Utilities.run_datestr}"
        base_url = f"http://127.0.0.1:9001/uploads/{dest_prefix_url}/{urllib.parse.quote(result_dir_name)}"
        Utilities.link_screenshot_base = f"{base_url}/"
        Utilities.link_screenshot = f"{base_url}/index.html"
        Utilities.link_report = f"{base_url}/report.html"
        print("=======================      LIST OF RESULT FILES      =======================")
        print(f"Link Screenshot Error: {Utilities.link_screenshot}")
        print("=======================           LINK REPORT          =======================")
        print("Link Report", Utilities.link_report)

    @staticmethod
    def push_report_to_s3_minio():
        # Upload thật — PHẢI chạy SAU test_result_reporting() (index.html đã tồn tại).
        # Dùng account RAW (không quote URL) cho path thật của mc cp, chỉ quote khi
        # ghép vào URL hiển thị ở set_report_links().
        dest_prefix_raw = f"{Utilities.env_run}/{Utilities.account}/{Utilities.run_datestr}"
        try:
            subprocess.run(
                f"mc alias set minio http://127.0.0.1:9001 {Utilities.MINIO_ACCESS_KEY} {Utilities.MINIO_SECRET_KEY} > /dev/null",
                shell=True, check=True,
            )
            subprocess.run(
                f'mc cp "{Utilities.common_result_path}" '
                f'"minio/uploads/{dest_prefix_raw}/" --recursive > /dev/null',
                shell=True, check=True,
            )
        except subprocess.CalledProcessError as e:
            print(f"Push S3/MinIO failed: {e}")

    @staticmethod
    def copy_output_file():
        shutil.copy2(
            f"{Utilities.common_result_path}/output.xml",
            f"{Utilities.common_result_path}/output_copy.xml",
        )

    @staticmethod
    def process_test_result_for_jenkins_display():
        xml_content = (
            f"<total><stat env='{Utilities.env_run[:3].upper()}&lt;br /&gt;' "
            f"account='{Utilities.account}&lt;br /&gt;' "
            f"link_screenshot='&lt;a href={Utilities.link_screenshot}&gt;Screenshot&lt;/a&gt;&lt;br /&gt;' "
            f"link_report='&lt;a href={Utilities.link_report}&gt;Report&lt;/a&gt;&lt;br /&gt;'>All Tests</stat></total>"
        )
        with open(f"{Utilities.common_result_path}/link_results.xml", "w") as f:
            f.write(xml_content)
