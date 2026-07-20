"""
Clean scraped ONSSA pages: remove boilerplate, navigation menus,
normalize whitespace, and split into chunks suitable for embedding.
"""

import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

RAW_DIR = Path(os.getenv("DATA_RAW", "data/raw"))
PROCESSED_DIR = Path(os.getenv("DATA_PROCESSED", "data/processed"))
CHUNKS_DIR = Path(os.getenv("DATA_CHUNKS", "data/chunks"))

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

# Words that indicate a navigation/menu line rather than real content
NAVIGATION_WORDS = {
    "accueil", "contact", "recherche", "menu", "partager", "imprimer",
    "envoyer à un ami", "suivez-nous", "liens utiles", "tous droits réservés",
    "lire plus", "voir plus", "en savoir plus", "cliquez ici",
    "nos métiers", "e-services", "actualités", "partenaires",
    "santé animale", "santé végétale", "intrants agricoles",
    "alimentation animale", "produits alimentaires",
    "réglementation", "semences et plants", "agréments / autorisations",
    "laboratoires", "question sps, normalisation, codex",
    "normalisation nationale", "normalisation régionale",
    "indicateurs clés", "onssa en vidéos", "contactez nous",
    "flash infos", "avis aux opérateurs",
    "direction centrale", "directions régionales",
    "protection des végétaux", "fiches sur les organismes nuisibles",
    "programme de prophylaxie", "mandat sanitaire et prophylaxie contractuelle",
    "situation épidémiologique et veille sanitaire",
    "agrément et autorisations", "agrément et autorisations sanitaires",
    "agréments et autorisations animales",
    "système national d'identification et de traçabilité animales (snit)",
    "produits animaux", "produits végétaux", "produits de la pêche",
    "aliments pour animaux", "sous-produits animaux",
    "exportation des produits alimentaires", "exportation des animaux vivants",
    "importation des produits alimentaires", "importation des animaux vivants",
    "importation du matériel végétal",
    "contrôle à l'importation", "certification à l'exportation",
    "modèle de certificats validés", "code de procédures",
    "code de procédures alimentaires", "code de procédures semences",
    "contrôle des semences et plants", "homologation des variétés",
    "protection obtentions végétales", "contrôle des semences",
    "contrôle des plants", "commercialisation semences",
    "contrôle des intrants", "contrôle des intrants agricoles",
    "homologation des intrants", "médicaments et intrants vétérinaires",
    "évaluation des risques", "événements et travaux en cours",
    "coopération internationale", "coopération nationale",
    "missions et attributions de l'onssa",
    "surveillance et contrôle sanitaire", "sécurité sanitaire",
    "conformité des produits", "import & export",
    "transport des produits alimentaires",
    "commissions & comités de coordination",
    "maladies animales", "contrôle phytosanitaire",
    "réglementation sectorielle", "réglementation connexe",
    "signes distinctifs d'origine et de qualité",
    "agriculture biologique", "ordre national des vétérinaires",
    "divers", "communiqués de presse", "glossaire", "faq",
    "oeuvres sociales", "tarifs des prestations",
    "paiement électronique",
    "bovins", "ovins caprins", "volailles", "chiens et chats",
    "autres espèces", "faune sauvage", "equidés", "semences",
    "boissons", "boissons alcoolisées",
    "lait et produits laitiers", "miel et produits de la ruche",
    "viandes", "œufs", "produits de la pêche et d'eau douce",
    "matières fertilisantes et supports de culture",
    "produits phytopharmaceutiques",
    "additifs, prémélanges d'additifs et aliments complémentaires",
    "produits de nettoyage et de désinfection (biocides)",
    "médicaments vétérinaires", "réactifs de laboratoire",
    "planning pour le dépôt et le traitement des dossiers",
    "service de contrôle et des expertises", "procédures",
    "laboratoire régional (lrar)", "catalogues",
    "réseau des laboratoires onssa",
    "laboratoires externes et préleveurs",
    "liste des prestations payantes", "gestion des acomptes",
    "point d'information national sps auprès de l'omc",
    "veille sps / otc", "publications sps/otc",
    "accès aux marchés", "négociations sps",
    "blue tongue", "ibr", "tuberculose bovine", "brucelloses",
    "peste des petits ruminants", "fièvre de la west nile",
    "clavelée ovine", "rage animale", "fièvre charbonneuse",
    "lazarets de quarantaine", "unités avicoles",
    "unités d'élevage d'animaux d'importation",
    "xylella fastidiosa", "feu bactérien (erwinia amylovora)",
    "cochenille du cactus", "mineuse de la tomate (tuta absoluta)",
    "pistia stratiotes", "spodoptera frugiperda",
    "mouche de l'olive", "virus des fruits bruns et rugueux de la tomate (tobrfv)",
    "charançon rouge du palmier", "tristeza", "moineaux",
    "acarien jaune du palmier dattier (oligonychus afrasiaticus)",
    "sécurité sanitaire des produits alimentaires",
    "étiquetage", "additifs alimentaires",
    "agents de contrôle", "répression des fraudes",
    "importations et exportations",
    "laboratoires (réglementation transversale)",
    "réglementation des eaux",
    "volume_up", "volume_off",
}

