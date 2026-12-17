import hashlib
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from sample_api.server import running_api
from services.orders import OrdersService
from utilities.evidence import save_evidence
from utilities.logger import scenario_logger


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    if report.failed:
        item.api_failed = True


@pytest.fixture(scope="session")
def playwright_driver():
    with sync_playwright() as driver:
        yield driver


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "orders.db"


@pytest.fixture
def orders(request, db_path, playwright_driver):
    key = hashlib.sha256(request.node.nodeid.encode()).hexdigest()[:10]
    folder = Path(request.config.rootpath) / "artifacts" / f"{request.node.originalname}-{key}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "response.png").unlink(missing_ok=True)
    with running_api(db_path) as url, scenario_logger(folder) as logger:
        logger.info("Scenario %s", request.node.nodeid)
        api = playwright_driver.request.new_context(base_url=url)
        service = OrdersService(api, logger)
        try:
            yield service
        finally:
            api.dispose()
            mode = request.config.getoption("--screenshots")
            capture = mode == "always" or (
                mode == "failure" and getattr(request.node, "api_failed", False)
            )
            save_evidence(folder, service.history, playwright_driver, capture, logger)
