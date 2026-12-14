"""End-to-end test against the running app (docker compose up).

Run with GEOCODE=off, so that sign-ups don't call OpenStreetMap:
    GEOCODE=off docker compose up -d --build
    python -m pytest tests
It changes the database: restart with `docker compose down -v` for a fresh one.
"""
import os
import re
import uuid

import requests

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:5000")


def points():
    return {p["id"]: p for p in requests.get(BASE + "/mapPoints", timeout=10).json()}


def test_pages_load():
    for path in ["/", "/map", "/signup", "/login"]:
        r = requests.get(BASE + path, timeout=10)
        assert r.status_code == 200, path
        assert "Healthshare.io" in r.text
    assert "AIza" not in requests.get(BASE + "/map", timeout=10).text  # no Google key


def test_map_points():
    p = points()
    assert p[1]["market"] == "demand" and p[1]["name"] == "Krankenhaus am Lohmühlenpark"
    # demand minus what was already donated
    assert (p[1]["disinfectant"], p[1]["gloves"]) == ("80", "50")
    assert p[14]["market"] == "supply" and p[14]["masks"] == "500"


def test_home_shows_stats_and_leaderboard():
    html = requests.get(BASE + "/", timeout=10).text
    assert "Beispiel Logistik GmbH" in html
    assert re.search(r"Anzahl an Spendern:</dt><dd>\d+</dd>", html)


def test_signup_adds_point():
    name = "Testpraxis " + uuid.uuid4().hex[:6]
    r = requests.post(BASE + "/signup", data={
        "inputName": name, "inputInstitution": "Medizinische Einrichtung",
        "inputAdress": "Rathausmarkt 1, 20095 Hamburg", "inputAnsprechpartner": "Test Person",
        "inputTelephone": "040 000", "inputGive": "Masken", "inputAnzahlGive": "40",
    }, allow_redirects=False, timeout=20)
    assert r.status_code == 302 and r.headers["Location"].endswith("/map")
    new = [p for p in points().values() if p["name"] == name]
    assert len(new) == 1 and new[0]["masks"] == "40" and new[0]["lat"] != 0


def test_signup_rejects_bad_input():
    r = requests.post(BASE + "/signup", data={"inputName": "x"}, timeout=10)
    assert r.status_code == 400 and "alert-danger" in r.text
    r = requests.post(BASE + "/signup", data={
        "inputName": "x", "inputInstitution": "Unternehmen", "inputAdress": "y",
        "inputAnsprechpartner": "z", "inputTelephone": "1", "inputGive": "Masken",
        "inputAnzahlGive": "viele"}, timeout=10)
    assert r.status_code == 400


def test_donation_lowers_need_and_counts():
    before = points()[3]
    r = requests.get(BASE + "/delivery?id=3", timeout=10)
    assert r.status_code == 200 and "Gesundheitszentrum Altstadt" in r.text
    r = requests.post(BASE + "/delivery?id=3", data={"masks": "25"}, timeout=10)
    assert "Vielen Dank für Ihre Spende!" in r.text
    assert 'green.png' in r.text
    after = points()[3]
    assert int(after["masks"]) == int(before["masks"]) - 25


def test_delivery_rejects_companies_and_unknown_ids():
    assert requests.get(BASE + "/delivery?id=10", timeout=10).status_code == 404
    assert requests.get(BASE + "/delivery?id=99999", timeout=10).status_code == 404
    r = requests.get(BASE + "/delivery", allow_redirects=False, timeout=10)
    assert r.status_code == 302
