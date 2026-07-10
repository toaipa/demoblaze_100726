*** Settings ***
Resource    ../config/imports.resource
Resource    common_variables.resource


*** Keywords ***
Common - Open Web
    [Arguments]    ${url}    ${browser}=${BROWSER}
    Open Browser    ${url}    ${browser}
    Maximize Browser Window

Common - Close Web
    Close All Browsers

Common - Wait For Element Visible
    [Arguments]    ${locator}    ${timeout}=${TIMEOUT_DEFAULT}
    Wait Until Element Is Visible    ${locator}    timeout=${timeout}

Common - Input Text
    [Arguments]    ${locator}    ${text}    ${timeout}=${TIMEOUT_DEFAULT}
    Wait Until Element Is Visible    ${locator}    timeout=${timeout}
    Clear Element Text    ${locator}
    Input Text    ${locator}    ${text}

Common - Click Element
    [Arguments]    ${locator}    ${timeout}=${TIMEOUT_DEFAULT}
    Wait Until Element Is Visible    ${locator}    timeout=${timeout}
    Click Element    ${locator}

Common - Click Element If Exists
    [Arguments]    ${locator}    ${timeout}=${TIMEOUT_MIN}
    ${visible}=    Run Keyword And Return Status
    ...    Wait Until Element Is Visible    ${locator}    timeout=${timeout}
    IF    ${visible}    Click Element    ${locator}

Common - Get Text
    [Arguments]    ${locator}    ${timeout}=${TIMEOUT_DEFAULT}
    Wait Until Element Is Visible    ${locator}    timeout=${timeout}
    ${text}=    Get Text    ${locator}
    RETURN    ${text}

Common - Mouse Over
    [Arguments]    ${locator}    ${timeout}=${TIMEOUT_DEFAULT}
    Wait Until Element Is Visible    ${locator}    timeout=${timeout}
    Mouse Over    ${locator}

Common - Scroll Into View
    [Arguments]    ${locator}
    ${element}=    Get WebElement    ${locator}
    Execute JavaScript    arguments[0].scrollIntoView({block: 'center'})    ARGUMENTS    ${element}

Common - Get Alert Message And Accept
    [Arguments]    ${timeout}=${TIMEOUT_DEFAULT}
    ${text}=    Handle Alert    action=ACCEPT    timeout=${timeout}
    Log    Alert message: ${text}
    RETURN    ${text}

Common - Go To
    [Arguments]    ${url}
    Go To    ${url}
    Wait Until Element Is Visible    css:body
