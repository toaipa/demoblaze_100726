*** Settings ***
Resource    ../../config/imports.resource
Resource    product_variables.resource


*** Keywords ***
Product - Open Page
    Common - Open Web    ${BASE_URL}
    Common - Wait For Element Visible    ${cnt_product_list}

Product - Titles Should Equal
    [Arguments]    ${expected_titles}
    ${elements}=    Get WebElements    ${lst_product_titles}
    ${actual}=    Create List
    FOR    ${el}    IN    @{elements}
        ${t}=    Get Text    ${el}
        Append To List    ${actual}    ${t}
    END
    Lists Should Be Equal    ${actual}    ${expected_titles}    ignore_order=True

Product - Verify Category Shows Only Expected Products
    [Arguments]    ${category_locator}    ${expected_titles}
    Common - Click Element    ${category_locator}
    Wait Until Keyword Succeeds    ${TIMEOUT_DEFAULT}    0.5s
    ...    Product - Titles Should Equal    ${expected_titles}

View_Product_List_By_Category
    [Arguments]    ${test_data}
    Product - Verify Category Shows Only Expected Products    ${lnk_cat_phones}    ${test_data}[phones]
    Product - Verify Category Shows Only Expected Products    ${lnk_cat_laptops}    ${test_data}[laptops]

Product - Verify Product Detail
    [Arguments]    ${expected_title}    ${expected_price}
    Common - Wait For Element Visible    ${lbl_product_name}
    ${name}=    Common - Get Text    ${lbl_product_name}
    Should Be Equal As Strings    ${name}    ${expected_title}
    ${price_text}=    Common - Get Text    ${lbl_product_price}
    Should Contain    ${price_text}    ${expected_price}

Product - Verify Product In Cart
    [Arguments]    ${expected_title}
    Common - Go To    ${BASE_URL}/cart.html
    Common - Wait For Element Visible
    ...    xpath=//table//tbody[@id="tbodyid"]//td[normalize-space()="${expected_title}"]

View_Product_Detail_And_Add_To_Cart
    [Arguments]    ${test_data}
    Common - Click Element    xpath=//a[@class="hrefch" and normalize-space()="${test_data}[title]"]
    Product - Verify Product Detail    ${test_data}[title]    ${test_data}[price]
    Common - Click Element    ${btn_add_to_cart}
    ${alert_text}=    Common - Get Alert Message And Accept
    Should Be Equal As Strings    ${alert_text}    Product added
    Product - Verify Product In Cart    ${test_data}[title]
