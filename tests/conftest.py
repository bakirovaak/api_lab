import pytest
from fastapi.testclient import TestClient

from app import data
from app.main import app


class LoggingClient(TestClient):
    """TestClient, который печатает каждый запрос/ответ -> попадает в HTML-отчёт."""

    def request(self, method, url, **kwargs):
        resp = super().request(method, url, **kwargs)
        print(f"REQUEST : {method} {url}")
        if "json" in kwargs:
            print(f"BODY    : {kwargs['json']}")
        print(f"STATUS  : {resp.status_code}")
        print(f"RESPONSE: {resp.text}")
        return resp


@pytest.fixture(autouse=True)
def _reset_data():
    """Перед каждым тестом данные магазина возвращаются к исходным."""
    data.reset()
    yield


@pytest.fixture
def client():
    # raise_server_exceptions=False -> 500 приходит как ответ, а не падает в тесте
    return LoggingClient(app, raise_server_exceptions=False)


# ---------- оформление HTML-отчёта (pytest-html) ----------
def pytest_html_report_title(report):
    report.title = "Отчёт тестирования: API магазина ноутбуков"


def pytest_html_results_table_header(cells):
    cells.insert(2, "<th>Описание теста</th>")


def pytest_html_results_table_row(report, cells):
    cells.insert(2, f"<td>{getattr(report, 'description', '')}</td>")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    report.description = (item.function.__doc__ or "").strip()
