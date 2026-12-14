# AGENTS.md

Notes for working on this repository: a prototype from the #WirVsVirus
hackathon (March 2020), brought back to a working state in 2026. Keep changes
small and keep the 2020 look (light turquoise bar, Bootstrap 3, German texts).

## Architecture

* `app.py` is the whole back end (Flask). Routes: `/` (home with statistics
  and leaderboard), `/map`, `/mapPoints` (JSON for the map), `/signup`,
  `/delivery?id=` (donate to one medical institution), `/login` (mock).
* `query()` opens a new MySQL connection per statement. Settings come from
  `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`.
* Data model (`db/healthshare.sql`): `tbl_institutions` (type `medical` or
  `company`), `tbl_demand` (needs of medical institutions), `tbl_supply`
  (amounts companies offer or gave), `tbl_deliveries` (a supply row given
  against a demand row). Object types are `disinfectant`, `gloves`, `masks`.
* Open need = demand minus delivered supply (`needs()`); open offer = supply
  rows without a delivery (`offers()`). The home page counts deliveries.
* There is no real login. `DEMO_DONOR_ID` (default 10, *Beispiel Logistik
  GmbH*) is the logged-in company; its contact is shown in the navbar.
* `static/js/map.js` draws the Leaflet map from `/mapPoints`; the home page
  uses it with `{preview: true}` (no popups, no dragging).

## Gotchas

* **Geocoding.** Sign-ups call OpenStreetMap Nominatim unless `GEOCODE=off`.
  Use `GEOCODE=off` for tests so no addresses leave the machine. Nominatim
  needs a User-Agent and allows about one request per second.
* **Seed data only loads on an empty volume.** After changing
  `db/healthshare.sql`, run `docker compose down -v`.
* **Leaflet CSS loads after ours** (it sits in the `head` block), so override
  Leaflet styles with a more specific selector (`.leaflet-container ...`).
* **No real names in example data.** The 2020 data used real institutions
  and famous people as contacts; keep it made up.
* The tests change the database; reset it with `docker compose down -v`.

## Checking a change

```
GEOCODE=off docker compose up -d --build
python -m pytest tests
```

Then look at `/`, `/map` (click a red pin, "JETZT HELFEN!") and donate.
