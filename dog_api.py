import argparse
import json
from urllib.parse import urlsplit

import requests

import http_client


BASE_URL = "https://dog.ceo"
DEFAULT_PATH = "/api/breeds/image/random"
RANDOM_DOG_URL = f"{BASE_URL}{DEFAULT_PATH}"
COUNTRY_URL = "https://restcountries.com/v3.1/alpha"


def get_url(target: str) -> str:
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        if parts.scheme in {"http", "https"} and parts.hostname:
            return target
        raise ValueError("Введите полный URL с http:// или https://.")
    return f"{BASE_URL}/{target.lstrip('/')}"


def show_response(method, request, target, **options):
    try:
        response = request(get_url(target), **options)
    except requests.HTTPError as error:
        response = error.response

    print(f"{method} {response.url}")
    print(f"HTTP {response.status_code} {response.reason}")
    try:
        body = response.json()
    except requests.exceptions.JSONDecodeError:
        print(response.text)
    else:
        print(json.dumps(body, ensure_ascii=False, indent=2))
    return 0 if response.ok else 1


def get_request(target: str | None = None) -> int:
    if target is None:
        target = input(f"Введите URL [Enter — {RANDOM_DOG_URL}]: ").strip()
    return show_response("GET", http_client.get, target or DEFAULT_PATH)


def post_request(target: str | None = None) -> int:
    if target is None:
        target = input("Путь или URL: ").strip()
    if not target:
        print("Укажите путь или URL для POST.")
        return 1

    body = input("Тело JSON (Enter — пустое тело): ").strip()
    if not body:
        return show_response("POST", http_client.post, target)
    try:
        json.loads(body)
    except json.JSONDecodeError as error:
        print(f"Некорректный JSON: позиция {error.pos + 1}.")
        return 1
    return show_response(
        "POST", http_client.post, target,
        data=body.encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )


def country_request() -> int:
    code = input("Введите двух- или трёхбуквенный код страны (например, JP): ").strip()
    if len(code) not in (2, 3) or not code.isascii() or not code.isalpha():
        print("Код страны должен содержать две или три латинские буквы.")
        return 1

    code = code.upper()
    try:
        response = http_client.get(f"{COUNTRY_URL}/{code}", params={"fields": "name,capital"})
    except requests.HTTPError as error:
        if error.response is None or error.response.status_code != 404:
            raise
        print(f"Страна с кодом {code} не найдена.")
        return 1

    data = response.json()
    if isinstance(data, list) and len(data) == 1:
        data = data[0]
    match data:
        case {"errors": [{"code": "countries.version_deprecated"}, *_]}:
            print("REST Countries отключил API v3.1. Данные о странах недоступны.")
            return 1
        case {"name": {"common": str(name)}, "capital": list(capitals)} if all(
            isinstance(capital, str) for capital in capitals
        ):
            print(f"Страна: {name}")
            print(f"Столица: {', '.join(capitals) or 'нет данных'}")
            return 0
        case _:
            print(f"REST Countries вернул неожиданный ответ для кода {code}.")
            return 1


def random_dog_request() -> int:
    response = http_client.get(RANDOM_DOG_URL)
    match response.json():
        case {"status": "success", "message": str(image_url)} if image_url.startswith("https://"):
            print(f"Ссылка на изображение: {image_url}")
            return 0
        case _:
            print("Dog CEO не вернул ссылку на изображение.")
            return 1


def run_action(action, *args) -> int:
    try:
        return action(*args)
    except requests.exceptions.JSONDecodeError:
        print("Сервис вернул некорректный JSON.")
    except (ValueError, requests.RequestException) as error:
        print(f"Ошибка запроса: {error}")
    return 1


def main() -> int:
    methods = {"GET": get_request, "POST": post_request}
    actions = {"1": get_request, "2": country_request, "3": random_dog_request}
    parser = argparse.ArgumentParser(description="Ручные HTTP-запросы")
    parser.add_argument("target", nargs="?", help="Путь API или полный URL")
    parser.add_argument("--method", type=str.upper, choices=methods, help="Метод запроса")
    args = parser.parse_args()

    try:
        if args.method or args.target is not None:
            return run_action(methods[args.method or "GET"], args.target)

        while True:
            print("\n1 — GET по URL\n2 — Страна\n3 — Случайная собака\n0 — Выход")
            choice = input("Выберите пункт: ").strip()
            if choice == "0":
                return 0
            if choice in actions:
                run_action(actions[choice])
            else:
                print("Введите 1, 2, 3 или 0.")
    except (EOFError, KeyboardInterrupt):
        print()
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
