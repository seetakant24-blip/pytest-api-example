from jsonschema import validate
import pytest
import schemas
import api_helpers
from hamcrest import assert_that, contains_string, is_

'''
Test 1: Validate response matches the expected pet schema defined in schemas.py
Fix: The schema in schemas.py had "name" typed as "integer" instead of "string"
'''
def test_pet_schema():
    test_endpoint = "/pets/1"

    response = api_helpers.get_api_data(test_endpoint)

    assert response.status_code == 200

    # Validate the response schema against the defined schema in schemas.py
    validate(instance=response.json(), schema=schemas.pet)

'''
Test 2: Find pets by status — parameterized for all available statuses
Validates response code, status property, and schema for each object
'''
@pytest.mark.parametrize("status", [("available"), ("sold"), ("pending")])
def test_find_by_status_200(status):
    test_endpoint = "/pets/findByStatus"
    params = {
        "status": status
    }

    response = api_helpers.get_api_data(test_endpoint, params)

    # Validate the appropriate response code
    assert response.status_code == 200

    pets = response.json()

    # Validate each pet in the response
    for pet in pets:
        # Validate the 'status' property matches the expected status
        assert_that(pet['status'], is_(status))

        # Validate the schema for each object in the response
        validate(instance=pet, schema=schemas.pet)

'''
Test 3: Validate 404 response for non-existent pet IDs
Parameterized for edge cases: non-existent ID, negative ID, large ID
'''
@pytest.mark.parametrize("pet_id", [999, -1, 9999999])
def test_get_by_id_404(pet_id):
    test_endpoint = f"/pets/{pet_id}"

    response = api_helpers.get_api_data(test_endpoint)

    # Validate 404 response code
    assert response.status_code == 404