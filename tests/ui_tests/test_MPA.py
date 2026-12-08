import pytest
from tests_frameworks.pages.MPApage import MPAPage
from playwright.sync_api import Page, expect # object Type for playwright page object


def _load_page(gbpage):
    mpa_page = MPAPage(gbpage)
    mpa_page.load_page()
    return mpa_page #return object


def _open_new_request(gbpage: Page) -> MPAPage:
    mpa_page = _load_page(gbpage)
    mpa_page.click_new_request()
    expect(mpa_page.new_request_popup_header).to_be_visible()
    return mpa_page


class Test_abc:
    def disabled_test_button_filter_functionality(self, gbpage: Page):   #self defined gbpage fixture to launch browser and save login context and return new tab
        mpa_page = _load_page(gbpage)
        expect(mpa_page.rpt_header).to_be_visible()
        expect(mpa_page.company_filter).to_have_text("All")
        expect(mpa_page.checking_status_filter).to_have_text("All")
        mpa_page.click_my_raise_request()
        mpa_page.click_pending_request()
        mpa_page.click_search()

    def test_new_request_invalid_member(self, gbpage: Page):
        mpa_page = _open_new_request(gbpage)
        mpa_page.new_request_membercode(1,'sghunter07')  # fill up 1st row , membercode=hello
        mpa_page.new_request_company(1,'IMDemo')
        mpa_page.new_request_reason_for_checking(1,'testttt')
        mpa_page.new_request_assignee(1,'Compliance')  #hardcode rskRole1ope1, supported assigned by role admin.qa
        mpa_page.click_new_request_savebutton()
        expect(mpa_page.new_request_error(1)).to_have_text("Member Not Found")

    def test_new_request_missing_data(self, gbpage: Page):
        mpa_page = _open_new_request(gbpage)
        mpa_page.new_request_membercode(1,'sghunter07')  # fill up 1st row , membercode=hello
        mpa_page.new_request_company(1,'IMDemo')
        mpa_page.new_request_reason_for_checking(1,'testttt')
        #mpa_page.new_request_assignee(1,'rskRole1ope1')  #hardcode rskRole1ope1, supported assigned by role admin.qa
        mpa_page.click_new_request_savebutton()
        expect(mpa_page.new_request_no_data_error).to_have_text("No data entered. Please provide at least 1 row data.")

    def disable_test_new_request(self, gbpage: Page):
        mpa_page = _open_new_request(gbpage)
        mpa_page.new_request_membercode(1,'sghunter07')  # fill up 1st row , membercode=hello
        mpa_page.new_request_company(1,'MINICOMMONWALLET2')
        mpa_page.new_request_reason_for_checking(1,'testttt')
        mpa_page.new_request_assignee(1,'rskRole1ope1')  #hardcode rskRole1ope1, supported assigned by role admin.qa
        mpa_page.click_new_request_savebutton()
        expect(mpa_page.new_request_success_message).to_have_text("Success")
        mpa_page.new_request_success_ok_button.click()

    def disable_test_new_request_missing_data_placeholder(self, gbpage: Page):
        mpa_page = _load_page(gbpage)
        
        
        
        
      
        #create MPA POM to initialise the all elements usable in this page(eg. search,create,delete) and related actions