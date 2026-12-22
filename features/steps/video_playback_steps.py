import re  # Pattern library: checks the search page URL / Библиотека шаблонов: проверяет адрес страницы поиска
import time  # Time library: limits the playback wait / Библиотека времени: ограничивает ожидание видео

from behave import given, when, then  # BDD library: links scenario steps to code / Библиотека BDD: связывает шаги сценария с кодом
from dotenv import dotenv_values  # Settings library: reads .env / Библиотека настроек: читает .env
from playwright.sync_api import expect  # Browser library: checks elements on the page / Библиотека браузера: проверяет элементы на странице

TIMEOUT = 15000  # Element timeout, ms / Ожидание элемента, мс
PLAYBACK_TIMEOUT = 40  # Playback timeout, s / Ожидание воспроизведения, с


def read_playback_time(page):  # Read the player timer / Прочитать таймер плеера
    player = page.get_by_test_id("player-overlay")
    # Move the mouse to keep controls visible / Сдвинуть мышь, чтобы панель плеера не скрылась
    player.hover(position={"x": 300, "y": 300})
    player.hover(position={"x": 320, "y": 300})

    text = page.get_by_test_id("time-display").inner_text()  # For example, 00:06/05:54 / Например, 00:06/05:54
    seconds = 0
    for part in text.split("/")[0].strip().split(":"):
        seconds = seconds * 60 + int(part)  # Convert to seconds / Перевести в секунды
    return seconds


def capture_frame(page):  # Capture the frame centre without controls / Снять центр кадра без кнопок
    box = page.get_by_test_id("player-overlay").bounding_box()
    return page.screenshot(clip={
        "x": box["x"] + box["width"] * 0.25,
        "y": box["y"] + box["height"] * 0.3,
        "width": box["width"] * 0.5,
        "height": box["height"] * 0.4,
    })


@given("the DeoVR home page is open")  # Precondition: home page / Предусловие: главная страница
def open_home_page(context):
    context.settings = dotenv_values()  # Read settings from .env / Прочитать настройки из .env
    assert context.settings, "No .env file: copy .env.example to .env"

    context.page.goto(context.settings["BASE_URL"])  # Open the website / Открыть сайт

    expect(
        context.page.get_by_role("heading", name="VR Videos", exact=True)
    ).to_be_visible(timeout=TIMEOUT)  # Check the home page is loaded / Проверить загрузку главной


@when("a search for the video is submitted")  # Action: search / Действие: поиск
def submit_search(context):
    search = context.page.get_by_placeholder("I'm looking for...")
    search.fill(context.settings["SEARCH_QUERY"])  # Enter the query / Ввести запрос
    search.press("Enter")  # Submit the query / Отправить запрос


@then("the free video should be in the search results")  # Result: video found / Результат: видео найдено
def check_search_result(context):
    title = context.settings["VIDEO_TITLE"]  # Take the title from settings / Взять название из настроек

    expect(context.page).to_have_url(
        re.compile(r"/search\?q="), timeout=TIMEOUT
    )  # Check the results page / Проверить страницу результатов

    context.video_card = context.page.get_by_role("article").filter(
        has=context.page.get_by_role("heading", name=title, exact=True)
    )  # Find the video card / Найти карточку видео
    expect(context.video_card).to_be_visible(timeout=TIMEOUT)

    expect(
        context.video_card.get_by_role("link", name="Premium video")
    ).to_have_count(0)  # Make sure the video is free / Убедиться, что видео бесплатное


@when("the video is opened from the search results")  # Action: open the video / Действие: открыть видео
def open_video(context):
    title = context.settings["VIDEO_TITLE"]
    context.video_card.get_by_role("heading", name=title, exact=True).get_by_role(
        "link"
    ).click()  # Click the title / Нажать на название


@then("the page of this video should be open")  # Result: video page / Результат: страница видео
def check_video_page(context):
    title = context.settings["VIDEO_TITLE"]
    expect(
        context.page.get_by_role("heading", name=title, exact=True, level=1)
    ).to_be_visible(timeout=TIMEOUT)  # Check the title / Проверить название

    expect(
        context.page.get_by_test_id("first-play-btn")
    ).to_be_visible(timeout=TIMEOUT)  # Check the Play button / Проверить кнопку Play


@when("the Play button is clicked")  # Action: start the video / Действие: запуск видео
def click_play(context):
    context.page.get_by_test_id("first-play-btn").click()  # Click Play / Нажать Play


@then("the player should switch to the playing state")  # Result: player is running / Результат: плеер запущен
def check_playing_state(context):
    expect(
        context.page.get_by_test_id("play-pause-btn")
    ).to_have_attribute("title", "Pause", timeout=TIMEOUT)  # Play became Pause / Play сменилась на Pause


@then("the playback time should advance by at least {seconds:d} seconds")  # Result: time advances / Результат: время идёт
def check_time_advances(context, seconds):
    context.first_frame = capture_frame(context.page)  # Remember the frame / Запомнить кадр
    start = current = read_playback_time(context.page)  # Remember the time / Запомнить время

    deadline = time.monotonic() + PLAYBACK_TIMEOUT
    while current - start < seconds and time.monotonic() < deadline:
        context.page.wait_for_timeout(500)  # Wait and read again / Подождать и прочитать снова
        current = read_playback_time(context.page)

    assert current - start >= seconds, (
        f"Playback time did not advance: {start}s -> {current}s"
    )  # Check the time progress / Проверить ход времени


@then("the picture in the player should change")  # Result: the frame changed / Результат: кадр сменился
def check_picture_changes(context):
    assert capture_frame(context.page) != context.first_frame, (
        "The picture in the player is frozen"
    )  # Compare the frames / Сравнить кадры


@then("all network requests should complete without errors")  # Result: no network errors / Результат: нет ошибок сети
def check_network(context):
    assert not context.network_errors, (
        "Failed requests:\n" + "\n".join(item["error"] for item in context.network_errors)
    )  # Check 4xx, 5xx and connection failures / Проверить 4xx, 5xx и обрывы
