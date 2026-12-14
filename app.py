"""Healthshare.io: companies donate protective equipment to medical
institutions nearby. Flask app with a MySQL database.

Settings come from environment variables (see README):
DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, GEOCODE, DEMO_DONOR_ID.
"""
import os

import mysql.connector
import requests
from flask import Flask, abort, jsonify, redirect, render_template, request

app = Flask(__name__)
app.json.sort_keys = False
app.json.ensure_ascii = False

DB = dict(
    host=os.environ.get("DB_HOST", "127.0.0.1"),
    port=int(os.environ.get("DB_PORT", "3306")),
    user=os.environ.get("DB_USER", "healthshare"),
    password=os.environ.get("DB_PASSWORD", "healthshare"),
    database=os.environ.get("DB_NAME", "healthshare"),
)

# "nominatim" looks up the coordinates of new sign-ups on OpenStreetMap.
# "off" puts them in the centre of Hamburg instead (used by the tests).
GEOCODE = os.environ.get("GEOCODE", "nominatim")
HAMBURG = (53.5511, 9.9937)

# There is no real login. Donations are booked for this company, which the
# navigation bar greets as the logged-in user.
DEMO_DONOR_ID = int(os.environ.get("DEMO_DONOR_ID", "10"))

# Form labels -> values in the database
OBJECTTYPES = {"Desinfektionsmittel": "disinfectant", "Masken": "masks", "Handschuhe": "gloves"}
INSTITUTIONTYPES = {"Medizinische Einrichtung": "medical", "Unternehmen": "company"}
EMPTY = {"disinfectant": 0, "gloves": 0, "masks": 0}


def query(sql, args=(), commit=False):
    """Run one statement on a fresh connection.

    The 2020 version kept a single connection for the app's whole life,
    which MySQL closes after a few idle hours.
    """
    con = mysql.connector.connect(**DB)
    try:
        cur = con.cursor(dictionary=True)
        cur.execute(sql, args)
        if commit:
            con.commit()
            return cur.lastrowid
        return cur.fetchall()
    finally:
        con.close()


def per_type(rows):
    amounts = dict(EMPTY)
    for row in rows:
        amounts[row["objecttype"]] = int(row["amount"])
    return amounts


def needs(institution_id):
    """What a medical institution still needs: demand minus donations."""
    demand = per_type(query(
        "SELECT objecttype, SUM(amount) AS amount FROM tbl_demand "
        "WHERE fk_institutionid = %s GROUP BY objecttype", (institution_id,)))
    received = per_type(query(
        "SELECT s.objecttype, SUM(s.amount) AS amount FROM tbl_deliveries d "
        "JOIN tbl_supply s ON s.supplyid = d.fk_supplyid "
        "WHERE d.fk_demander = %s GROUP BY s.objecttype", (institution_id,)))
    return {t: max(0, demand[t] - received[t]) for t in EMPTY}


def offers(institution_id):
    """What a company offers and has not given away yet."""
    return per_type(query(
        "SELECT objecttype, SUM(amount) AS amount FROM tbl_supply s "
        "WHERE fk_institutionid = %s AND NOT EXISTS "
        "(SELECT 1 FROM tbl_deliveries d WHERE d.fk_supplyid = s.supplyid) "
        "GROUP BY objecttype", (institution_id,)))


def geocode(address):
    if GEOCODE != "nominatim":
        return HAMBURG
    try:
        r = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": address, "format": "json", "limit": 1, "countrycodes": "de"},
            headers={"User-Agent": "healthshareio-demo"},
            timeout=5,
        )
        hits = r.json()
        if hits:
            return float(hits[0]["lat"]), float(hits[0]["lon"])
    except (requests.RequestException, ValueError):
        pass
    return HAMBURG


@app.context_processor
def demo_user():
    rows = query("SELECT contact FROM tbl_institutions WHERE institutionid = %s", (DEMO_DONOR_ID,))
    return {"username": rows[0]["contact"] if rows else "Gast"}


@app.route("/")
def main():
    # The 2020 page showed made-up numbers and real company logos; both now
    # come from the donations in the database.
    totals = per_type(query(
        "SELECT s.objecttype, SUM(s.amount) AS amount FROM tbl_deliveries d "
        "JOIN tbl_supply s ON s.supplyid = d.fk_supplyid GROUP BY s.objecttype"))
    counts = query(
        "SELECT COUNT(DISTINCT fk_supplier) AS donors, COUNT(DISTINCT fk_demander) AS recipients "
        "FROM tbl_deliveries")[0]
    rows = query(
        "SELECT i.institutionid, i.name, s.objecttype, SUM(s.amount) AS amount "
        "FROM tbl_deliveries d JOIN tbl_supply s ON s.supplyid = d.fk_supplyid "
        "JOIN tbl_institutions i ON i.institutionid = d.fk_supplier "
        "GROUP BY i.institutionid, i.name, s.objecttype")
    board = {}
    for row in rows:
        entry = board.setdefault(row["institutionid"], {"name": row["name"], "total": 0, **EMPTY})
        entry[row["objecttype"]] = int(row["amount"])
        entry["total"] += int(row["amount"])
    leaders = sorted(board.values(), key=lambda e: e["total"], reverse=True)[:3]
    return render_template("index.html", totals=totals, counts=counts, leaders=leaders)


