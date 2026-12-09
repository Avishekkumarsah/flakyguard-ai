import os
import random
import time
from service import UserService

def test_service_login_valid():
    service = UserService()
    assert service.login("test_user") is True

def test_flaky_network_request():
    """
    Simulates a flaky network test that fails intermittently (approx 40% of the time)
    due to simulated transient connection timeout.
    """
    # Track state in a temporary counter or pseudo-random seed
    simulated_latency = random.uniform(0.1, 1.2)
    time.sleep(0.02)
    if simulated_latency > 0.7:
        assert False, f"Timeout: Connection to auth service timed out after {simulated_latency:.2f}s (deadline: 0.70s)"
    assert True

def test_service_logout():
    service = UserService()
    service.login("test_user")
    assert service.logout("test_user") is True
