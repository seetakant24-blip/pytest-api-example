from jsonschema import validate
import pytest
import schemas
import api_helpers
from hamcrest import assert_that, contains_string, is_

'''
Fixture: Creates a unique order before each test run by:
1) POST a new pet
2) POST an order for that pet
Returns the order_id and pet_id for use in the test
'''
@pytest.fixture
def create_order():
    import random
    pet_id = random.randint(1000, 99999)

    # Create a new pet that is available for ordering
    new_pet = {
        "id": pet_id,
        "name": f"testpet_{pet_id}",
        "type": "dog",
        "status": "available"
    }
    pet_response = api_helpers.post_api_data("/pets/", new_pet)
    assert pet_response.status_code == 201

    # Place an order for the pet
    order_data = {
        "pet_id": pet_id
    }
    order_response = api_helpers.post_api_data("/store/order", order_data)
    assert order_response.status_code == 201

    order = order_response.json()

    # Validate the order response schema
    validate(instance=order, schema=schemas.order)

    return {"order_id": order["id"], "pet_id": pet_id}

'''
Test: PATCH /store/order/{order_id}
- Uses fixture to create unique test data
- Updates the order status to 'sold'
- Validates response code and success message
'''
def test_patch_order_by_id(create_order):
    order_id = create_order["order_id"]

    # PATCH the order status to 'sold'
    patch_data = {
        "status": "sold"
    }
    response = api_helpers.patch_api_data(f"/store/order/{order_id}", patch_data)

    # Validate the response code
    assert response.status_code == 200

    # Validate the response message
    response_data = response.json()
    assert_that(response_data["message"], is_("Order and pet status updated successfully"))

    # Verify the pet status was updated by fetching the pet
    pet_id = create_order["pet_id"]
    pet_response = api_helpers.get_api_data(f"/pets/{pet_id}")
    assert pet_response.status_code == 200
    assert_that(pet_response.json()["status"], is_("sold"))
