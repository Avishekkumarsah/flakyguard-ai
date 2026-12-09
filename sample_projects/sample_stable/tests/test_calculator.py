from calculator import add, subtract, multiply

def test_add_positive_numbers():
    assert add(2, 3) == 5

def test_subtract_positive_numbers():
    assert subtract(10, 4) == 6

def test_multiply_numbers():
    assert multiply(3, 7) == 21
