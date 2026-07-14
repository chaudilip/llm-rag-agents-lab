"""
Exercise 3: API client (requests)
====================================

What this teaches:
    Calling a real HTTP JSON API with the `requests` library: building a
    GET request with query params, setting a timeout, checking the status
    code, and parsing the JSON body. If you've used `fetch()` or `axios` in
    the MERN stack, this is the same shape of work -- just synchronous
    (no `await`, no Promises: `requests.get(...)` blocks until the response
    arrives and just returns the result).

    We use Open-Meteo (https://open-meteo.com) because it needs NO API key
    and NO signup -- you can call it the moment you have internet access.

How to run it:
    python phase-01-python-for-data/exercises/03_api_client.py

What success looks like:
    Prints the current temperature for Mumbai, India (the coordinates used
    below), then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement `get_current_temperature`
      first; read its docstring for the exact URL (Uniform Resource Locator)
      and JSON shape.
    - No internet connection / the self-check hangs or raises a connection
      error -> this exercise needs network access, unlike 01, 02, and 04.
      If you're offline, set an environment variable to skip the live call
      and still see the rest of the file's logic exercised:
          PowerShell:  $env:SKIP_NETWORK_TESTS = "1"
      then re-run the script. You'll see "Skipping live API call" instead
      of a live temperature, and the script will still print
      "All checks passed!" (the skip itself is the expected, passing
      outcome when offline).
    - `requests.exceptions.Timeout` -> Open-Meteo is slow or unreachable;
      the function should let this propagate (don't swallow it silently),
      since a caller needs to know the request didn't complete.
    - `requests.exceptions.HTTPError` after `raise_for_status()` -> the API
      returned a 4xx/5xx status. Check the URL/params are exactly as
      specified in the docstring below.
"""

import os

import requests

# Mumbai, India -- no API key needed for Open-Meteo's free "current weather"
# endpoint.
LATITUDE = 19.07
LONGITUDE = 72.87
BASE_URL = "https://api.open-meteo.com/v1/forecast"


def get_current_temperature(latitude: float, longitude: float, timeout: float = 10) -> float:
    """
    TODO 1: Call the Open-Meteo forecast endpoint and return the current
    temperature (in Celsius) as a float.

    Rules:
      - GET `BASE_URL` with query params:
            {"latitude": latitude, "longitude": longitude, "current_weather": True}
        Pass these via `requests.get(url, params=...)` -- let `requests`
        build the query string; don't hand-build it yourself (this is the
        `requests` equivalent of `axios.get(url, { params })`).
      - Pass `timeout=timeout` to `requests.get()`. Without a timeout, a
        hung connection could block forever -- always set one for
        real-world API calls.
      - Call `response.raise_for_status()` before touching the body. This
        raises `requests.exceptions.HTTPError` for 4xx/5xx responses
        instead of letting you silently parse an error page as if it were
        data (like checking `response.ok` in `fetch`, but as an exception).
      - Parse the JSON body with `response.json()`. The shape looks like:
            {"current_weather": {"temperature": 28.4, ...}, ...}
        Return `body["current_weather"]["temperature"]` as a float.

    Hints:
      - `requests.get(url, params=params, timeout=timeout)` is the whole
        call -- `params` handles URL-encoding for you.
    """
    raise NotImplementedError(
        "TODO 1: implement get_current_temperature using requests.get, "
        "raise_for_status, and response.json()"
    )


if __name__ == "__main__":
    print("=== API client self-check ===\n")

    if os.environ.get("SKIP_NETWORK_TESTS"):
        print("SKIP_NETWORK_TESTS is set -- skipping live API call (offline mode).")
        print("\nAll checks passed!")
    else:
        temperature = get_current_temperature(LATITUDE, LONGITUDE)
        print(f"Current temperature in Mumbai: {temperature}°C")

        assert isinstance(temperature, float), (
            f"Expected a float, got {type(temperature).__name__}: {temperature!r}"
        )
        # A generous sanity range, not a strict forecast check -- this just
        # catches "parsed the wrong field" bugs (e.g. returning humidity or
        # wind speed by mistake), not weather itself.
        assert -10.0 < temperature < 55.0, (
            f"Temperature {temperature} is outside a plausible range -- "
            "double-check you're reading current_weather.temperature"
        )
        print("OK temperature is a float in a plausible range")

        print("\nAll checks passed!")