@app.route("/signup", methods=["GET", "POST"])
def showSignUp():
    if request.method == "GET":
        return render_template("signup.html", form={})

    form = request.form
    name = form.get("inputName", "").strip()
    address = form.get("inputAdress", "").strip()
    contact = form.get("inputAnsprechpartner", "").strip()
    telephone = form.get("inputTelephone", "").strip()
    institution_type = INSTITUTIONTYPES.get(form.get("inputInstitution"))
    objecttype = OBJECTTYPES.get(form.get("inputGive"))
    amount = form.get("inputAnzahlGive", "").strip()

    error = None
    if not (name and address and contact and telephone):
        error = "Bitte füllen Sie Name, Adresse, Ansprechpartner und Telefonnummer aus."
    elif not institution_type:
        error = "Bitte wählen Sie aus, ob Sie eine medizinische Einrichtung oder ein Unternehmen sind."
    elif amount and not (amount.isdigit() and int(amount) > 0):
        error = "Bitte geben Sie als Anzahl eine ganze Zahl größer als 0 an."
    elif amount and not objecttype:
        error = "Bitte wählen Sie das Material aus."
    if error:
        return render_template("signup.html", error=error, form=form), 400

    lat, lng = geocode(address)
    institution_id = query(
        "INSERT INTO tbl_institutions (name, type, address, contact, telephone, lat, lng) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (name, institution_type, address, contact, telephone, lat, lng), commit=True)

    if amount:
        # Medical institutions state a need, companies an offer.
        table = "tbl_demand" if institution_type == "medical" else "tbl_supply"
        query(f"INSERT INTO {table} (fk_institutionid, objecttype, amount) VALUES (%s, %s, %s)",
              (institution_id, objecttype, int(amount)), commit=True)

    return redirect("/map")


@app.route("/login")
def showLogin():
    return render_template("login.html")


@app.route("/map")
def showMap():
    return render_template("map.html")


@app.route("/delivery", methods=["GET", "POST"])
def showDelivery():
    institution_id = request.args.get("id", "")
    if not institution_id.isdigit():
        return redirect("/map")
    rows = query("SELECT * FROM tbl_institutions WHERE institutionid = %s AND type = 'medical'",
                 (institution_id,))
    if not rows:
        abort(404)
    institution = rows[0]

    # traffic lights: Beitrag (donation), Versand (shipping), Erhalt (receipt)
    lights = {"beitrag": "yellow", "versand": "red", "erhalt": "red"}
    welcometext = "Jetzt Beitrag konfigurieren!"
    donated = None
    error = None

    if request.method == "POST":
        remaining = needs(institution["institutionid"])
        donated = {}
        for objecttype in EMPTY:
            value = request.form.get(objecttype, "").strip()
            if not value:
                continue
            if not value.isdigit():
                error = "Bitte geben Sie nur ganze Zahlen ein."
                break
            amount = min(int(value), remaining[objecttype])
            if amount > 0:
                donated[objecttype] = amount
        if error is None and not donated:
            error = "Bitte geben Sie an, was Sie spenden möchten (höchstens den offenen Bedarf)."
        if error is None:
            for objecttype, amount in donated.items():
                demand = query(
                    "SELECT demandid FROM tbl_demand WHERE fk_institutionid = %s AND objecttype = %s "
                    "ORDER BY demandid LIMIT 1", (institution["institutionid"], objecttype))
                supply_id = query(
                    "INSERT INTO tbl_supply (fk_institutionid, objecttype, amount) VALUES (%s, %s, %s)",
                    (DEMO_DONOR_ID, objecttype, amount), commit=True)
                query(
                    "INSERT INTO tbl_deliveries (fk_supplyid, fk_demandid, fk_supplier, fk_demander) "
                    "VALUES (%s, %s, %s, %s)",
                    (supply_id, demand[0]["demandid"], DEMO_DONOR_ID, institution["institutionid"]),
                    commit=True)
            lights = {"beitrag": "green", "versand": "yellow", "erhalt": "red"}
            welcometext = "Vielen Dank für Ihre Spende!"
        else:
            donated = None

    return render_template("delivery.html", institution=institution,
                           needs=needs(institution["institutionid"]), lights=lights,
                           welcometext=welcometext, donated=donated, error=error)


@app.route("/mapPoints")
def getMapPoints():
    payload = []
    for row in query("SELECT * FROM tbl_institutions ORDER BY institutionid"):
        if row["lat"] is None or row["lng"] is None:
            continue
        medical = row["type"] == "medical"
        amounts = needs(row["institutionid"]) if medical else offers(row["institutionid"])
        payload.append({
            "id": row["institutionid"], "name": row["name"], "address": row["address"],
            "lat": row["lat"], "lng": row["lng"], "type": row["type"],
            "market": "demand" if medical else "supply",
            **{t: str(v) for t, v in amounts.items()},
        })
    return jsonify(payload)


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1",
            host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "5000")))
