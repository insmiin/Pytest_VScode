# Purpose: auto update & assert update for member setting of all members in 'update_cases'
# to run this test, 
# #1)make sure to first run the command 'python -m utils.save-gbqat-login' to run the script to save the login state.
# #2)then run command, pytest tests\ui_tests\test_memberlisting_update.py -v --log-file=memberAction_test.log --log-file-level=INFO
import pytest
from playwright.sync_api import Page, expect, sync_playwright


# ============================================================
# Test Data
# ============================================================

update_cases = [
    {
        "memberCode": "gbmock_test001",
        "memberProfile": "800% Group",
        "spread": "A",
        "memberCategory": "Regular",
        "realsoc_bd": "0",
        "realbb_bd": "0",
        "cyber_bd": "0",
        "others_bd": "0",
        "isAdvised": "No",
        "applied_cs": "0.50",
        "isManualRevisedList": "No",
    }

    # Add nine more test cases here.
]


# ============================================================
# Helper Functions
# ============================================================

def select_dropdown(gbpage: Page, selector: str, value: str,
                    arrow_down: bool = True):
    """
    Fill and select a dropdown option.
    """
    dropdown = gbpage.locator(selector)
    dropdown.fill(value)

    if arrow_down:
        dropdown.press("ArrowDown")

    dropdown.press("Enter")


def update_form_field(gbpage: Page, label: str, value: str):
    """
    Find a form-group by label and update its input.
    """
    form_group = gbpage.locator("div.form-group").filter(
        has=gbpage.locator("label", has_text=label)
    )

    form_group.locator("input").fill(value)


# ============================================================
# Test Cases
# ============================================================

