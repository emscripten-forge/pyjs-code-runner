from enum import Enum
import textwrap


class BackendFamilyType(str, Enum):
    browser = "browser"
    node = "node"


class BackendType(str, Enum):
    browser_main = "browser-main"
    browser_worker = "browser-worker"
    node = "node"


class BrowserType(str, Enum):
    """Browser engines available via playwright.

    `webkit` is playwright's build of WebKit, the engine behind Safari.
    """

    chromium = "chromium"
    firefox = "firefox"
    webkit = "webkit"


async def launch_browser(
    playwright, browser, headless, slow_mo=None, channel=None, args=None
):
    """Launch `browser` (a BrowserType or its name) with playwright."""
    browser = BrowserType(browser)
    launcher = getattr(playwright, browser.value)
    kwargs = dict(headless=headless)
    if slow_mo is not None:
        kwargs["slow_mo"] = slow_mo
    if channel is not None:
        kwargs["channel"] = channel
    if args is not None:
        kwargs["args"] = args
    try:
        return await launcher.launch(**kwargs)
    except Exception as e:
        if "Executable doesn't exist" in str(e):
            raise RuntimeError(
                f"playwright browser `{browser.value}` is not installed, "
                f"install it with:\n\n    playwright install {browser.value}\n"
            ) from e
        raise


def get_backend_type_family(backend):
    if backend == BackendType.node:
        return BackendFamilyType.node
    else:
        return BackendFamilyType.browser


def ensure_playwright_imports():
    try:
        import playwright
    except ModuleNotFoundError as e:
        msg = """\n
            pyjs-code-runner error: 

                * Cannot import playwright!

            To use the browser-{worker/main} backends `playwright` needs to be installed.

            Install playwight with:

                * conda:

                    conda install -c microsoft playwright
                    playwright install

                * mamba:

                    mamba install -c microsoft playwright
                    playwright install

                * micromamba:

                    micromamb install -c microsoft playwright
                    playwright install

                * pip:

                    python -m pip install playwright
                    playwright install



        """
        raise ModuleNotFoundError(textwrap.dedent(msg))


def get_backend_cls(backend_type):
    if backend_type == BackendType.node:
        raise RuntimeError("the node backend is not supported: use browser-main or browser-worker")
    ensure_playwright_imports()
    from .browser import BrowserMainBackend, BrowserWorkerBackend

    if backend_type == BackendType.browser_main:
        return BrowserMainBackend
    return BrowserWorkerBackend
