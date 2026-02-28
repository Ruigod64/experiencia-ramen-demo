import os
import json
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from werkzeug.utils import secure_filename

APP_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(APP_DIR, "static", "uploads")
UPLOAD_META = os.path.join(UPLOAD_FOLDER, "uploads.json")

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

MAPS_URL = "https://www.google.com/maps/place/EXPERIENCIA+RAMEN/@23.2432207,-106.422803,20.37z/data=!4m6!3m5!1s0x869f536020170fef:0x9548cda7021a7348!8m2!3d23.2431892!4d-106.422744!16s%2Fg%2F11myr31tm8?entry=ttu&g_ep=EgoyMDI2MDIyMi4wIKXMDSoASAFQAw%3D%3D"
IG_URL = "https://www.instagram.com/experienciaramen/"
REVIEW_URL = MAPS_URL  # simple: abre el lugar.


ADDRESS = "Plaza Delfín en Carretera Internacional Norte, Kilometro 2 #3019, Local 16, Periodista, 82120 Mazatlán, Sin."
HOURS = {
    "miércoles": "11:00–20:30",
    "jueves": "11:00–20:30",
    "viernes": "11:00–20:30",
    "sábado": "11:00–20:30",
    "domingo": "11:00–20:30",
    "lunes": "11:00–20:30",
    "martes": "11:00–20:30",
}

PICKS = [
    {"title": "Shin Gold (Top seller)", "desc": "Ramen cremosito, buen balance. Ideal para primera visita."},
    {"title": "Bebidas coreanas frutales", "desc": "Para bajar el picante y armar combo rápido."},
    {"title": "Dulces y snacks K-style", "desc": "Gomitas, botanas y rare finds para probar algo nuevo."},
]

DEALS = [
    {"title": "Combo express", "desc": "Ramen + bebida + snack. Compra rápida estilo Seoul.", "tag": "HOT DEAL"},
    {"title": "Spicy challenge", "desc": "Si te gusta el picante, llévate bebida fría sí o sí.", "tag": "SPICY"},
    {"title": "Nuevos arrivals", "desc": "Pregunta por lo nuevo de la semana en tienda.", "tag": "NEW"},
]



def allowed_file(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def load_upload_meta() -> list[dict]:
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    if not os.path.exists(UPLOAD_META):
        return []
    try:
        with open(UPLOAD_META, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def save_upload_meta(items: list[dict]) -> None:
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    with open(UPLOAD_META, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def list_uploaded_items(limit: int = 12) -> list[dict]:
    items = load_upload_meta()

    cleaned = []
    for it in items:
        fn = it.get("filename")
        if not fn:
            continue
        path = os.path.join(UPLOAD_FOLDER, fn)
        if os.path.isfile(path) and allowed_file(fn):
            cleaned.append(it)

    # más nuevo primero
    cleaned.sort(key=lambda x: x.get("ts", ""), reverse=True)

    return cleaned[:limit]


app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB


@app.get("/")
def home():
    upload_items = list_uploaded_items(limit=12)
    return render_template(
        "index.html",
        maps_url=MAPS_URL,
        ig_url=IG_URL,
        address=ADDRESS,
        hours=HOURS,
        upload_items=upload_items,
        picks=PICKS,
        deals=DEALS,
        review_url=REVIEW_URL,
    )


@app.post("/subir-foto")
def subir_foto():
    if "foto" not in request.files:
        flash("No se encontró el archivo.", "bad")
        return redirect(url_for("home") + "#fotos")

    file = request.files["foto"]
    if file.filename == "":
        flash("Selecciona una foto antes de subir.", "bad")
        return redirect(url_for("home") + "#fotos")

    if not allowed_file(file.filename):
        flash("Formato no permitido. Usa PNG, JPG, JPEG o WEBP.", "bad")
        return redirect(url_for("home") + "#fotos")

    # Campos extra (opcional)
    nombre = (request.form.get("nombre") or "").strip()
    experiencia = (request.form.get("experiencia") or "").strip()

    # límites simples (para evitar spam)
    if len(nombre) > 40:
        flash("El nombre es demasiado largo (máx 40).", "bad")
        return redirect(url_for("home") + "#fotos")

    if len(experiencia) > 300:
        flash("La experiencia es demasiado larga (máx 300).", "bad")
        return redirect(url_for("home") + "#fotos")

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    original = secure_filename(file.filename)
    ext = original.rsplit(".", 1)[1].lower()

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    new_name = f"experiencia_ramen_{stamp}.{ext}"

    save_path = os.path.join(app.config["UPLOAD_FOLDER"], new_name)
    file.save(save_path)

    items = load_upload_meta()
    items.append({
        "filename": new_name,
        "nombre": nombre,
        "experiencia": experiencia,
        "ts": datetime.now().isoformat(timespec="seconds"),
    })
    save_upload_meta(items)

    flash("Foto y experiencia subidas. Gracias por compartir.", "ok")
    return redirect(url_for("home") + "#fotos")


@app.get("/api/info")
def info_api():
    return jsonify(
        {
            "nombre": "Experiencia Ramen",
            "direccion": ADDRESS,
            "horario": HOURS,
            "maps": MAPS_URL,
            "instagram": IG_URL,
        }
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
