# Healthshare.io – Sharing is caring!

A web app that connects companies that have spare protective equipment
(disinfectant, gloves, masks) with medical institutions nearby that need it.

> **This is a slightly improved version of the original prototype** from the
> [#WirVsVirus hackathon](https://devpost.com/software/healthshare-io) of the
> German federal government (20–22 March 2020), built by a team of five in one
> weekend. There is a [two-minute video](https://www.youtube.com/watch?v=srgAztOoIwk)
> from the hackathon.

![The map with medical institutions (M) and companies (C) in Hamburg; a hospital's pop-up shows what it still needs](docs/map.png)

## Idea

In March 2020, doctors' practices and hospitals ran out of protective
equipment, while many companies had stock they didn't need for the moment:
offices were empty, hairdressers and tattoo studios closed, production slowed
down. Healthshare.io brings the two together:

1. A company signs up and sees on a map which medical institutions in its
   region need what.
2. It clicks an institution, chooses how much it gives and donates.
3. Traffic lights track the donation: contribution, shipping, receipt.

Medical institutions sign up the same way and state their needs. The home
page shows how much has been donated and which companies gave the most.

![The home page with statistics and the leaderboard](docs/home.png)

## Run it

You need [Docker](https://www.docker.com/).

```
docker compose up -d
```

Then open http://localhost:5000. The first start takes a minute while MySQL
loads the example data. `docker compose down -v` stops everything and
deletes the data, so the next start begins fresh.

New sign-ups are placed on the map by looking up their address on
[OpenStreetMap Nominatim](https://nominatim.org/). To keep addresses on your
computer, start with `GEOCODE=off docker compose up -d`; new sign-ups then
appear in the centre of Hamburg.

There is no real login, as in 2020: you are the demo company
*Beispiel Logistik GmbH* ("Hallo, Satoshi Nakamoto"), and donations are booked
for it.

### Without Docker

With Python 3.10 or newer and a MySQL database loaded from
`db/healthshare.sql`:

```
pip install -r requirements.txt
DB_HOST=127.0.0.1 DB_USER=... DB_PASSWORD=... DB_NAME=... python app.py
```

### Test

```
GEOCODE=off docker compose up -d --build
pip install pytest requests
python -m pytest tests
```

The tests use the running app: they load every page, sign up an institution,
donate and check that the map shows the lower need.

## Changes from the 2020 original

The pages, texts, colours, logo, traffic lights and database tables are the
2020 originals. What changed:

* **Map.** The map used Google Maps with our API key written into the page.
  It now uses [Leaflet](https://leafletjs.com/) and OpenStreetMap, which need
  no key. Red pins are medical institutions (M), blue ones companies (C), as
  before. The home page shows a small live map instead of a screenshot.
* **Companies on the map.** Companies were shown as needing nothing; the
  code for their offers referred to a variable that didn't exist. Their
  pop-up now says what they offer.
* **Donating works.** "Jetzt spenden!" only switched the traffic lights, and
  the donation page always named the same hospital with fixed numbers. It now
  shows the institution you clicked and its open needs, saves the donation
  and lowers the need on the map.
* **Statistics and leaderboard** were fixed numbers with the logos of real
  companies. They are now counted from the donations in the database.
* **Sign-up.** New entries landed at 0° N 0° E (in the Atlantic), and
  disinfectant was saved as `disinfectants`, so it never showed up. Sign-ups
  now get coordinates from their address. Medical institutions can state a
  need ("Ich brauche"), companies an offer ("Ich gebe"). Missing or invalid
  fields give a message instead of a server error.
* **Database.** Credentials come from environment variables instead of
  placeholders in `app.py`. Each request opens its own connection; the single
  connection of 2020 broke after MySQL closed it. Queries use parameters
  instead of building SQL from strings.
* **Example data.** The institutions were real hospitals, practices and
  companies in Hamburg, with famous people as contacts. They are now made up;
  the addresses are real streets. Some example donations fill the leaderboard.
* **Pages.** All pages share one layout. Links no longer point to
  `localhost:5000`, so the app works on any address. The empty profile and
  deliveries pages, unused scripts and a copy of jQuery are gone. The login
  form is still a mock, but no longer puts the password into the address bar.
* **Docker.** `docker compose up` starts MySQL with the example data and the
  app (gunicorn instead of Flask's development server).
* **Tests** in `tests/`.

![The map as it looked at the hackathon in March 2020, with Google Maps](docs/map-2020.png)

*The map at the hackathon in March 2020.*

## Repository layout

```
app.py              Flask app: pages, sign-up, donations, /mapPoints (JSON for the map)
templates/          pages (Jinja): base layout, home, map, sign-up, donation, login
static/js/map.js    the Leaflet map, used on the map page and the home page
static/css/         one stylesheet on top of Bootstrap 3
static/img/         logo and traffic lights
db/healthshare.sql  tables and example data
tests/              end-to-end tests against the running app
```

## License

The 2020 README said the prototype is open source, without naming a license.
Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright)
contributors. The 2020 screenshot shows Google Maps (© Google).
