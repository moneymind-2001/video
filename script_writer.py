import json
from .config import OPENAI_API_KEY, OPENAI_MODEL

LANGUAGE_NAMES = {
    "fr": "French",
    "ht": "Haitian Creole",
    "pt-BR": "Brazilian Portuguese",
    "en": "English",
    "es": "Spanish",
}

def create_script(topic: str, language: str, duration_seconds: int) -> dict:
    lang = LANGUAGE_NAMES.get(language, "French")
    if OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            response = client.chat.completions.create(
                model=OPENAI_MODEL,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content":
                     "Create an original short vertical-video script. Return JSON with keys "
                     "'title', 'hook', 'scenes' (array of objects with 'narration' and 'visual'), "
                     "and 'caption'. Write all viewer-facing text in " + lang +
                     ". Keep it accurate, engaging, and suitable for a " +
                     str(duration_seconds) + "-second video."},
                    {"role": "user", "content": "Topic: " + topic}
                ],
                temperature=0.8,
            )
            data = json.loads(response.choices[0].message.content)
            if isinstance(data.get("scenes"), list) and data["scenes"]:
                return data
        except Exception:
            pass

    # Fallback de démonstration : pas de génération IA sans clé.
    return {
        "title": topic[:70],
        "hook": topic,
        "scenes": [
            {"narration": topic + ".", "visual": "Titre principal"},
            {"narration": "Voici une idée importante à retenir.", "visual": "Idée clé"},
            {"narration": "Applique cette idée progressivement et vérifie les résultats.", "visual": "Passage à l'action"},
        ],
        "caption": topic
    }
