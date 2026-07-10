*** Variables ***
# Home page — category sidebar & product list
${lnk_cat_phones}           xpath=//div[@class="list-group"]//a[normalize-space()="Phones"]
${lnk_cat_laptops}          xpath=//div[@class="list-group"]//a[normalize-space()="Laptops"]
${cnt_product_list}         css:#tbodyid
${lst_product_titles}       css:#tbodyid .card-title a

# Product detail page
${lbl_product_name}         css:h2.name
${lbl_product_price}        css:h3.price-container
${btn_add_to_cart}          xpath=//a[contains(@onclick,"addToCart")]

# Cart page
${tbl_cart_rows}            css:#tbodyid tr.success
