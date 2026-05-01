#!/usr/bin/env python3
import argparse
import json
import re
import shutil
import urllib.parse
import urllib.request
from pathlib import Path


SEARCH_MAP = {
    "Absolut Elyx 750ml": "Absolut Elyx",
    "Absolut Regular 1L": "Absolut vodka",
    "Aperol 750ml": "Aperol",
    "Ballantines Finest 1L": "Ballantine's Finest",
    "Beefeater London Dry 750ml": "Beefeater Gin",
    "Belvedere Pure 700ml": "Belvedere Vodka",
    "Black Label 1L": "Johnnie Walker Black Label",
    "Blue Label 750ml": "Johnnie Walker Blue Label",
    "Bombay Sapphire 750ml": "Bombay Sapphire",
    "Buchanan's 12 Anos 1L": "Buchanan's Deluxe",
    "Cacha?a 51 1L": "Cacha?a 51",
    "Campari 900ml": "Campari",
    "Chivas Regal 12 Anos 1L": "Chivas Regal 12",
    "Ciroc Regular 750ml": "Ciroc vodka",
    "Gold Label 750ml": "Johnnie Walker Gold Label",
    "Gordon's London Dry 750ml": "Gordon's Gin",
    "Grey Goose 750ml": "Grey Goose vodka",
    "Jack Daniel's 1L": "Jack Daniel's Old No. 7",
    "Jack Daniel's Apple 1L": "Jack Daniel's Tennessee Apple",
    "Jack Daniel's Fire 1L": "Jack Daniel's Tennessee Fire",
    "Jack Daniel's Honey 1L": "Jack Daniel's Tennessee Honey",
    "Jagermeister 700ml": "J?germeister",
    "Jameson 1L": "Jameson whiskey",
    "Licor 43 700ml": "Licor 43",
    "Malibu 750ml": "Malibu rum",
    "Old Parr 12 Anos 1L": "Old Parr whisky",
    "Pit? 1L": "Pit?",
    "Red Label 1L": "Johnnie Walker Red Label",
    "Smirnoff 998ml": "Smirnoff No. 21",
    "Tanqueray London Dry 750ml": "Tanqueray London Dry Gin",
    "Tanqueray Sevilla 700ml": "Tanqueray Flor de Sevilla",
    "Tequila Jose Cuervo Gold 750ml": "Jose Cuervo Especial Gold",
    "Tequila Jose Cuervo Silver 750ml": "Jose Cuervo Especial Silver",
    "Velho Barreiro 910ml": "Velho Barreiro",
    "White Horse 1L": "White Horse whisky",
    "Ypioca Prata 965ml": "Ypioca",
}


def parse_catalog_entries(index_html: Path):
    html = index_html.read_text(encoding="utf-8")
    return re.findall(
        r'\{nome:"([^"]+)",\s*preco:[^,]+,\s*imagem:"([^"]+)",\s*cat:"([^"]+)"\}',
        html,
    )


def fetch_json(url: str, headers: dict):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_bytes(url: str, headers: dict):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=45) as resp:
        return resp.read()


def try_download_from_wikipedia(product_name: str, target: Path, headers: dict) -> bool:
    query = SEARCH_MAP.get(product_name, product_name)
    for lang in ("en", "pt"):
        try:
            api = (
                f"https://{lang}.wikipedia.org/w/api.php"
                f"?action=query&list=search&srsearch={urllib.parse.quote(query)}&format=json&utf8=1"
            )
            results = fetch_json(api, headers).get("query", {}).get("search", [])
            for result in results[:8]:
                title = urllib.parse.quote(result["title"])
                summary_url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{title}"
                summary = fetch_json(summary_url, headers)
                thumb = summary.get("thumbnail", {}).get("source")
                if not thumb:
                    continue
                data = fetch_bytes(thumb, headers)
                if len(data) < 2500:
                    continue
                target.write_bytes(data)
                return True
        except Exception:
            continue
    return False


def try_copy_local_fallback(filename: str, target: Path, legacy_dir: Path) -> bool:
    candidates = [
        legacy_dir / filename,
        legacy_dir / filename.replace(".jpg", ".webp"),
        legacy_dir / filename.replace("_1l", ""),
        legacy_dir / filename.replace("ballantines_finest", "ballantines_1l"),
        legacy_dir / filename.replace("bombay_sapphire", "bombay"),
        legacy_dir / filename.replace("buchanans", "buchanans_1l"),
        legacy_dir / filename.replace("chivas_12", "chivas_12_1l"),
        legacy_dir / filename.replace("jack_daniels", "jack_daniels_1l"),
        legacy_dir / filename.replace("jack_apple", "jack-daniels-apple"),
        legacy_dir / filename.replace("jack_fire", "jack_fire_1l"),
        legacy_dir / filename.replace("jack_honey", "jack_honey_1l"),
        legacy_dir / filename.replace("old_parr", "old_parr_1l"),
        legacy_dir / filename.replace("51.jpg", "cachaca_51.webp"),
        legacy_dir / filename.replace("white_horse_1l.jpg", "white_horse_1l.webp"),
    ]
    source = next((p for p in candidates if p.exists() and p.stat().st_size > 2000), None)
    if not source:
        return False
    if source.resolve() != target.resolve():
        shutil.copyfile(source, target)
    return True


def validate_all_images_exist(catalog_dir: Path):
    html = (catalog_dir / "index.html").read_text(encoding="utf-8")
    paths = re.findall(r'imagem:"([^"]+)"', html)
    missing = [p for p in paths if not (catalog_dir / p).exists()]
    return len(paths), missing


def main():
    parser = argparse.ArgumentParser(
        description="Baixa imagens das bebidas do catalogo e aplica fallback local."
    )
    parser.add_argument(
        "--catalog-dir",
        default="catalogo oficial",
        help="Pasta que contem index.html do catalogo (default: catalogo oficial).",
    )
    args = parser.parse_args()

    root_dir = Path.cwd()
    catalog_dir = (root_dir / args.catalog_dir).resolve()
    index_html = catalog_dir / "index.html"
    output_dir = catalog_dir / "bebidas imagens"
    legacy_dir = catalog_dir / "imagens"

    if not index_html.exists():
        raise SystemExit(f"Arquivo nao encontrado: {index_html}")

    output_dir.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": "Mozilla/5.0 CatalogoBot/1.0"}
    entries = parse_catalog_entries(index_html)

    downloaded = 0
    copied = 0
    failed = []

    for product_name, image_path, _ in entries:
        filename = Path(image_path).name
        target = output_dir / filename

        if try_download_from_wikipedia(product_name, target, headers):
            downloaded += 1
            print(f"[download] {filename}")
            continue

        if try_copy_local_fallback(filename, target, legacy_dir):
            copied += 1
            print(f"[fallback] {filename}")
            continue

        failed.append((product_name, filename))
        print(f"[erro] {filename}")

    total, missing = validate_all_images_exist(catalog_dir)
    print("\nResumo")
    print(f"- produtos: {len(entries)}")
    print(f"- baixadas online: {downloaded}")
    print(f"- fallback local: {copied}")
    print(f"- falhas: {len(failed)}")
    print(f"- imagens referenciadas no index.html: {total}")
    print(f"- imagens faltando no disco: {len(missing)}")

    if failed:
        print("\nFalhas por produto:")
        for name, fn in failed:
            print(f"- {name} -> {fn}")

    if missing:
        print("\nArquivos faltando no index.html:")
        for m in missing:
            print(f"- {m}")


if __name__ == "__main__":
    main()
