import pytest
import requests,json


@pytest.fixture(scope="session")
def api_session():
    session = requests.Session()
    session.headers.update(
        {"x-api-key": '213b3a64-e126-4db3-aa63-5699776a50ba', "Content-Type": "application/json"})
    yield session
    session.close()

def call_api(api_session,playload):
        return api_session.request(
                method='POST',
                url='https://gbapi-qat.fraudsterkill.com/api/member/getmemberbetdelaybymember',
                json=playload)


def test_get_memberdelay_member_single(api_session):
    playload = [
                    {"MemberID":220175,"CompanyID":2395}
                ]  
    response=call_api(api_session,playload)

    # validate http status code
    assert response.status_code == 200, f'expected status code 200 but getting {response.status_code}'
    # validate response time
    assert response.elapsed.total_seconds() < 5 , f'timeout, taking more than 5 secs'
    # validate response data
    data_str = response.json()['data'] #server returns string format
    data_json = json.loads(data_str) #convert to json format
    member_data = data_json[0]
    assert member_data['MemberID'] == 220175, f'wrong memberid is returned'

    # assert mandatory fields in memberdata
    assert 'MemberID' in member_data, f'missing MemberID'
    assert 'CompanyID' in member_data, f'missing CompanyID'
    assert 'UpdatedDate' in member_data, f'missing UpdatedDate'
    assert 'UpdatedBy' in member_data, f'missing UpdatedBy'
    assert 'BetDelaySportGroups' in member_data, f'missing BetDelaySportGroups'

    # validate mandatory fields exists under each sportGroup
    member_BDGroupList = member_data['BetDelaySportGroups']
    actual_ids = [item["SportGroupID"] for item in member_BDGroupList]
    for BDGroup in member_BDGroupList:
        assert 'SportGroupID' in BDGroup, f'missing sportGroupID field'
        assert 'SportGroupName' in BDGroup, f'missing SportGroupName field'
        assert 'GBMemberBetDelay' in BDGroup, f'missing GBMemberBetDelay field'

    # validate all 4 sportGroup returned in BDgroup list
    expected_ids = [1001, 1002, 1003, 1000]
    assert all(id in actual_ids for id in expected_ids), \
    f"Missing SportGroupIDs: {set(expected_ids) - set(actual_ids)}"
    print(f'response text ==={response.text}')

def disabled_test_get_memberdelay_member_multiple(api_session):
    playload = [
                    {"MemberID":220175,"CompanyID":2395},
                    {"MemberID":220176,"CompanyID":2395}
                ]
    response=call_api(api_session,playload)
    # validate http status code
    assert response.status_code == 200, f'expected status code 200 but getting {response.status_code}'

    #validate response data
    data_str = response.json()['data'] #server returns string format
    data_json = json.loads(data_str) #convert to json format
    assert len(data_json) == 2, f'number of member return do not tally'

def disabled_test_get_memberdelay_member_exceed_1k(api_session):
    playload = [
                    {"MemberID":220175,"CompanyID":2395} 
                ] * 1001
    response=call_api(api_session,playload)
    # validate http status code
    assert response.status_code == 200, f'expected status code 200 but getting {response.status_code}'

    #validate response error
    assert response.json()['responseMessage'] == 'Maximum 1000 members allowed per request.' , f'wrong error message'



    # continue with /api/member/getmemberscorebyupdatedrange