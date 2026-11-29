from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_dashboard_starts_without_errors() -> None:
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path)).run(timeout=30)
    assert not app.exception


def test_dashboard_filters_and_percentage_units():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run(timeout=30)
    app.selectbox[0].select('At risk').run()
    app.slider[0].set_value(200).run()
    assert not app.exception
    if app.checkbox:
        app.checkbox[0].uncheck().run()
        assert not app.exception
    # Display is scaled to percent rather than showing 0.5 as 0.5%.
    returns = next(frame.value for frame in app.dataframe if 'return_unit_rate' in frame.value.columns)
    assert returns.return_unit_rate.max() > 1
    assert returns.return_unit_rate.max() <= 100
