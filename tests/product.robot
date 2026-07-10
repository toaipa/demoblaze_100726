*** Settings ***
# Run all:    robot --loglevel TRACE -d results/ tests/product.robot
# Run one:    robot --loglevel TRACE -d results/ -t "Test_Case_Name" tests/product.robot
Resource            ../config/imports.resource
Variables           ../data/product.yaml

Test Setup          Product - Open Page
Test Teardown       Common - Close Web


*** Test Cases ***
View_Product_List_By_Category
    [Tags]    product    smoke    tc-001
    View_Product_List_By_Category    ${data["${TEST_NAME}"]}

View_Product_Detail_And_Add_To_Cart
    [Tags]    product    smoke    tc-002
    View_Product_Detail_And_Add_To_Cart    ${data["${TEST_NAME}"]}
