from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/", response_class=HTMLResponse)
def accueil(prix: float | None = None):
    resultat = ""
    if prix is not None:
        resultat = f"<h2>Assurance : {prix * 0.03:.2f} DT par an</h2>"

    return f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="utf-8">
        <title>Devis assurance</title>
        <style>
            body {{ font-family: Arial; background: #eef2f7; text-align: center; }}
            div {{ background: white; max-width: 350px; margin: 60px auto;
                   padding: 30px; border-radius: 10px; }}
            input, button {{ padding: 10px; margin: 5px; font-size: 16px; }}
            button {{ background: #12344d; color: white; border: none; }}
        </style>
    </head>
    <body>
        <div>
            <h1>Devis auto</h1>
            <form>
                <input type="number" name="prix" min="1" placeholder="Prix de la voiture" required>
                <button>Calculer</button>
            </form>
            {resultat}
        </div>
    </body>
    </html>
    """