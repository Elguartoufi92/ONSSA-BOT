"""
Scrape ONSSA website pages and save raw HTML/text to data/raw/.
Each page is saved as a JSON file with: url, title, text, category.
"""

import json
import os
import re
import time
import urllib3
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

load_dotenv()

BASE_URL = "https://www.onssa.gov.ma"
RAW_DIR = Path(os.getenv("DATA_RAW", "data/raw"))
RAW_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "fr-FR,fr;q=0.9",
}

PAGES = [
    # General info
    ("", "Accueil"),
    ("onssa/a-propos-de-lonssa/", "A propos de l'ONSSA"),
    ("missions/", "Missions"),
    ("organisation/", "Organisation"),
    ("contact/", "Contacts"),
    ("glossaire/", "Glossaire"),
    ("faq/", "FAQ"),
    ("oeuvres-sociales/", "Oeuvres Sociales"),
    ("paiement-electronique/tarifs-des-prestations/", "Tarifs des prestations"),

    # Sante animale
    ("sante-animale-dsa/", "Sante animale"),
    ("sante-animale-dsa/programme-de-prophylaxie/", "Programme de prophylaxie"),
    ("sante-animale-dsa/mandat-sanitaire-et-prophylaxie-contractuelle/", "Mandat sanitaire et prophylaxie contractuelle"),
    ("sante-animale-dsa/situation-epidemiologique-et-veille-sanitaire/", "Situation epidemiologique et veille sanitaire"),
    ("sante-animale-dsa/agrements-et-autorisations/", "Agrements et autorisations animales"),
    ("sante-animale-dsa/systeme-national-didentification-et-de-tracabilite-animales-snit/", "SNIT"),

    # Sante vegetale
    ("sante-vegetale-dsa/", "Sante vegetale"),
    ("sante-vegetale-dsa/protection-des-vegetaux/", "Protection des vegetaux"),
    ("sante-vegetale-dsa/fiches-sur-les-organismes-nuisibles/", "Fiches organismes nuisibles"),

    # Controle import/export
    ("controle-a-limportation-et-a-lexportation/controle-a-limportation/", "Controle a l'importation"),
    ("controle-a-limportation-et-a-lexportation/certification-a-lexportation/", "Certification a l'exportation"),
    ("controle-a-limportation-et-a-lexportation/modele-de-certificats-valides/", "Modeles de certificats valides"),

    # Controle produits alimentaires
    ("controle-des-produits-alimentaires/", "Controle des produits alimentaires"),
    ("controle-des-produits-alimentaires/produits-animaux-et-d-origine-animale/", "Produits animaux"),
    ("controle-des-produits-alimentaires/produits-vegetaux-et-d-origine-vegetale/", "Produits vegetaux"),
    ("controle-des-produits-alimentaires/produits-de-la-peche-et-de-l-aquaculture/", "Produits de la peche"),
    ("controle-des-produits-alimentaires/code-de-procedures/", "Code de procedures alimentaires"),

    # Controle des intrants
    ("intrants-agricoles-ia/", "Controle des intrants"),
    ("intrants-agricoles-ia/medicaments-et-intrants-veterinaires/", "Medicaments et intrants veterinaires"),
    ("intrants-agricoles-ia/homologation-des-intrants-chimiques/", "Homologation des intrants"),
    ("intrants-agricoles-ia/controle-des-intrants-agricoles/", "Controle des intrants agricoles"),

    # Agrements et autorisations
    ("agrement-et-autorisation/", "Agrements et autorisations sanitaires"),
    ("agrement-et-autorisation/etablissements-agroalimentaires/", "Etablissements agroalimentaires"),
    ("agrement-et-autorisation/engins-de-transport-des-denrees-perissables/", "Engins de transport"),
    ("agerements-et-autorisations/", "Listes etablissements agrees"),

    # Controle semences et plants
    ("controle-des-semences-et-plants/", "Controle des semences et plants"),
    ("controle-des-semences-et-plants/homologation-des-varietes/", "Homologation des varietes"),
    ("controle-des-semences-et-plants/protection-des-obtentions-vegetales/", "Protection obtentions vegetales"),
    ("controle-des-semences-et-plants/controle-des-semences/", "Controle des semences"),
    ("controle-des-semences-et-plants/controle-des-plants/", "Controle des plants"),
    ("controle-des-semences-et-plants/commercialisation/", "Commercialisation semences"),
    ("controle-des-semences-et-plants/code-de-procedures-semences-plants/", "Code de procedures semences"),

    # Laboratoires, evaluation des risques, codex
    ("laboratoires-nos-metiers/", "Laboratoires"),
    ("evaluation-des-risques/", "Evaluation des risques"),
    ("evaluation-des-risques/evenements-et-travaux-en-cours/", "Evenements et travaux en cours"),
    ("codex-normalisation-questions-sps/", "Codex, normalisation, SPS"),
    ("normalisation/", "Normalisation"),
    ("codex-alimentarius/", "Codex Alimentarius"),
    ("questions-sps/", "Questions SPS"),

    # Partenariats
    ("cooperation-internationale/", "Cooperation internationale"),
    ("cooperation-nationale/", "Cooperation nationale"),

    # Reglementation transversale
    ("reglementation/reglementation-transversale/", "Reglementation transversale"),
    ("reglementation/reglementation-transversale/missions-et-attributions-de-lonssa/", "Missions et attributions ONSSA"),
    ("reglementation/reglementation-transversale/surveillance-et-controle-sanitaire/", "Surveillance et controle sanitaire"),
    ("reglementation/reglementation-transversale/securite-sanitaire/", "Securite sanitaire"),
    ("reglementation/reglementation-transversale/conformite-des-produits/", "Conformite des produits"),
    ("reglementation/reglementation-transversale/import-export/", "Reglementation import-export"),
    ("reglementation/reglementation-transversale/transport-des-produits-alimentaires/", "Transport produits alimentaires"),
    ("reglementation/reglementation-transversale/laboratoires/", "Reglementation laboratoires"),
    ("reglementation/reglementation-transversale/commissions-comites-de-coordination/", "Commissions et comites"),

    # Reglementation sectorielle
    ("reglementation/reglementation-sectorielle/", "Reglementation sectorielle"),
    ("reglementation/reglementation-sectorielle/sante-animale/maladies-animales/", "Reglementation sante animale"),
    ("reglementation/reglementation-sectorielle/sante-vegetale/controle-phytosanitaire/", "Reglementation sante vegetale"),
    ("reglementation/reglementation-sectorielle/intrants-agricoles/", "Reglementation intrants agricoles"),
    ("reglementation/reglementation-sectorielle/alimentation-animale/", "Reglementation alimentation animale"),
    ("reglementation/reglementation-sectorielle/produits-alimentaires/produits-dorigine-animale/", "Reglementation produits alimentaires"),

    # Reglementation connexe
    ("reglementation/reglementation-connexe/", "Reglementation connexe"),
    ("reglementation/reglementation-connexe/signes-distinctifs-dorigine-et-de-qualite/", "Signes distinctifs"),
    ("reglementation/reglementation-connexe/agriculture-biologique/", "Agriculture biologique"),
    ("reglementation/reglementation-connexe/ordre-national-des-veterinaires/", "Ordre national des veterinaires"),
    ("reglementation/reglementation-connexe/divers/", "Reglementation diverse"),

    # Espace presse
    ("communiques-de-presse/", "Communiques de presse"),
]


