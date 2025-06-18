from pathlib import Path

import webview

from api import Api

WEB_DIR = Path(__file__).parent / "web"


def main():
    api = Api()
    window = webview.create_window(
        "Звіти КМП",
        str(WEB_DIR / "index.html"),
        js_api=api,
        width=900,
        height=600,
    )
    api.set_window(window)
    window.events.loaded += api.on_loaded
    webview.start()


if __name__ == "__main__":
    main()
