import requests
import json
import re

lang = input("Выбери язык / Choose language: (R)US / (E)NG: ").strip().lower()

if lang in ("r", "rus", "к", "кгы"):
    print(
        "\nИНСТРУКЦИЯ:\n"
        "1. Открой трек на deezer с синхронизированными словами\n"
        "2. Открой DevTools в браузере (кнопка F12)\n"
        "3. Открой вкладку Network / Сеть\n"
        "4. Обнови страницу (кнопка F5)\n"
        "5. Введи в поле Filter / Фильтр - pipe.deezer.com\n"
        "6. Нажми на первую строку \"api\", найди строку \"Authorization:\"\n"
        "   и скопируй всё, что идет после слова \"Bearer\"\n"
        "   до строки \"content-type: application/json\"\n"
        "7. Вставь результат сюда\n"
    )
    token_prompt = 'Токен авторизации (без "Bearer"): '
    track_prompt = 'Введи ссылку на трек или id: '
    invalid_token_msg = 'Неправильный токен'
    expired_token_msg = 'Токен истёк. Обнови страницу и скопируй новый токен'
    empty_token_msg = 'Введен пустой токен'
    invalid_chars_msg = 'Токен содержит недопустимые символы'
    invalid_track_msg = 'Неправильная ссылка или id песни'
    saved_msg = 'Синхронизированные слова сохранены в'
else:
    if lang not in ("e", "eng"):
        print("Unknown language. Defaulting to English.\n")

    print(
        "\nINSTRUCTION:\n"
        "1. Open track on deezer with synced lyrics\n"
        "2. Open DevTools in browser (F12 key)\n"
        "3. Open the Network tab\n"
        "4. Refresh the page (F5 key)\n"
        "5. Enter in the Filter field - pipe.deezer.com\n"
        "6. Click the first \"api\" request, find the line \"Authorization:\"\n"
        "   and copy everything after the word \"Bearer\"\n"
        "   up to the line \"content-type: application/json\"\n"
        "7. Enter result here\n"
    )
    token_prompt = 'Authorization token (without "Bearer"): '
    track_prompt = 'Enter the link to the track or id: '
    invalid_token_msg = 'Invalid token'
    expired_token_msg = 'Token has expired. Refresh the page and copy the new token'
    empty_token_msg = 'An empty token was entered'
    invalid_chars_msg = 'Token contains invalid characters'
    invalid_track_msg = 'Invalid link or song ID'
    saved_msg = 'Synced lyrics saved to'

session = requests.Session()
session.headers["User-Agent"] = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/130.0.0.0 Safari/537.36"
)

while True:
    token = input(token_prompt).strip()

    if not token:
        print(empty_token_msg)
        continue

    try:
        token.encode("ascii")
    except UnicodeEncodeError:
        print(invalid_chars_msg)
        continue

    headers = {
        "authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Referer": "https://www.deezer.com/"
    }

    test_payload = {
        "operationName": "TestAuth",
        "variables": {"trackId": "1"},
        "query": (
            "query TestAuth($trackId: String!) { "
            "track(trackId: $trackId) { id } }"
        )
    }

    test_response = session.post(
        "https://pipe.deezer.com/api",
        headers=headers,
        json=test_payload
    )

    test_data = test_response.json()

    if "errors" in test_data:
        types = [err.get("type") for err in test_data["errors"]]

        if "JwtTokenInvalidError" in types:
            print(invalid_token_msg)
            continue

        if "JwtTokenExpiredError" in types:
            print(expired_token_msg)
            continue

    break

while True:
    track_input = input(track_prompt).strip()
    match = re.search(r"\d+", track_input)

    if not match:
        print(invalid_track_msg)
        continue

    track_id = match.group()

    payload = {
        "operationName": "GetLyrics",
        "variables": {"trackId": track_id},
        "query": (
            "query GetLyrics($trackId: String!) { "
            "track(trackId: $trackId) { "
            "lyrics { synchronizedLines { "
            "lrcTimestamp line } } } }"
        )
    }

    response = session.post(
        "https://pipe.deezer.com/api",
        headers=headers,
        json=payload
    )

    data = response.json()

    if "errors" in data:
        types = [err.get("type") for err in data["errors"]]
        if "TrackNotFoundError" in types:
            print(invalid_track_msg)
            continue

    track = data.get("data", {}).get("track")
    if track is None:
        print(invalid_track_msg)
        continue

    lyrics = track.get("lyrics")
    if lyrics is None:
        print(invalid_track_msg)
        continue

    break

lines = lyrics["synchronizedLines"]

filename = f"Synced lyrics {track_id}.txt"

with open(filename, "w", encoding="utf-8") as f:
    for item in lines:
        f.write(f'{item["lrcTimestamp"]} {item["line"]}\n')

print(f'\n{saved_msg} "{filename}"')

input("\nPress Enter to exit...")