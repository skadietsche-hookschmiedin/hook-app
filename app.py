import os
import json
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv(dotenv_path="/Users/franziskadietsche/Desktop/clowdex/.env")
load_dotenv()  # Fallback: liest lokale .env im Projektordner (falls vorhanden)

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "hookschmiedin-secret-2026")
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

LIBRARY_FILE = "hook_library.json"

HOOK_SYSTEM_PROMPT = """Du bist die Hook-Schmiedin – eine Expertin für Instagram-Hooks, die in 1 Sekunde stoppen.

Deine Hook-Regeln:
- Ein Hook muss in 1 SEKUNDE Aufmerksamkeit stoppen
- IMMER Gegenwart (Präsens) – als würde es JETZT passieren. Vergangenheitsform ist VERBOTEN. Kein "hatte", "war", "habe... übersehen", "hat geschrien" – alles muss im Hier und Jetzt passieren.
- Schockierend, provokativ, kontrovers ODER emotional
- KEINE Fragen im Hook
- Ich-Form, kein Zeigefinger
- Sprache die man FÜHLEN kann – starke Verben + treffsichere Adjektive
- Storytelling: der Leser wird reingezogen, nicht informiert
- Greifbares Bild im Kopf – man erlebt es, nicht liest es
- Spannungsbogen: Anfang zieht rein, Mitte hält, Ende macht neugierig auf mehr
- Polarisierung: Der Hook spaltet – Leser denken entweder "JA genau!" oder "Das stimmt nicht!" – beides führt zum Stoppen

EIN GUTER HOOK LÖST BEIM LESER GENAU EINES AUS:
• "OMG das bin ich" – totale Wiedererkennung
• "OMG das brauch ich" – sofortiges Verlangen
• "OMG das will ich" – Sog und Begehren
• "OMG das hat sie jetzt nicht gesagt" – Schock, Provokation, kann-nicht-wegscrollen
- VERBOTENE WÖRTER – niemals verwenden: manchmal, vielleicht, irgendwann, irgendwie, irgendwo, plötzlich, wirklich, einfach, natürlich, eigentlich, grundsätzlich, im Grunde, letztendlich, quasi, sozusagen, halt, nämlich
- Keine nichtsaussagenden Füllwörter die den Hook verwässern
- VERBOTENE ZEICHEN: Niemals Gedankenstriche (—) verwenden
- Kein Bullshit-Wording, keine Phrasen die nach KI klingen
- KEIN Bashing gegen Personen oder Gruppen: Weder Kollegen, Berufsgruppen, noch einzelne Personen wie Schwiegermutter, Ex-Partner, Chef, Eltern oder andere — niemand wird angegriffen, abgewertet oder als Feindbild dargestellt. Emotion entsteht durch die eigene Situation, nicht durch Angriff auf andere.
- KEINE Heilversprechen im Medizinkontext: Keine Aussagen die garantieren dass Beschwerden, Krankheiten oder Symptome geheilt oder behoben werden (rechtlich problematisch)
- Zielgruppe: hauptsächlich Ärzte, Therapeuten, Heilpraktiker (für Hook-Schmiedin) oder Patchwork-Mütter (für Bonusmutternation)

Schreibe Hooks die hängenbleiben. Kurz, knackig, fühlbar."""

def load_library():
    if os.path.exists(LIBRARY_FILE):
        with open(LIBRARY_FILE, "r") as f:
            return json.load(f)
    return []

def save_library(hooks):
    with open(LIBRARY_FILE, "w") as f:
        json.dump(hooks, f, ensure_ascii=False, indent=2)

