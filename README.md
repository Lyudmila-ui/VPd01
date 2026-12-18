# VPd01

## Ручные HTTP-запросы

Для запуска из свежего клона понадобится Python 3.10 или новее. В каталоге `VPd01` подготовьте окружение:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Запустите интерактивное меню:

```bash
.venv/bin/python -m dog_api
```

- `1` — GET по URL. Выводит HTTP-статус и тело ответа.
- `2` — Страна. Запрашивает название и столицу по коду, например `JP` или `JPN`, через REST Countries v3.1. Поставщик отключил эту версию API, поэтому сейчас пункт сообщает о недоступности данных.
- `3` — Случайная собака. Выводит ссылку на изображение с Dog CEO.
- `0` — Выход.

Для одиночного запроса передайте полный URL или путь относительно `https://dog.ceo`. Для POST введите JSON одной строкой или нажмите Enter, чтобы отправить запрос с пустым телом.

```bash
.venv/bin/python -m dog_api /api/breeds/list/all
.venv/bin/python -m dog_api --method POST /api/breeds/list/all
```

[Документация Dog CEO API](https://dog.ceo/dog-api/documentation/random) · [Отключение старых версий REST Countries](https://restcountries.com/docs/countries/legacy-api-deprecation)
