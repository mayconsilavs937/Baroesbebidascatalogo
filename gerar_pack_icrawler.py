#!/usr/bin/env python3
import shutil
from pathlib import Path

from icrawler.builtin import GoogleImageCrawler
from PIL import Image
from rembg import remove


PRODUTOS = [
    "Absolut Elyx vodka bottle",
    "Absolut vodka bottle",
    "Aperol bottle",
    "Ballantines whisky bottle",
    "Beefeater gin bottle",
    "Belvedere vodka bottle",
    "Johnnie Walker Black Label bottle",
    "Johnnie Walker Blue Label bottle",
    "Bombay Sapphire gin bottle",
    "Buchanans 12 bottle",
    "Cachaca 51 bottle",
    "Campari bottle",
    "Chivas Regal 12 bottle",
    "Ciroc vodka bottle",
    "Johnnie Walker Gold Label bottle",
    "Gordons gin bottle",
    "Grey Goose bottle",
    "Jack Daniels bottle",
    "Jack Daniels Apple bottle",
    "Jack Daniels Fire bottle",
    "Jack Daniels Honey bottle",
    "Jagermeister bottle",
    "Jameson bottle",
    "Licor 43 bottle",
    "Malibu rum bottle",
    "Old Parr bottle",
    "Pitu bottle",
    "Johnnie Walker Red Label bottle",
    "Smirnoff bottle",
    "Tanqueray bottle",
    "Tanqueray Sevilla bottle",
    "Velho Barreiro bottle",
    "White Horse whisky bottle",
    "Ypioca bottle",
]


def process_product(keyword: str, temp_root: Path, out_dir: Path) -> bool:
    nome = keyword.replace(" ", "_").lower()
    temp_dir = temp_root / nome
    temp_dir.mkdir(parents=True, exist_ok=True)

    crawler = GoogleImageCrawler(storage={"root_dir": str(temp_dir)})
    crawler.crawl(keyword=keyword, max_num=3)

    for file_path in sorted(temp_dir.iterdir()):
        if not file_path.is_file():
            continue
        try:
            img = Image.open(file_path).convert("RGBA")
            img_sem_fundo = remove(img)
            img_sem_fundo.save(out_dir / f"{nome}.png")
            return True
        except Exception:
            continue
    return False


def main():
    out_dir = Path("pack")
    temp_root = Path("temp")
    out_dir.mkdir(exist_ok=True)
    temp_root.mkdir(exist_ok=True)

    ok = 0
    fail = 0

    for produto in PRODUTOS:
        if process_product(produto, temp_root, out_dir):
            print(f"OK: {produto}")
            ok += 1
        else:
            print(f"FALHOU: {produto}")
            fail += 1

    # Limpa temporarios ao final para nao sujar o projeto.
    shutil.rmtree(temp_root, ignore_errors=True)

    print(f"\nPACK gerado em ./pack | sucesso: {ok} | falhas: {fail}")


if __name__ == "__main__":
    main()
