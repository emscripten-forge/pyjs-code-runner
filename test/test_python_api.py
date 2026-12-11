from unittest.mock import AsyncMock

import pytest
from playwright.async_api import BrowserType

from pyjs_code_runner.run import run


@pytest.mark.parametrize("backend_kwargs", [{}, {"channel": "chromium"}])
def test_browser_channel(tmp_path, monkeypatch, backend_kwargs):
    pyjs_package = tmp_path / "pyjs"
    (pyjs_package / "assets" / "wasm32").mkdir(parents=True)
    launch = AsyncMock(side_effect=RuntimeError("browser launch intercepted"))
    monkeypatch.setattr(BrowserType, "launch", launch)

    with pytest.raises(RuntimeError, match="browser launch intercepted"):
        run(
            conda_env=None,
            relocate_prefix=None,
            backend_type="browser-main",
            script="main.py",
            async_main=False,
            mounts=[],
            work_dir="/",
            cache_dir=tmp_path,
            pyjs_npm=pyjs_package,
            backend_kwargs=backend_kwargs,
        )

    launch.assert_awaited_once_with(headless=True, **backend_kwargs)
