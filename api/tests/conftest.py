import os

import pytest

os.environ["MONGO_URI"] = "mongodb://localhost:27017/testdb"
os.environ["API_KEY"] = "fake_test_key"
os.environ["REDIS_HOST"] = "localhost"
os.environ["REDIS_PORT"] = "6379"
os.environ["REDIS_DB"] = "0"
os.environ["REDIS_PASSWORD"] = "test_password"
os.environ["REDIS_URI"] = "redis://:test_password@localhost:6379/0"
os.environ["RABBITMQ_URI"] = "amqp://guest:guest@localhost:5672/"
os.environ["RESEND_API_KEY"] = "re_test_1234567890abcdef"


@pytest.fixture(autouse=True, scope="session")
def setup_test_env():
    pass
