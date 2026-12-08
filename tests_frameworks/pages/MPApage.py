from playwright.sync_api import Page, expect 
class MPAPage:
    COL_MEMBER_CODE = 0
    COL_COMPANY = 1
    COL_REASON = 2
    COL_ASSIGNEE = 3
    COL_ERRORMSG = 4

    def __init__(self, page):
        # initialise the object and assign/initialise the locator here (no action here)
        self.page = page
        self.checking_status_filter = page.locator("div.input-group", has=page.locator("label", has_text="Checking Status")).locator("button")
        self.company_filter = page.locator("div.input-group", has=page.locator("label", has_text="Company")).locator("button")
        self.memCat_filter = page.locator("div.input-group", has=page.locator("label", has_text="Member Category")).locator("button")
        self.requestor_filter = page.locator("div.input-group", has=page.locator("label", has_text="Requestor")).locator("button")
        self.assignee_filter = page.locator("div.input-group", has=page.locator("label", has_text="Assignee")).locator("button")
        self.sort_filter = page.locator("div.input-group", has=page.locator("label", has_text="Sort By (Desc)")).locator("button")
        self.memlog_button = page.get_by_role("button", name="Member Log")
        self.new_request_button = page.get_by_role("button", name="New Checking Request")
        self.pending_request_button = page.get_by_role("button", name="Pending Request for My Checking")
        self.my_raised_request_button = page.get_by_role("button", name="My Raised Request")
        self.search_button = page.get_by_role("button", name="Search")
        self.rpt_header = page.get_by_role("heading", name="Member Profiling Assignment")
        self.new_request_popup_header = page.get_by_role("heading", name="New Checking Request")
        self.login_username = page.locator("#username")

        self.new_request_form = page.locator("#memberProfilingAssignmentNewRequestForm")
        self.new_request_savebutton = self.new_request_form.get_by_role("button", name="Save")
        self.new_request_success_message = page.get_by_text("Success", exact=True)
        self.new_request_success_ok_button = page.get_by_role("button", name="OK", exact=True)
        self.new_request_no_data_error = self.new_request_form.locator("div.text-danger")

        
        #self.new_record = page.locator("#row-1 > div:nth-child(1) input").fill("Hello")
  

    # Action method here
    def click_search(self):
        self.search_button.click()

    def click_new_request(self):
        self.new_request_button.click()
        self.page.wait_for_load_state("networkidle") 
        self.page.wait_for_timeout(2000)  # wait for 2 secs to allow dropdown to load
 
                

    def click_pending_request(self):
        self.pending_request_button.click()
        self.page.wait_for_load_state("networkidle")
        expect(self.assignee_filter).to_have_text(self.get_login_username())#,timeout=10000)
        expect(self.checking_status_filter).to_have_text('Pending For Checking')#,timeout=10000)

    def click_my_raise_request(self):
        self.my_raised_request_button.click()
        expect(self.requestor_filter).to_have_text(self.get_login_username())#,timeout=10000)

    def load_page(self):
        self.page.goto("https://qat.fraudsterkill.com/membersetting/memberprofilingassignment",
        #self.page.goto("https://sfminiigp2-qat.qatenv.com/Company/Index",
                       wait_until="domcontentloaded")
        self.page.wait_for_load_state("networkidle")
        # some of the ways to wait for first landing page to be ready before continuing with other action.
         #domcontentloaded - HTML has been parsed; DOM is ready
         #load - Page and dependent resources have loaded
         #networkidle - No active network connections for at least 500ms
         #locator.wait_for(state="visible") = the element you actually need is visible
         
    def get_login_username(self):
        return self.login_username.inner_text()

    
    def _get_row_in_req_form(self,p_row):
        row=f"#row-{p_row}"
        return self.new_request_form.locator(row).get_by_role("gridcell")
    
    def new_request_membercode(self,p_row,p_input):
        self._get_row_in_req_form(p_row).nth(self.COL_MEMBER_CODE).locator("input.text_box").fill(p_input)

    def new_request_company(self,p_row,p_input):
        combo = self._get_row_in_req_form(p_row).nth(self.COL_COMPANY).get_by_role("combobox")
        combo.click()
        combo.fill(p_input) 
        combo.press("Enter")

    def new_request_reason_for_checking(self,p_row,p_input):
        self._get_row_in_req_form(p_row).nth(self.COL_REASON).locator("input.text_box").fill(p_input)
        #print(self._get_row_in_req_form(p_row).nth(self.COL_REASON).locator("input.text_box").evaluate("(element) => element.outerHTML"))
    def new_request_assignee(self,p_row,p_input):
        combo = self._get_row_in_req_form(p_row).nth(self.COL_ASSIGNEE).get_by_role("combobox")
        combo.click()
        combo.fill(p_input) 
        combo.press("Enter")
    def new_request_error(self,p_row):
        return self._get_row_in_req_form(p_row).nth(self.COL_ERRORMSG).locator(".error-message")

    def click_new_request_savebutton(self):
        self.new_request_savebutton.click()
