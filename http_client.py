import requests


def get(url, params=None, timeout=10):
    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    return response


def post(url, data=None, headers=None, timeout=10):
    response = requests.post(url, data=data, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response
