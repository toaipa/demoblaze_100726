import os
import subprocess
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from python_lib.common_utilities import Utilities


def run_testcases():
    Utilities.identify_os_running()
    Utilities.init_variables(
        project_path=projectPath,
        env_run=envRun,
        account=account,
        test_suite=testSuite,
        test_cases=testcases,
        run_on_device_farm=runOnDeviceFarm,
        re_run=rerun,
        url_link_app=urlLinkApp,
        debug_video=debugVideo,
    )
    Utilities.delete_media_files(Utilities.common_result_path, Utilities.patterns_media_files)
    Utilities.execute_test(
        account=Utilities.account,
        runOnDeviceFarm=Utilities.run_on_device_farm,
        link_app=Utilities.url_link_app,
        app_package=Utilities.package_app,
        envRun=Utilities.env_run,
        browser="chrome",
        projectPath=Utilities.project_path,
        debugVideo=Utilities.debug_video,
        transactionID=Utilities.transactionID,
    )
    Utilities.set_report_links()
    Utilities.test_result_reporting()
    Utilities.push_report_to_s3_minio()
    Utilities.copy_output_file()
    Utilities.process_test_result_for_jenkins_display()


if len(sys.argv) < 2:
    print("Usage: python3 script_demoblaze.py [args]")
    sys.exit(1)

urlLinkApp      = "" if sys.argv[1] == "null" else sys.argv[1]
runOnDeviceFarm = sys.argv[2]
testSuite       = sys.argv[3]
rerun           = sys.argv[4]
account         = sys.argv[5]
envRun          = sys.argv[6]
debugVideo      = sys.argv[7]
projectPath     = sys.argv[8]
testcases       = None if rerun == "true" else sys.argv[9]

try:
    transactionID = sys.argv[10]
except IndexError:
    transactionID = ""

run_testcases()
