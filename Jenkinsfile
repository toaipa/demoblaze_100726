properties([
    parameters([
        choice(
            name: 'envRun',
            choices: ['production'],
            description: 'Môi trường chạy test'
        ),

        [$class: 'CascadeChoiceParameter',
            choiceType: 'PT_RADIO',
            name: 'typeRun',
            script: [$class: 'GroovyScript', script: [sandbox: true, script: '''
                return [
                    'Web_Demoblaze:selected',
                ]
            ''']]
        ],
        [$class: 'CascadeChoiceParameter',
            choiceType: 'PT_SINGLE_SELECT',
            name: 'testSuite',
            referencedParameters: 'typeRun',
            script: [$class: 'GroovyScript', script: [sandbox: true, script: """
                switch(typeRun) {
                    case "Web_Demoblaze":
                        return ["product.robot"]
                        break
                }
            """]]
        ],
        [$class: 'CascadeChoiceParameter',
            choiceType: 'PT_CHECKBOX',
            name: 'selectALL',
            referencedParameters: 'count_size',
            script: [$class: 'GroovyScript', script: [sandbox: true, script: "return ['ALL']"]]
        ],
        [$class: 'CascadeChoiceParameter',
            choiceType: 'PT_CHECKBOX',
            name: 'testcases',
            referencedParameters: 'envRun,testSuite,typeRun,selectALL',
            script: [$class: 'GroovyScript', script: [sandbox: true, script: """
                def list_tc = []
                switch(typeRun) {
                    case "Web_Demoblaze":
                        list_tc = [
                            "View_Product_List_By_Category:selected",
                            "View_Product_Detail_And_Add_To_Cart:selected",
                        ]
                        break
                }
                if (selectALL.equals("ALL")) {
                    list_tc = list_tc.collect { it.endsWith(":selected") ? it : it + ":selected" }
                }
                return list_tc
            """]]
        ],
        [$class: 'CascadeChoiceParameter',
            choiceType: 'PT_SINGLE_SELECT',
            name: 'count_size',
            referencedParameters: 'testcases',
            script: [$class: 'GroovyScript', script: [sandbox: true, script: """
                return [testcases.size()]
            """]]
        ],

        booleanParam(
            name: 'rerun',
            defaultValue: false,
            description: 'Chạy lại các TC fail của lần chạy gần nhất'
        ),
        booleanParam(
            name: 'debugVideo',
            defaultValue: false,
            description: 'Record video để debug TC fail (tăng thời gian chạy)'
        ),
        booleanParam(
            name: 'pullCode',
            defaultValue: false,
            description: 'Pull code mới nhất từ remote trước khi chạy'
        ),
    ])
])

def getProjectPath(branchName) {
    def causes = currentBuild.getBuildCauses()[0]._class
    def build_user = ""
    if (causes.contains("TimerTriggerCause")) {
        echo "Triggered by TIMER"
    } else if (causes.contains("UserIdCause")) {
        build_user = currentBuild.getBuildCauses()[0].userId.split('@')
    } else if (causes.contains("UpstreamCause")) {
        build_user = currentBuild.upstreamBuilds[0].getBuildCauses()[0].userId.split('@')
    } else if (causes.contains("BranchIndexingCause")) {
        currentBuild.result = 'ABORTED'
        error("Job stopped: Branch Indexing trigger ignored.")
    } else {
        currentBuild.result = 'ABORTED'
        error("Job stopped: Unknown trigger.")
    }
    if (branchName == "master_demoblaze" || build_user == "") {
        return "/c/Users/P.CNL-HaDTT31/PycharmProjects/demoblaze_100726"
    } else {
        return "/c/Users/P.CNL-HaDTT31/PycharmProjects/${build_user[0]}/demoblaze_100726"
    }
}

pipeline {
    environment {
        account     = "$typeRun"
        envRun      = "$envRun"
        urlLinkApp      = ""
        runOnDeviceFarm = "false"
        projectPath = getProjectPath("${BRANCH_NAME}")
        outputFilePath = "${projectPath}/results/results_${envRun}_${account}/output_copy.xml"
        outputLink     = "${projectPath}/results/results_${envRun}_${account}/link_results.xml"
    }
    options {
        skipDefaultCheckout()
    }
    triggers {
        cron('H/10 * * * *')
    }
    agent any

    stages {
        stage("Setup Build Description") {
            steps {
                script {
                    currentBuild.description = "${envRun.toUpperCase()}_${account}"
                }
            }
        }

        stage("Reload Jenkinsfile & parameters") {
            when {
                triggeredBy 'TimerTriggerCause'
            }
            steps {
                script {
                    dir("${env.projectPath}") {
                        datas = readYaml(file: 'automation_submodule/data/param_file.yaml')
                        env.pullCode       = "${datas."${account}".pullCode}"
                        env.testSuite      = "${datas."${account}".testSuite ?: params.testSuite}"
                        env.testcases      = "${datas."${account}".testcases ?: params.testcases}"
                        env.rerun          = "${rerun}"
                        env.debugVideo     = "${debugVideo}"
                    }
                }
            }
        }

        stage('Git Pull Code') {
            steps {
                script {
                    dir("${env.projectPath}") {
                        if ("${pullCode}" == "true") {
                            git(url: "https://github.com/toaipa/demoblaze_100726.git", credentialsId: "f5fc98d7-5c91-4145-b854-84b9d37c64b9", branch: "${BRANCH_NAME}")
                        }
                    }
                }
            }
        }

        stage('Run test') {
            steps {
                script {
                    dir("${env.projectPath}") {
                        sh "python3 config/script_demoblaze.py '${env.urlLinkApp}' '${env.runOnDeviceFarm}' '${env.testSuite}' '${env.rerun}' '${env.account}' '${env.envRun}' '${env.debugVideo}' '${env.projectPath}' '${env.testcases}'"
                    }
                }
            }
        }

        stage('Read output file') {
            steps {
                script {
                    dir("${env.projectPath}") {
                        def scriptOutput = sh(
                            script: "python3 python_lib/read_output_file.py '${env.outputFilePath}' '${env.outputLink}'",
                            returnStdout: true
                        ).trim()
                        currentBuild.description = "${scriptOutput}"
                        def report_content = "${scriptOutput}".replaceAll("<br />", "---")
                        def data = ['"', "'", ",", "<a", "</a>", ">", " ", "Screenshot", "Report", "href=", "\n"]
                        data.each { val -> report_content = report_content.replaceAll(val, "") }
                        env.BUILD_TAG = "${report_content}"
                        sh "python3 python_lib/push_chat_apps.py '${env.BUILD_TAG}' '${env.outputFilePath}' ${BRANCH_NAME}"
                    }
                }
            }
        }
    }
}
