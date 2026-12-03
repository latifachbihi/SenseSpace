"""SenseSpace — API FastAPI.

Sert les prédictions produites par l'IA (AI/src/train.py) à l'app AR.
Lancer :  uvicorn main:app --host 0.0.0.0 --port 8000   (depuis le dossier backend/)
"""
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

ROOT = Path(__file__).resolve().parent.parent
REAL_PREDICTIONS = ROOT / "datasets" / "predictions" / "predictions.json"
DEMO_PREDICTIONS = ROOT / "frontend" / "data" / "predictions.json"
METRICS = ROOT / "AI" / "results" / "metrics.json"

app = FastAPI(title="SenseSpace API", version="0.1.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

_state = {"index": -1}


def load_predictions() -> list[dict]:
    path = REAL_PREDICTIONS if REAL_PREDICTIONS.exists() else DEMO_PREDICTIONS
    return json.loads(path.read_text(encoding="utf-8"))["predictions"]


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "source": "model" if REAL_PREDICTIONS.exists() else "demo",
    }


@app.get("/api/samples")
def samples():
    return [
        {"sample_id": p["sample_id"], "dataset": p["dataset"]} for p in load_predictions()
    ]


@app.get("/api/predict/{sample_id}")
def predict(sample_id: int):
    for p in load_predictions():
        if p["sample_id"] == sample_id:
            return p
    raise HTTPException(404, "Échantillon introuvable")


@app.post("/api/predict/next")
def predict_next():
    preds = load_predictions()
    _state["index"] = (_state["index"] + 1) % len(preds)
    return preds[_state["index"]]


@app.get("/api/model/metrics")
def metrics():
    if not METRICS.exists():
        raise HTTPException(404, "Modèle pas encore entraîné (lancer AI/src/train.py)")
    return json.loads(METRICS.read_text(encoding="utf-8"))
