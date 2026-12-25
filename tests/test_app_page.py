"""Drive the Streamlit page itself, without a browser or network."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py"


@pytest.fixture
def page():
    return AppTest.from_file(str(APP), default_timeout=60).run()


def slider(page, label):
    return next(item for item in page.slider if item.label == label)


def test_page_survives_a_wacc_close_to_terminal_growth(page):
    slider(page, "WACC").set_value(0.04).run()

    assert [error.value for error in page.exception] == []
