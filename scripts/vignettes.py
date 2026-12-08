#!/usr/bin/env python3
"""Génère les vignettes WebP des captures affichées dans les fiches.

Nécessite Pillow (python3 -m pip install Pillow). À relancer après l’ajout ou le
remplacement d’une capture, puis lancer scripts/build.py. Les originaux restent
inchangés : ils sont ouverts par la visionneuse et par les liens des vignettes.
"""

import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = Path("assets/vignettes")
MANIFEST = OUT / "manifest.json"
# Cadre d’une vignette : environ 440 × 230 pixels à l’écran, doublé pour les écrans haute densité.
DEFAULT_BOX = (880, 460)
# Les captures Téléo occupent toute la largeur de la fiche : elles gardent leur taille d’origine.
WIDE_GALLERIES = {"teleo-group"}
WIDE_BOX = (1800, 1800)
QUALITY = 82


def sha256(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def target_for(src):
    return (OUT / src).with_suffix(".webp").as_posix()


def make_thumbnail(src, box):
    with Image.open(ROOT / src) as image:
        image.load()
        has_alpha = image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info)
        image = image.convert("RGBA" if has_alpha else "RGB")
        # Les captures d’écran opaques n’ont pas besoin de canal alpha.
        if has_alpha and image.getchannel("A").getextrema() == (255, 255):
            image = image.convert("RGB")
        image.thumbnail(box, Image.Resampling.LANCZOS)
        target = ROOT / target_for(src)
        target.parent.mkdir(parents=True, exist_ok=True)
        image.save(target, "WEBP", quality=QUALITY, method=6)
        return image.size


def main():
    pages = json.loads((ROOT / "data/project-pages.json").read_text(encoding="utf-8"))
    boxes = {}
    for page in pages:
        for image in page["gallery"]:
            boxes[image["src"]] = WIDE_BOX if page["slug"] in WIDE_GALLERIES else DEFAULT_BOX

    previous = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8")) if (ROOT / MANIFEST).is_file() else {}
    manifest, created, kept, skipped = {}, 0, 0, []
    for src, box in sorted(boxes.items()):
        digest = sha256(src)
        entry = previous.get(src)
        if (entry and entry["source_sha256"] == digest and entry["box"] == list(box)
                and (ROOT / entry["src"]).is_file()):
            manifest[src] = entry
            kept += 1
            continue
        width, height = make_thumbnail(src, box)
        target = target_for(src)
        # Une vignette plus lourde que l’original n’apporte rien : l’original est alors conservé.
        if (ROOT / target).stat().st_size >= (ROOT / src).stat().st_size:
            (ROOT / target).unlink()
            with Image.open(ROOT / src) as original:
                width, height = original.size
            manifest[src] = {"src": src, "width": width, "height": height, "box": list(box), "source_sha256": digest}
            skipped.append(src)
            continue
        manifest[src] = {"src": target, "width": width, "height": height, "box": list(box), "source_sha256": digest}
        created += 1

    # Supprime les vignettes qui ne correspondent plus à aucune capture.
    expected = {entry["src"] for entry in manifest.values()}
    removed = 0
    for path in sorted((ROOT / OUT).rglob("*.webp")):
        if path.relative_to(ROOT).as_posix() not in expected:
            path.unlink()
            removed += 1

    (ROOT / MANIFEST).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    before = sum((ROOT / src).stat().st_size for src in manifest)
    after = sum((ROOT / entry["src"]).stat().st_size for entry in manifest.values())
    print(f"Vignettes : {created} créées, {kept} inchangées, {removed} supprimées, {len(skipped)} originaux conservés.")
    if manifest:
        print(f"Poids des images concernées : {before / 1024:.0f} Ko → {after / 1024:.0f} Ko.")


if __name__ == "__main__":
    main()
