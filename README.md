# SenseSpace

**Reconnaissance d'activité humaine par Wi-Fi (CSI) et IA, visualisée en réalité augmentée sur Android et iPhone.**

Un modèle d'IA analyse des mesures Wi-Fi CSI enregistrées et reconnaît l'activité (aucune activité, marche, marche avec mouvement de bras). L'app mobile AR place un avatar 3D dans la pièce réelle : il joue l'activité prédite, avec une étiquette flottante et un score de confiance.

> Limite assumée : sans matériel compatible CSI, le système travaille sur un dataset CSI **enregistré**, pas sur du Wi-Fi capté en direct.

---

## Architecture

```
Dataset CSI (spectrogrammes)
      │
AI/src/train.py        → features + arbre de décision / Random Forest
      │                   → metrics.json, matrices de confusion
      ▼
datasets/predictions/predictions.json
      │
backend/main.py        → API FastAPI (/api/predict/next, /api/model/metrics…)
      │
frontend/index.html    → détecte le téléphone
   ├── ar-android.html → WebXR : sol détecté, on touche pour poser l'avatar
   └── ar-iphone.html  → MindAR : avatar posé sur un marqueur au sol
```

Modules communs aux deux modes AR : `js/avatar.js` (avatar, animations, étiquette 3D), `js/api.js` (prédictions), `js/hud.js` (panneau d'infos), `js/config.js` (réglages).

## Démarrage rapide

### 1. Tester l'AR tout de suite (données de démo)

L'AR exige le **https**. Le plus simple : GitHub Pages.

1. Poussez le dépôt sur GitHub.
2. *Settings → Pages* : source = branche `main`, dossier `/` (racine).
3. Ouvrez `https://<user>.github.io/SenseSpace/frontend/` sur le téléphone.

- **Android** : il faut l'app *Google Play Services for AR* et Chrome. Mode Android, *Start AR*, visez le sol, touchez l'écran.
- **iPhone** : affichez ou imprimez le marqueur (image de la page d'accueil), posez-le au sol, mode iPhone, visez-le.

Les étiquettes affichent « démo » tant que les vraies prédictions de l'IA ne sont pas branchées.

### 2. Entraîner l'IA

```bash
pip install -r AI/requirements.txt
# placer le dataset dans datasets/original/DA_LOS/ (etc.)
# adapter AI/src/data_loader.py au format réel des fichiers d'étiquettes
python AI/src/train.py --collection DA_LOS
```

Copiez ensuite `datasets/predictions/predictions.json` vers `frontend/data/predictions.json` : l'app AR affiche alors les vraies prédictions, même sans backend.

### 3. Lancer l'API (optionnel, pour le mode « en direct »)

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

Une page https ne peut pas appeler une API en http. Pour la démo, exposez l'API en https avec un tunnel gratuit (ex. `cloudflared tunnel --url http://localhost:8000`) et mettez l'URL obtenue dans `CONFIG.API_URL` (`frontend/js/config.js`).

## Remplacer les éléments provisoires

| Élément | Provisoire | À faire |
|---|---|---|
| Avatar | RobotExpressive (exemple three.js, CC0) | Avatar Mixamo → Blender → `frontend/models3d/avatar.glb`, puis mettre à jour `AVATAR_URL` et `CLIP_MAP` |
| Marqueur iPhone | Carte d'exemple MindAR | Créer une image (logo SenseSpace), la compiler avec le [compilateur MindAR](https://hiukim.github.io/mind-ar-js-doc/tools/compile) → `frontend/marker/marker.mind` |
| Prédictions | `frontend/data/predictions.json` (démo) | Sortie de `train.py` |

## Organisation (équipe de 2)

| | Membre A : IA et backend | Membre B : 3D, AR et app |
|---|---|---|
| S1 | Comprendre le CSI, télécharger et inspecter le dataset, adapter `data_loader.py` | Tester ce prototype sur Android et iPhone, avatar Mixamo dans Blender |
| S2 | Arbre de décision et Random Forest, métriques, matrices de confusion | Vrai avatar et 3 animations, marqueur personnalisé |
| S3 | API, et CNN seulement s'il reste du temps | Écrans (accueil, signal, performances de l'IA), branchement sur les vraies prédictions |
| S4 | Tests, section IA du rapport | Tests iPhone/Android, section 3D/AR du rapport, vidéo de secours |

En commun : points hebdomadaires, rapport, slides, démo de 5 min.
