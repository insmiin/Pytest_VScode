
#pytest tests\API_tests\mpa_module_tests\test_MPA_UI.py -v --tb=short --html=api_report.html --self-contained-html
import tests.myConstants as const
from tests.utils.api_utils import call_api
import pytest

# TEST SCRIPT to ensure that the assignee list returned from API is correct based on the user roleGroupID and userTypeID
# for New Created Request and Reassignment.
# eg. Comp PIC user should only be able to create new request to OPS and Risk and Comp OPE
#     all OPE is not allowed to create new request and not allowed to reassign to anyone

NEW_REQ_ASSIGNEE_TEST_DATA = [
    {
        'roleGroupID': 1, #1OPS, 2Risk, 3Compliance
        'userTypeID': 1,  #PIC, 2OPE
        'assignTypeID': 1, #allow to create new request and reassign
        'roleGroupName': 'Ops',
        'userTypeName': 'PIC',
        'expected_newreq_assignee': [
            {'roleGroupName': 'Risk', 'username': None}, #do not rely on userTypeID from API response
            {'roleGroupName': 'Compliance', 'username': None},
            {'roleGroupName': 'Ops', 'username': 'ANY_except_NULL'}
        ],
        'expected_reassignee': [
            {'roleGroupName': 'Risk', 'username': None},
            {'roleGroupName': 'Compliance', 'username': None},
            {'roleGroupName': 'Ops', 'username': 'ANY_except_NULL'}
        ]
    },
    {
        'roleGroupID': 1,
        'userTypeID': 2,
        'assignTypeID': 2, # allow to reassign only, not allow to create new request
        'roleGroupName': 'Ops',
        'userTypeName': 'OPE',
        'expected_newreq_assignee': [
            {'roleGroupName': 'Risk', 'username': None},
            {'roleGroupName': 'Compliance', 'username': None}
        ],
        'expected_reassignee': []
    },
    {
        'roleGroupID': 2,
        'userTypeID': 1,
        'assignTypeID': 1,
        'roleGroupName': 'Risk',
        'userTypeName': 'PIC',
        'expected_newreq_assignee': [
            {'roleGroupName': 'Compliance', 'username': None},
            {'roleGroupName': 'Risk', 'username': 'ANY_except_NULL'}
        ],
        'expected_reassignee': [
            {'roleGroupName': 'Compliance', 'username': None},
            {'roleGroupName': 'Risk', 'username': 'ANY_except_NULL'}
        ]
    },
    {
        'roleGroupID': 2,
        'userTypeID': 2,
        'assignTypeID': 2,
        'roleGroupName': 'Risk',
        'userTypeName': 'OPE',
        'expected_newreq_assignee': [
            {'roleGroupName': 'Compliance', 'username': None}
        ],
        'expected_reassignee': []
    },
    {
        'roleGroupID': 3,
        'userTypeID': 1,
        'assignTypeID': 1,
        'roleGroupName': 'Compliance',
        'userTypeName': 'PIC',
        'expected_newreq_assignee': [
            {'roleGroupName': 'Compliance', 'username': 'ANY_except_NULL'}
        ],
        'expected_reassignee': [
            {'roleGroupName': 'Ops', 'username': None},
            {'roleGroupName': 'Risk', 'username': None},
            {'roleGroupName': 'Compliance', 'username': 'ANY_except_NULL'}
        ]
    },
    {
        'roleGroupID': 3,
        'userTypeID': 2,
        'assignTypeID': 2,
        'roleGroupName': 'Compliance',
        'userTypeName': 'OPE',
        'expected_newreq_assignee': [],
        'expected_reassignee': []
    }
]

def validate_assignee(actual_data, user, assign_type):
    '''actual is the list of dict returned from system
    expected is the list of dict defined in test data
    '''
    if assign_type == 'new_request':
        expected_assignees = user['expected_newreq_assignee']
    else:
        expected_assignees = user['expected_reassignee']
    for actual in actual_data:
        matched = False

        for expected in expected_assignees:
            if actual['roleGroupName'] == expected['roleGroupName']:
                if expected['username'] == 'ANY_except_NULL':
                    if actual['username'] is not None:
                        matched = True
                        break
                else:
                    if actual['username'] == expected['username']:
                        matched = True
                        break

        assert matched, f"User: {user['roleGroupName']}/{user['userTypeName']} are not allowed to \
                create new request to: {actual['roleGroupName']}-{actual['username']}"

def get_actual_assignee_list(api_session, user, assign_type):
    url = f"{const.API_BASE_URL}/systemsetting/GetUserListForMemberProfilingAssignment"
    
    if assign_type == 'new_request':
        payload = {"roleGroupID": user['roleGroupID'], "userTypeID": user['userTypeID']}
    elif assign_type == 'reassignment':
        payload = {"roleGroupID": user['roleGroupID'], "userTypeID": user['userTypeID'], "assignTypeID": user['assignTypeID']}
    
    response = call_api(api_session, 'get_assignee_list', 'post', url, payload)
    assert response.status_code == 200, f"API call failed with status code {response.status_code}"
    return response.json()['data']



@pytest.mark.parametrize("user", NEW_REQ_ASSIGNEE_TEST_DATA
    ,ids=lambda user: f"role_{user['roleGroupName']}_usertype_{user['userTypeName']}")
def test_NEW_request_assignee_list(api_session,user):
    system_returned_assignee_dict_list = get_actual_assignee_list(api_session, user, 'new_request')
    validate_assignee(system_returned_assignee_dict_list, user, 'new_request')

  
@pytest.mark.parametrize("user", NEW_REQ_ASSIGNEE_TEST_DATA
    ,ids=lambda user: f"role_{user['roleGroupName']}_usertype_{user['userTypeName']}")
def test_REASSIGNMENT_list(api_session,user):
    if user['userTypeID'] == 2:  # OPE userType, should not be able to do Reassignment, so skip this test
            pytest.skip(f"Skipping test for userType {user['userTypeName']} as they are not allowed to Reassign.")
    system_returned_assignee_dict_list = get_actual_assignee_list(api_session, user, 'reassignment')
    validate_assignee(system_returned_assignee_dict_list, user, 'reassignment')