@pytest.mark.parametrize("update_case", update_cases)
def test_manual_update(gbpage: Page, update_case): # gbpage fixture is in root/conftest.py
    

    member_code = update_case["memberCode"]

    # --------------------------------------------------------
    # Step 1: Navigate to Member Listing
    # --------------------------------------------------------

    gbpage.goto(
        "https://qat.fraudsterkill.com/membersetting/memberlisting",wait_until="domcontentloaded"
    )
    gbpage.wait_for_load_state("networkidle")

    # expect(
    #     gbpage.get_by_text("Last EGON Score Updated At")
    # ).to_be_visible()

    expect(
        gbpage.get_by_role("heading", name="Member Listing")
    ).to_be_visible()

    gbpage.get_by_role(
        "textbox", name="Member Code"
    ).fill(member_code)

    gbpage.get_by_role(
        "button", name="Search", exact=True
    ).click()

    expect(
        gbpage.get_by_role("button", name=member_code)
    ).to_be_visible()

    # --------------------------------------------------------
    # Step 2: Get current GB Member Setting
    # --------------------------------------------------------

    row = gbpage.locator("#row-0")

    element_msp_gb = (
        row.locator('[role="gridcell"]')
        .nth(7)
        .locator(".table_row")
        .first
        .locator(".table_col")
        .nth(2)
    )

    element_spread_gb = (
        row.locator('[role="gridcell"]')
        .nth(7)
        .locator(".table_row")
        .first
        .locator(".table_col")
        .nth(3)
    )

    element_bd_gb = (
        row.locator('[role="gridcell"]')
        .nth(7)
        .locator(".table_row")
        .first
        .locator(".table_col")
        .nth(4)
    )

    expected_membersetting = {
        "mspText": (
            update_case["memberProfile"]
            if update_case["memberProfile"] is not None
            else element_msp_gb.inner_text().strip()
        ),
        "spreadText": (
            update_case["spread"]
            if update_case["spread"] is not None
            else element_spread_gb.inner_text().strip()
        ),
    }

    print("Current GB BD:", element_bd_gb.inner_text())

    # --------------------------------------------------------
    # Step 3: Open Member Setting
    # --------------------------------------------------------

    gbpage.locator('i[title="Member Settings"]').click()

    expect(
        gbpage.get_by_role("heading", name="Member Setting")
    ).to_be_visible()

    expect(
        gbpage.get_by_text("Real Soccer", exact=True)
    ).to_be_visible(timeout=10000)  # default timeout for expect is 5s, increase to 10s for slow loading

    # --------------------------------------------------------
    # Step 4: Update BD values
    # --------------------------------------------------------

    bd_fields = [
        ("realsoc_bd", "Real Soccer"),
        ("realbb_bd", "Real Basketball"),
        ("cyber_bd", "Cyber Soccer and Cyber Basketball"),
        ("others_bd", "All Other Sports"),
    ]

    for field, label in bd_fields:
        value = update_case[field]

        if value is not None:
            update_form_field(gbpage, label, value)

    # --------------------------------------------------------
    # Step 5: Update Member Setting dropdowns
    # --------------------------------------------------------

    if update_case["memberProfile"] is not None:
        select_dropdown(
            gbpage,
            "#memberSettingProfileList input[role='combobox']",
            update_case["memberProfile"],
            arrow_down=False
        )

    if update_case["spread"] is not None:
        select_dropdown(
            gbpage,
            "#memberSpreadGroupList input[role='combobox']",
            update_case["spread"]
        )

    if update_case["memberCategory"] is not None:
        select_dropdown(
            gbpage,
            "#memberCategoryList input[role='combobox']",
            update_case["memberCategory"]
        )

    if update_case["isAdvised"] is not None:
        select_dropdown(
            gbpage,
            "#IsAdvisedList input[role='combobox']",
            update_case["isAdvised"]
        )

    if update_case["applied_cs"] is not None:
        select_dropdown(
            gbpage,
            "#appliedCreditScore input[role='combobox']",
            update_case["applied_cs"]
        )

    if update_case["isManualRevisedList"] is not None:
        select_dropdown(
            gbpage,
            "#isManualRevisedList input[role='combobox']",
            update_case["isManualRevisedList"]
        )

    # --------------------------------------------------------
    # Step 6: Save Member Setting
    # --------------------------------------------------------

    gbpage.get_by_role(
        "button", name="Save", exact=True
    ).click()

    expect(
        gbpage.get_by_text(
            "Updates has triggerred to SF. Please refer to Member Action Status for more details"
        )
    ).to_be_visible()

    gbpage.get_by_role(
        "button", name="OK", exact=True
    ).click()

    # --------------------------------------------------------
    # Step 7: Verify GB row data
    # --------------------------------------------------------

    expect(element_msp_gb).to_contain_text(
        expected_membersetting["mspText"]
    )

    expect(element_spread_gb).to_contain_text(
        expected_membersetting["spreadText"]
    )

    # --------------------------------------------------------
    # Step 8: Get SF row locators
    # --------------------------------------------------------

    element_msp_sf = (
        row.locator('[role="gridcell"]')
        .nth(7)
        .locator(".table_row")
        .nth(1)
        .locator(".table_col")
        .nth(2)
    )

    element_spread_sf = (
        row.locator('[role="gridcell"]')
        .nth(7)
        .locator(".table_row")
        .nth(1)
        .locator(".table_col")
        .nth(3)
    )

    # --------------------------------------------------------
    # Step 9: Wait for SF synchronization
    # --------------------------------------------------------

    gbpage.wait_for_timeout(45_000)

    gbpage.get_by_role(
        "button", name="Search", exact=True
    ).click()

    expect(
        gbpage.get_by_role("button", name=member_code)
    ).to_be_visible()

    # --------------------------------------------------------
    # Step 10: Verify SF row data
    # --------------------------------------------------------
    
    #currently only do assertion on MSP and Spread . to find out later especially for BD 
    expect(element_msp_sf).to_contain_text(
        expected_membersetting["mspText"],
        timeout=120_000
    )

    expect(element_spread_sf).to_contain_text(
        expected_membersetting["spreadText"],
        timeout=120_000
    )
