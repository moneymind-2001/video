# Video Studio — fichiers supplémentaires (backend)

Ce paquet ajoute un backend API indépendant dans le dossier `backend/`.
Il est volontairement isolé pour éviter d'écraser les 7 fichiers déjà présents dans ton dépôt.

## Ce que cette première extension fait réellement
- API FastAPI avec vérification de santé (`/health`).
- Création d'un script vidéo structuré à partir d'un sujet.
- Génération d'une narration audio avec Edge TTS.
- Création d'un MP4 vertical 9:16 avec cartes visuelles, narration et sous-titres simples via FFmpeg.
- Les fonctions OpenAI sont facultatives : sans clé, le backend utilise un script de base.

**Limite importante :** cette extension ne connecte pas encore les comptes sociaux et ne génère pas encore des scènes vidéo photoréalistes. Ces étapes nécessitent des fournisseurs IA, des clés API et des autorisations propres à chaque plateforme.

## Installation
1. Décompresse ce ZIP.
2. Dans GitHub, ouvre ton dépôt `video-studio`.
3. Fais `Add file` → `Upload files`.
4. Dépose le dossier `backend` et le fichier `.gitignore` à la racine du dépôt. Tu peux aussi déposer ce README.
5. Clique `Commit changes`.

## Démarrage local (Windows)
Installe Python 3.11+ et FFmpeg, puis dans un terminal ouvert dans `backend` :

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

Ouvre ensuite `http://127.0.0.1:8000/docs`.

## Configuration facultative d'OpenAI
Ajoute ta clé dans `backend/.env` :
`OPENAI_API_KEY=ta_cle`
Ne publie jamais ce fichier `.env` sur GitHub.

## Générer une vidéo
Depuis la page `/docs`, utilise `POST /videos/generate` avec :

```json
{
  "topic": "5 habitudes pour mieux gérer son argent",
  "language": "pt-BR",
  "duration_seconds": 60
}
```

Le MP4 est créé dans `backend/generated/`.
