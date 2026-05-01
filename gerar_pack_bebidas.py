#!/usr/bin/env python3
import os
import zipfile
from io import BytesIO

import requests
from PIL import Image
from rembg import remove


PRODUTOS = {
    "absolut_elyx": "https://www.absolut.com/wp-content/uploads/elyx-bottle.png",
    "absolut": "https://www.absolut.com/wp-content/uploads/absolut-original.png",
    "aperol": "https://www.aperol.com/content/dam/aperol/products/aperol.png",
    "ballantines": "https://static.whiskybase.com/storage/whiskies/1/7/1745/large/ballantines-finest.jpg",
    "beefeater": "https://www.beefeatergin.com/en/wp-content/uploads/sites/2/2019/06/beefeater-london-dry.png",
    "belvedere": "https://www.belvederevodka.com/content/dam/belvedere/products/pure.png",
    "black_label": "https://www.johnniewalker.com/content/dam/diageo/johnnie-walker/global/product-assets/black-label.png",
    "blue_label": "https://www.johnniewalker.com/content/dam/diageo/johnnie-walker/global/product-assets/blue-label.png",
    "bombay": "https://www.bombaysapphire.com/content/dam/bombay/global/products/distilled-london-dry-gin.png",
    "buchanans": "https://www.buchananswhisky.com/media/1107/buchanans-deluxe-12.png",
    "cachaca_51": "https://www.cachaca51.com.br/wp-content/uploads/2020/07/51.png",
    "campari": "https://www.campari.com/content/dam/campari/products/campari.png",
    "chivas": "https://www.chivas.com/content/dam/chivas/products/chivas-12.png",
    "ciroc": "https://www.ciroc.com/content/dam/diageo/ciroc/global/product-assets/ciroc-original.png",
    "gold_label": "https://www.johnniewalker.com/content/dam/diageo/johnnie-walker/global/product-assets/gold-label.png",
    "gordons": "https://www.gordonsgin.com/content/dam/diageo/gordons/global/product-assets/gordons.png",
    "grey_goose": "https://www.greygoose.com/content/dam/greygoose/products/original.png",
    "jack": "https://www.jackdaniels.com/sites/default/files/styles/product_image/public/2020-01/OldNo7.png",
    "jack_apple": "https://www.jackdaniels.com/sites/default/files/styles/product_image/public/2020-01/JD-Apple.png",
    "jack_fire": "https://www.jackdaniels.com/sites/default/files/styles/product_image/public/2020-01/JD-Fire.png",
    "jack_honey": "https://www.jackdaniels.com/sites/default/files/styles/product_image/public/2020-01/JD-Honey.png",
    "jager": "https://www.jagermeister.com/content/dam/jagermeister/global/products/jagermeister.png",
    "jameson": "https://www.jamesonwhiskey.com/content/dam/jameson/products/jameson-original.png",
    "licor43": "https://www.licor43.com/content/dam/licor43/products/licor43.png",
    "malibu": "https://www.maliburumdrinks.com/content/dam/malibu/products/malibu-original.png",
    "old_parr": "https://www.thebar.com/content/dam/thebar/products/old-parr-12.png",
    "pitu": "https://www.pitu.com.br/wp-content/uploads/2019/07/pitu.png",
    "red_label": "https://www.johnniewalker.com/content/dam/diageo/johnnie-walker/global/product-assets/red-label.png",
    "smirnoff": "https://www.smirnoff.com/content/dam/diageo/smirnoff/global/product-assets/smirnoff-no21.png",
    "tanqueray": "https://www.tanqueray.com/content/dam/diageo/tanqueray/global/products/tanqueray.png",
    "tanqueray_sevilla": "https://www.tanqueray.com/content/dam/diageo/tanqueray/global/products/sevilla.png",
    "velho_barreiro": "https://www.velhobarreiro.com.br/wp-content/uploads/2020/08/velho-barreiro.png",
    "white_horse": "https://static.whiskybase.com/storage/whiskies/2/1/2150/large/white-horse.jpg",
    "ypioca": "https://www.ypioca.com.br/wp-content/uploads/2020/08/ypioca.png",
}


def main():
    headers = {"User-Agent": "Mozilla/5.0"}
    os.makedirs("pack_bebidas", exist_ok=True)
    arquivos = []

    for nome, url in PRODUTOS.items():
        try:
            resp = requests.get(url, headers=headers, timeout=30)
            if resp.status_code != 200:
                print(f"Erro HTTP {resp.status_code}: {nome}")
                continue

            img = Image.open(BytesIO(resp.content)).convert("RGBA")
            img_sem_fundo = remove(img)
            caminho = f"pack_bebidas/{nome}.png"
            img_sem_fundo.save(caminho)
            arquivos.append(caminho)
            print(f"OK: {nome}")
        except Exception as exc:
            print(f"Falhou: {nome} -> {exc}")

    with zipfile.ZipFile("PACK_BEBIDAS_PREMIUM.zip", "w", compression=zipfile.ZIP_DEFLATED) as zipf:
        for file in arquivos:
            zipf.write(file, arcname=os.path.basename(file))

    print(f"\nPACK_BEBIDAS_PREMIUM.zip gerado com {len(arquivos)} imagens.")


if __name__ == "__main__":
    main()
