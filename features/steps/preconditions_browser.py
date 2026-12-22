import json  # JSON library: saves console messages and network errors to files / Библиотека JSON: сохраняет сообщения консоли и ошибки сети в файлы
import sys  # System library: detects the operating system / Системная библиотека: определяет операционную систему
from pathlib import Path  # File library: creates the artifacts folder and file paths / Библиотека файлов: создаёт папку отчётов и пути к файлам

from behave import given  # BDD library: links the Given step to code / Библиотека BDD: связывает шаг Given с кодом
from playwright.sync_api import Error, ViewportSize, sync_playwright  # Browser library: opens and controls Chrome / Библиотека браузера: открывает Chrome и управляет им

ARTIFACTS = Path("artifacts")  # Artifacts folder / Папка с отчётами
CHROME_MACOS = Path("chrome_macos.sh").resolve()  # Chrome launcher for macOS / Запуск Chrome на macOS


@given("a browser is open")
def open_browser(context):
    # Create the folder if missing / Создать папку, если её ещё нет
    ARTIFACTS.mkdir(exist_ok=True)

    # Start Playwright / Запустить Playwright
    context.playwright = sync_playwright().start()
    context.add_cleanup(context.playwright.stop)

    # Allow the launcher to run: downloading may drop this permission
    # Разрешить запуск файла: при скачивании это право может пропасть
    if sys.platform == "darwin":
        CHROME_MACOS.chmod(0o755)

    # Open Google Chrome / Открыть Google Chrome
    context.browser = context.playwright.chromium.launch(
        channel="chrome",
        executable_path=CHROME_MACOS if sys.platform == "darwin" else None,
        headless=False,
    )
    context.add_cleanup(context.browser.close)

    # Record requests without response content: videos are too large
    # Записать запросы без содержимого ответов: видео слишком большие
    context.browser_context = context.browser.new_context(
        viewport=ViewportSize(width=1920, height=1080),
        record_har_path=ARTIFACTS / "network.har",
        record_har_content="omit",
    )

    context.console_messages = []  # Console messages / Сообщения консоли
    context.network_errors = []  # Request errors / Ошибки запросов

    def record_console(message):
        # Add a console message / Добавить сообщение консоли
        context.console_messages.append({
            "source": "console",
            "level": message.type,
            "text": message.text,
        })

    def record_page_error(error):
        # Add a JavaScript error / Добавить ошибку JavaScript
        context.console_messages.append({
            "source": "pageerror",
            "level": "error",
            "text": str(error),
        })

    def record_bad_response(response):
        # Add a 4xx or 5xx response with its text / Добавить ответ 4xx или 5xx с его текстом
        if response.status >= 400:
            error = {
                "error": f"{response.status} {response.request.method} {response.url}",
                "body": None,
            }
            context.network_errors.append(error)
            try:
                error["body"] = response.text()
            except (Error, UnicodeDecodeError):
                pass  # The response has no readable text / У ответа нет читаемого текста

    def record_failed_request(request):
        # ERR_ABORTED means the browser cancelled the request, not a server error
        # ERR_ABORTED — браузер сам отменил запрос, это не ошибка сервера
        if request.failure != "net::ERR_ABORTED":
            context.network_errors.append({
                "error": f"{request.failure} {request.method} {request.url}",
                "body": None,
            })

    def save_json(name, data):
        # Save data to a JSON file / Сохранить данные в файл JSON
        (ARTIFACTS / name).write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def save_artifacts():
        try:
            # Save the final screen / Сохранить последний экран
            context.page.screenshot(path=ARTIFACTS / "final_screen.png")
        finally:
            # Close the context and save HAR / Закрыть контекст и сохранить HAR
            context.browser_context.close()
            save_json("console.json", context.console_messages)
            save_json("network_errors.json", context.network_errors)

    # Create the page and listeners / Создать страницу и подключить запись
    context.page = context.browser_context.new_page()
    context.page.on("console", record_console)
    context.page.on("pageerror", record_page_error)
    context.page.on("response", record_bad_response)
    context.page.on("requestfailed", record_failed_request)

    # Save files after the scenario / Сохранить файлы после сценария
    context.add_cleanup(save_artifacts)