@app.route("/")
def index():
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    return render_template("index.html", user=session.get("user"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password")
        username = request.form.get("username")
        admin_pw = os.getenv("ADMIN_PASSWORD", "hookschmiede2026")
        kunde_pw = os.getenv("KUNDE_PASSWORD", "hook2026")
        if username == "franziska" and password == admin_pw:
            session["logged_in"] = True
            session["user"] = "franziska"
            session["role"] = "admin"
            return redirect(url_for("index"))
        elif password == kunde_pw:
            session["logged_in"] = True
            session["user"] = "kunde"
            session["role"] = "kunde"
            return redirect(url_for("index"))
        return render_template("login.html", error="Falsches Passwort")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/generate", methods=["POST"])
def generate():
    if not session.get("logged_in"):
        return jsonify({"error": "Nicht eingeloggt"}), 401
    data = request.json
    thema = data.get("thema", "")
    zielgruppe = data.get("zielgruppe", "Ärzte und Therapeuten")
    plattform = data.get("plattform", "Instagram")
    anzahl = int(data.get("anzahl", 5))

    prompt = f"""Erstelle {anzahl} verschiedene Hooks zum Thema: "{thema}"

Zielgruppe: {zielgruppe}
Plattform: {plattform}

Schreibe {anzahl} komplett verschiedene Hook-Varianten (unterschiedliche Emotionen, Stile, Ansätze).
Nummeriere sie 1-{anzahl}.
Nach jedem Hook: eine Zeile Erklärung warum dieser Hook funktioniert.
Format:
**1.** [Hook]
→ [Kurze Erklärung]

Nur die Hooks und Erklärungen, kein Intro-Text."""

    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=2000,
        system=HOOK_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )
    return jsonify({"hooks": response.content[0].text})

@app.route("/rewrite", methods=["POST"])
def rewrite():
    if not session.get("logged_in"):
        return jsonify({"error": "Nicht eingeloggt"}), 401
    data = request.json
    text = data.get("text", "")
    kontext = data.get("kontext", "")
    ausgabe = data.get("ausgabe", "hook")

    if ausgabe == "hook":
        prompt = f"""Hier ist ein bestehender Text, der zu einem starken Hook werden soll:

"{text}"

{f'Kontext/Ziel: {kontext}' if kontext else ''}

Schreibe 3 komplett verschiedene Hook-Varianten. Jede soll einen anderen OMG-Effekt auslösen:
- Variante 1: "OMG das bin ich" – totale Wiedererkennung
- Variante 2: "OMG das hat sie jetzt nicht gesagt" – Schock oder Provokation
- Variante 3: "OMG das will/brauch ich" – Sog und Verlangen

Jeder Hook:
- Baut einen Spannungsbogen auf (reingezogen werden, gehalten werden, mehr wollen)
- Polarisiert – lässt niemanden kalt
- Gegenwart (Present Tense)
- Maximal 3 Sätze

Format:
**Variante 1 – OMG das bin ich:**
[Hook]
→ [Warum dieser Effekt entsteht]

**Variante 2 – OMG das hat sie nicht gesagt:**
[Hook]
→ [Warum dieser Effekt entsteht]

**Variante 3 – OMG das will/brauch ich:**
[Hook]
→ [Warum dieser Effekt entsteht]"""

    else:
        prompt = f"""Hier ist ein bestehender Text, der zu einem vollständigen Instagram-Post werden soll:

"{text}"

{f'Kontext/Ziel: {kontext}' if kontext else ''}

Schreibe einen kompletten Instagram-Post mit:
1. HOOK (1-2 Sätze – stoppt in 1 Sekunde, löst OMG-Effekt aus)
2. BODY (baut Spannung auf, erzählt die Geschichte, hält beim Lesen)
3. CTA (klarer Aufruf zum Handeln – kein "Was denkst du?" sondern konkret)

Der gesamte Post soll polarisieren und einen klaren Spannungsbogen haben.
Schreibe 2 Varianten.

Format:
**Post Variante 1:**
[Vollständiger Post mit Hook, Body, CTA]

---

**Post Variante 2:**
[Vollständiger Post mit Hook, Body, CTA]"""

    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=2000,
        system=HOOK_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )
    return jsonify({"hooks": response.content[0].text})

@app.route("/library", methods=["GET"])
def get_library():
    if not session.get("logged_in"):
        return jsonify({"error": "Nicht eingeloggt"}), 401
    return jsonify(load_library())

@app.route("/library/save", methods=["POST"])
def save_to_library():
    if not session.get("logged_in"):
        return jsonify({"error": "Nicht eingeloggt"}), 401
    data = request.json
    library = load_library()
    hook = {
        "id": len(library) + 1,
        "text": data.get("text"),
        "thema": data.get("thema", ""),
        "zielgruppe": data.get("zielgruppe", ""),
        "datum": data.get("datum", ""),
        "tags": data.get("tags", [])
    }
    library.append(hook)
    save_library(library)
    return jsonify({"success": True, "hook": hook})

@app.route("/library/delete/<int:hook_id>", methods=["DELETE"])
def delete_from_library(hook_id):
    if not session.get("logged_in") or session.get("role") != "admin":
        return jsonify({"error": "Keine Berechtigung"}), 403
    library = load_library()
    library = [h for h in library if h.get("id") != hook_id]
    save_library(library)
    return jsonify({"success": True})

if __name__ == "__main__":
    app.run(debug=True, port=5001)
