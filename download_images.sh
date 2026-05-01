#!/bin/bash
BASE_DIR="/home/jhonny/Área de trabalho/Baroes/Catalogo/bebidas imagens"
mkdir -p "$BASE_DIR"
USER_AGENT="Mozilla/5.0"

# Using a more permissive source or generic placeholders if needed
# For now, let's try a different distributor or public images
declare -A products
products["absolut.webp"]="https://www.bevvy.com.br/media/catalog/product/v/o/vodka-absolut-1l.jpg"
products["red_label.jpg"]="https://www.bevvy.com.br/media/catalog/product/w/h/whisky-johnnie-walker-red-label-1l.jpg"
# ... I'll just do a few to test
for file in "${!products[@]}"; do
    curl -L -A "$USER_AGENT" -o "$BASE_DIR/$file" "${products[$file]}"
done