# Lines matching these patterns are navigation, not content
NAVIGATION_LINE_PATTERNS = [
    r"^(?:volume_up|volume_off)$",
    r"^(?:Lire plus|Voir plus|En savoir plus|Cliquez ici)[\s.…]*$",
    r"^\+[\s\d]+$",  # "+\n1\nMille" style stats
    r"^\d+$",  # standalone numbers
    r"^(?:[A-Z][a-zé]+ )+\d{4}$",  # "Janvier 2024" style dates alone
    r"^(?:CP N°|Date)\s",  # press release codes
]


def is_navigation_line(line: str) -> bool:
    """Check if a line is navigation/menu text rather than real content."""
    lower = line.lower().strip()

    if not lower:
        return True

    # Exact match against known nav items
    if lower in NAVIGATION_WORDS:
        return True

    # Match navigation patterns
    for pattern in NAVIGATION_LINE_PATTERNS:
        if re.match(pattern, line.strip()):
            return True

    # Lines that are very short and look like menu items (single word or short phrase)
    if len(lower) < 40 and not re.search(r"[.!?;:]", line):
        # Short line with no punctuation - likely a nav label
        words = lower.split()
        if len(words) <= 5:
            return True

    return False


def is_substantive_line(line: str) -> bool:
    """Check if a line contains real substantive content."""
    lower = line.lower().strip()

    # Lines with legal references are substantive
    if re.search(r"(?:loi|décret|arrêté|dahir)\s+(?:n°|nº)", lower):
        return True

    # Lines with sentence-like punctuation
    if re.search(r"[.!?]", line) and len(line) > 80:
        return True

    # Lines with specific terms indicating real content
    if re.search(r"(?:l'onssa|office national|établissement public|contrôle sanitaire|"
                 r"sécurité sanitaire|mission|attributions|procédure|réglementation|"
                 r"conformité|certification|agrément|autorisation|surveillance|"
                 r" identification|traçabilité|protection|production|importation|"
                 r"exportation|commercialisation|norme|qualité)", lower):
        if len(line) > 50:
            return True

    # Lines that are clearly list items with dashes
    if re.match(r"^[-–—]\s+", line) and len(line) > 50:
        return True

    # Lines with multiple sentences
    sentence_count = len(re.findall(r"[.!?]+", line))
    if sentence_count >= 2:
        return True

    return False


def clean_text(text: str) -> str:
    """Remove noise and navigation from scraped text."""
    # Remove URLs
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"www\.\S+", "", text)
    text = re.sub(r"\S+@\S+", "", text)

    lines = text.splitlines()
    cleaned_lines = []

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if is_navigation_line(line):
            continue

        # Keep lines that look like real content
        if is_substantive_line(line) or len(line) > 80:
            cleaned_lines.append(line)

    result = "\n".join(cleaned_lines)

    # Normalize whitespace
    result = re.sub(r"\n{3,}", "\n\n", result)
    result = re.sub(r"[ \t]{2,}", " ", result)

    return result


def chunk_text(text: str, title: str, url: str, label: str) -> list[dict]:
    """Split text into overlapping chunks with metadata."""
    words = text.split()
    chunks = []

    if not words:
        return chunks

    if len(words) <= CHUNK_SIZE:
        chunks.append({
            "text": text,
            "source": url,
            "title": title,
            "category": label,
        })
        return chunks

    start = 0
    while start < len(words):
        end = start + CHUNK_SIZE
        chunk_words = words[start:end]
        chunk_text_str = " ".join(chunk_words)

        chunks.append({
            "text": chunk_text_str,
            "source": url,
            "title": title,
            "category": label,
        })

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

    raw_files = list(RAW_DIR.glob("*.json"))
    raw_files = [f for f in raw_files if not f.name.startswith("_")]

    if not raw_files:
        print("No raw files found. Run scrape_onssa.py first.")
        return

    print(f"Cleaning {len(raw_files)} scraped pages...")

    all_chunks = []
    total_chunks = 0
    skipped = 0

    for raw_file in raw_files:
        with open(raw_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        cleaned = clean_text(data["text"])

        if len(cleaned) < 50:
            skipped += 1
            print(f"  {data['label']}: SKIPPED (too short after cleaning: {len(cleaned)} chars)")
            continue

        processed_file = PROCESSED_DIR / raw_file.name
        processed_data = {
            "url": data["url"],
            "title": data["title"],
            "label": data["label"],
            "text": cleaned,
        }
        with open(processed_file, "w", encoding="utf-8") as f:
            json.dump(processed_data, f, ensure_ascii=False, indent=2)

        chunks = chunk_text(cleaned, data["title"], data["url"], data["label"])
        for i, chunk in enumerate(chunks):
            chunk["id"] = f"{raw_file.stem}_{i}"
        all_chunks.extend(chunks)
        total_chunks += len(chunks)
        print(f"  {data['label']}: {len(chunks)} chunks ({len(cleaned)} chars)")

    # Save all chunks
    chunks_file = CHUNKS_DIR / "all_chunks.json"
    with open(chunks_file, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)

    print(f"\nDone: {total_chunks} chunks from {len(raw_files)} pages ({skipped} skipped)")
    print(f"Chunks saved to: {chunks_file}")


if __name__ == "__main__":
    main()
