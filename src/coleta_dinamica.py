import csv
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_DIR = Path(__file__).resolve().parent.parent
BASE_URL = "https://agenciabrasil.ebc.com.br"

KEYWORDS_PCD = [
    "pcd", "pessoa com deficiência", "pessoas com deficiência", "deficiente",
    "deficientes", "deficiência", "lei de cotas", "cota para pcd",
    "cotas para pessoas com deficiência", "estatuto da pessoa com deficiência",
    "lei brasileira de inclusão", "lbi", "capacitismo", "bpc",
    "benefício de prestação continuada", "reabilitação profissional",
    "cadeirante", "cadeirantes", "mobilidade reduzida", "surdo", "surdos",
    "surdez", "deficiência auditiva", "cego", "cegos", "cegueira",
    "baixa visão", "deficiência visual", "autismo", "autista", "autistas",
    "transtorno do espectro autista", "neurodivergente", "neurodiversidade",
    "síndrome de down", "deficiência intelectual", "paralímpico",
    "paralímpica", "acessibilidade", "acessível", "libras", "braille",
    "audiodescrição", "tecnologia assistiva",
]


def extrair_titulo_limpo(link_tag) -> str:
    cabecalho = link_tag.find(["h1", "h2", "h3"])
    if cabecalho:
        return cabecalho.get_text(" ", strip=True)
    return link_tag.get_text(" ", strip=True)


def realizar_scraping_dinamico():
    print("Iniciando scraping dinâmico acumulado com Selenium...")

    options = Options()
    options.add_argument("--headless")
    driver = webdriver.Chrome(options=options)

    try:
        url = "https://agenciabrasil.ebc.com.br/tags/pessoas-com-deficiencia"
        driver.get(url)
        driver.implicitly_wait(10)

        raw_dir = BASE_DIR / "data" / "raw"
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / "pagina_dinamica.html").write_text(driver.page_source, encoding="utf-8")

        proc_dir = BASE_DIR / "data" / "processed"
        proc_dir.mkdir(parents=True, exist_ok=True)
        path_csv = proc_dir / "noticias_pcd.csv"
        path_txt = proc_dir / "noticias_pcd.txt"

        existentes = []
        if path_csv.exists():
            with open(path_csv, "r", encoding="utf-8") as f:
                existentes = list(csv.DictReader(f))

        links_vistos = {urljoin(BASE_URL, item["link"]) for item in existentes if item.get("link")}
        manchetes_vistas = {item["manchete"].strip().lower() for item in existentes if item.get("manchete")}

        soup = BeautifulSoup(driver.page_source, "html.parser")
        novas = []

        for link in soup.find_all("a", href=True):
            href = link["href"]
            if "/noticia/" not in href:
                continue

            manchete = extrair_titulo_limpo(link)
            texto_card = link.get_text(" ", strip=True).lower()
            manchete_lower = manchete.lower()

            if len(manchete.split()) >= 4 and any(kw in texto_card for kw in KEYWORDS_PCD):
                url_completa = urljoin(BASE_URL, href)
                if url_completa not in links_vistos and manchete_lower not in manchetes_vistas:
                    links_vistos.add(url_completa)
                    manchetes_vistas.add(manchete_lower)
                    novas.append({"manchete": manchete, "link": url_completa})

        acumulado = existentes + novas

        with open(path_csv, "w", newline="", encoding="utf-8") as f_csv:
            writer = csv.DictWriter(f_csv, fieldnames=["manchete", "link"])
            writer.writeheader()
            writer.writerows(acumulado)

        with open(path_txt, "w", encoding="utf-8") as f_txt:
            for item in acumulado:
                f_txt.write(f"{item['manchete']} - {item['link']}\n")

        print(f"Sucesso! +{len(novas)} novas | Total acumulado: {len(acumulado)} notícias PcD.")
    finally:
        driver.quit()


if __name__ == "__main__":
    realizar_scraping_dinamico()