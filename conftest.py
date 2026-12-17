def pytest_addoption(parser):
    parser.addoption("--screenshots", choices=("always", "failure", "off"),
                     default="failure", help="Capture a rendered API report")