def extract_text(soup: BeautifulSoup) -> str:
    """Extract clean text from a BeautifulSoup object."""
    for tag in soup(["script", "style", "noscript", "iframe", "header", "footer", "nav"]):
        tag.decompose()

    main = (
        soup.select_one("#content .entry-content")
        or soup.select_one("main")
        or soup.select_one("article")
        or soup.select_one(".entry-content")
    )

    if not main:
        main = soup.body or soup

    text = main.get_text(separator="\n", strip=True)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


def extract_title(soup: BeautifulSoup) -> str:
    """Extract page title."""
    h1 = soup.select_one("h1")
    if h1:
        return h1.get_text(strip=True)
    title_tag = soup.select_one("title")
    if title_tag:
        return title_tag.get_text(strip=True).split("–")[0].strip()
    return ""


def scrape_page(url: str, label: str) -> dict | None:
    """Scrape a single page and return structured data."""
    full_url = f"{BASE_URL}/{url}" if url else BASE_URL
    for attempt in range(3):
        try:
            resp = requests.get(full_url, headers=HEADERS, timeout=30, verify=False)
            resp.raise_for_status()
            break
        except requests.RequestException as e:
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
                continue
            print(f"  [FAIL] {full_url}: {e}")
            return None

    soup = BeautifulSoup(resp.text, "html.parser")
    text = extract_text(soup)
    title = extract_title(soup)

    if len(text) < 50:
        print(f"  [SKIP] {full_url}: too short ({len(text)} chars)")
        return None

    return {
        "url": full_url,
        "title": title or label,
        "label": label,
        "text": text,
        "char_count": len(text),
    }


def main():
    print(f"Scraping {len(PAGES)} ONSSA pages...")
    print(f"Output: {RAW_DIR}\n")

    results = []
    failed = []

    for i, (path, label) in enumerate(PAGES, 1):
        print(f"[{i}/{len(PAGES)}] {label}...")
        data = scrape_page(path, label)
        if data:
            filename = path.replace("/", "_").rstrip("_") or "accueil"
            filepath = RAW_DIR / f"{filename}.json"
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            results.append(data)
            print(f"  [OK] {data['char_count']} chars")
        else:
            failed.append(label)

    # Save index of all scraped pages
    index_path = RAW_DIR / "_index.json"
    index = [{"url": r["url"], "title": r["title"], "label": r["label"],
              "file": r["url"].replace(BASE_URL + "/", "").replace("/", "_").rstrip("_") or "accueil"}
             for r in results]
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)

    # Save readable page list
    pages_list_path = Path("data/indexed_pages.md")
    pages_list_path.parent.mkdir(parents=True, exist_ok=True)
    with open(pages_list_path, "w", encoding="utf-8") as f:
        f.write("# ONSSA Indexed Pages\n\n")
        f.write(f"Total: {len(results)} pages indexed\n\n")
        for r in results:
            f.write(f"- [{r['title']}]({r['url']})\n")

    print(f"\nDone: {len(results)} pages scraped, {len(failed)} failed")
    if failed:
        print(f"Failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
