#!/usr/bin/env python3
import os
from io import BytesIO
from pathlib import Path

import requests
from PIL import Image
from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive
from rembg import remove


URLS = {
    "absolut": "https://www.absolut.com/wp-content/uploads/absolut-original.png",
    "absolut_elyx": "https://www.absolut.com/wp-content/uploads/elyx-bottle.png",
    "jack": "https://www.jackdaniels.com/sites/default/files/styles/product_image/public/2020-01/OldNo7.png",
    "jack_apple": "https://www.jackdaniels.com/sites/default/files/styles/product_image/public/2020-01/JD-Apple.png",
    "jack_fire": "https://www.jackdaniels.com/sites/default/files/styles/product_image/public/2020-01/JD-Fire.png",
    "jack_honey": "https://www.jackdaniels.com/sites/default/files/styles/product_image/public/2020-01/JD-Honey.png",
    "smirnoff": "https://www.smirnoff.com/content/dam/diageo/smirnoff/global/product-assets/smirnoff-no21.png",
    "bombay": "https://www.bombaysapphire.com/content/dam/bombay/global/products/distilled-london-dry-gin.png",
    "tanqueray": "https://www.tanqueray.com/content/dam/diageo/tanqueray/global/products/tanqueray.png",
    "beefeater": "https://www.beefeatergin.com/en/wp-content/uploads/sites/2/2019/06/beefeater-london-dry.png",
    "gordons": "https://www.gordonsgin.com/content/dam/diageo/gordons/global/product-assets/gordons.png",
    "grey_goose": "https://www.greygoose.com/content/dam/greygoose/products/original.png",
    "ciroc": "https://www.ciroc.com/content/dam/diageo/ciroc/global/product-assets/ciroc-original.png",
}


def google_login() -> GoogleDrive:
    gauth = GoogleAuth()
    gauth.LocalWebserverAuth()
    return GoogleDrive(gauth)


def create_drive_folder(drive: GoogleDrive, name: str) -> str:
    folder = drive.CreateFile(
        {"title": name, "mimeType": "application/vnd.google-apps.folder"}
    )
    folder.Upload()
    return folder["id"]


def download_image(url: str, headers: dict) -> Image.Image:
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    return Image.open(BytesIO(resp.content)).convert("RGBA")


def upload_to_drive(drive: GoogleDrive, folder_id: str, local_path: Path) -> None:
    file_drive = drive.CreateFile(
        {"title": local_path.name, "parents": [{"id": folder_id}]}
    )
    file_drive.SetContentFile(str(local_path))
    file_drive.Upload()


def main():
    headers = {"User-Agent": "Mozilla/5.0"}
    output_dir = Path("bebidas")
    output_dir.mkdir(exist_ok=True)

    fallback_dir = Path("catalogo oficial/bebidas imagens")

    print("Autenticando no Google...")
    drive = google_login()
    folder_id = create_drive_folder(drive, "PACK_BEBIDAS_PREMIUM")
    print("Pasta criada no Drive.")

    ok = 0
    fail = 0

    for nome, url in URLS.items():
        output_path = output_dir / f"{nome}.png"
        try:
            try:
                img = download_image(url, headers)
            except Exception:
                # Fallback: usa imagem local do catalogo se a URL oficial estiver bloqueada.
                local_fallback = fallback_dir / f"{nome}.jpg"
                if not local_fallback.exists():
                    local_fallback = fallback_dir / f"{nome}.png"
                if not local_fallback.exists():
                    raise
                img = Image.open(local_fallback).convert("RGBA")

            img_no_bg = remove(img)
            img_no_bg.save(output_path)
            upload_to_drive(drive, folder_id, output_path)
            print(f"OK: {nome}")
            ok += 1
        except Exception as exc:
            print(f"Falhou: {nome} -> {exc}")
            fail += 1

    print(f"\nConcluido: {ok} OK, {fail} falhas.")
    print("Veja no Google Drive a pasta PACK_BEBIDAS_PREMIUM.")


if __name__ == "__main__":
    main()
