import csv
import time
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent.parent
BASE_URL = "https://agenciabrasil.ebc.com.br"

# Paginação profunda nas tags temáticas dedicadas a PcD/Acessibilidade e na editoria de Direitos Humanos
URLS_COLETA = (
    [f"https://agenciabrasil.ebc.com.br/tags/pessoas-com-deficiencia?page={p}" for p in range(0, 10)]
    + [f"https://agenciabrasil.ebc.com.br/tags/acessibilidade?page={p}" for p in range(0, 8)]
    + [f"https://agenciabrasil.ebc.com.br/direitos-humanos?page={p}" for p in range(0, 6)]
)

HEADERS = {
    "User-Agent": "INFNET-PainelODS-IncluaTech (material didatico; contato: carolina.passos@al.infnet.edu.br)"
}

# Vocabulário específico e abrangente do domínio PcD (sem termos genéricos como "trabalho" ou "inclusão")
KEYWORDS_PCD = [
    # Identidade, direitos e legislação
    "pcd",
    "pessoa com deficiência",
    "pessoas com deficiência",
    "deficiente",
    "deficientes",
    "deficiência",
    "lei de cotas",
    "cota para pcd",
    "cotas para pessoas com deficiência",
    "estatuto da pessoa com deficiência",
    "lei brasileira de inclusão",
    "lbi",
    "capacitismo",
    "bpc",
    "benefício de prestação continuada",
    "reabilitação profissional",
    # Tipos de deficiência e neurodivergência
    "cadeirante",
    "cadeirantes",
    "mobilidade reduzida",
    "surdo",
    "surdos",
    "surdez",
    "deficiência auditiva",
    "cego",
    "cegos",
    "cegueira",
    "baixa visão",
    "deficiência visual",
    "autismo",
    "autista",
    "autistas",
    "transtorno do espectro autista",
    "neurodivergente",
    "neurodiversidade",
    "síndrome de down",
    "deficiência intelectual",
    "paralímpico",
    "paralímpica",
    # Recursos e tecnologia assistiva
    "acessibilidade",
    "acessível",
    "libras",
    "braille",
    "audiodescrição",
    "tecnologia assistiva",
]


def carregar_existentes(path_csv: Path) -> list[dict]:
    if not path_csv.exists():
        return []
    with open(path_csv, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def extrair_titulo_limpo(link_tag) -> str:
    """Extrai exclusivamente a manchete (h1/h2) evitando misturar o parágrafo de resumo."""
    cabecalho = link_tag.find(["h1", "h2", "h3"])
    if cabecalho:
        return cabecalho.get_text(" ", strip=True)
    return link_tag.get_text(" ", strip=True)


def raspar_noticias_pcd():
    print("Iniciando coleta acumulada de notícias sobre PcD (Agência Brasil)...")

    path_dir = BASE_DIR / "data" / "processed"
    path_dir.mkdir(parents=True, exist_ok=True)
    path_csv = path_dir / "noticias_pcd.csv"
    path_txt = path_dir / "noticias_pcd.txt"

    existentes = carregar_existentes(path_csv)
    links_vistos = {urljoin(BASE_URL, item["link"]) for item in existentes if item.get("link")}
    manchetes_vistas = {item["manchete"].strip().lower() for item in existentes if item.get("manchete")}

    novas = []

    for idx, url in enumerate(URLS_COLETA):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=30)
            if resp.status_code == 404:
                continue
            resp.raise_for_status()
        except requests.RequestException as e:
            print(f"Aviso ao acessar {url}: {e}")
            continue

        soup = BeautifulSoup(resp.text, "html.parser")

        for link in soup.find_all("a", href=True):
            href = link["href"]
            if "/noticia/" not in href:
                continue

            manchete = extrair_titulo_limpo(link)
            texto_card = link.get_text(" ", strip=True).lower()
            manchete_lower = manchete.lower()

            if len(manchete.split()) < 4:
                continue

            # Aceita se a manchete ou o texto do card contiver termo específico PcD
            if not any(kw in texto_card for kw in KEYWORDS_PCD):
                continue

            url_completa = urljoin(BASE_URL, href)
            if url_completa not in links_vistos and manchete_lower not in manchetes_vistas:
                links_vistos.add(url_completa)
                manchetes_vistas.add(manchete_lower)
                novas.append({"manchete": manchete, "link": url_completa})

        if idx < len(URLS_COLETA) - 1:
            time.sleep(1.5)

    acumulado = existentes + novas

    if not acumulado:
        print("Aviso: Nenhuma notícia PcD encontrada.")
        return

    with open(path_csv, "w", newline="", encoding="utf-8") as f_csv:
        writer = csv.DictWriter(f_csv, fieldnames=["manchete", "link"])
        writer.writeheader()
        writer.writerows(acumulado)

    with open(path_txt, "w", encoding="utf-8") as f_txt:
        for item in acumulado:
            f_txt.write(f"{item['manchete']} - {item['link']}\n")

    print(f"Coleta concluída! +{len(novas)} novas manchetes | Total acumulado: {len(acumulado)} notícias PcD.")


if __name__ == "__main__":
    raspar_noticias_pcd()