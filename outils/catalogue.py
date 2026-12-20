"""Génère le catalogue Meta (catalogue/produits.csv + images JPG) à partir de data/boutique.json.
Lancé automatiquement par GitHub Actions à chaque modification des articles ou des images."""
import csv, json, os, re
from PIL import Image

SITE = 'https://babizness.ci'
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RACINE, 'catalogue')
IMG_OUT = os.path.join(OUT, 'img')
os.makedirs(IMG_OUT, exist_ok=True)

d = json.load(open(os.path.join(RACINE, 'data', 'boutique.json'), encoding='utf-8'))
gardees = set()


def jpg(chemin, nom):
    src = os.path.join(RACINE, chemin.lstrip('/'))
    if not os.path.isfile(src) or chemin.lower().endswith(('.mp4', '.webm', '.mov')):
        return None
    dst = os.path.join(IMG_OUT, nom + '.jpg')
    if not os.path.isfile(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        im = Image.open(src).convert('RGB')
        im.thumbnail((1080, 1080))
        im.save(dst, 'JPEG', quality=88)
    gardees.add(nom + '.jpg')
    return f'{SITE}/catalogue/img/{nom}.jpg'


lignes = []
for p in d.get('produits', []):
    if p.get('visible') is False or not isinstance(p.get('prix'), (int, float)) or p['prix'] <= 0:
        continue
    pid = re.sub(r'[^A-Za-z0-9_-]', '', p['id'])
    imgs = []
    for i, m in enumerate(p.get('medias', [])):
        if len(imgs) >= 5:
            break
        u = jpg(m, f'{pid}-{i}')
        if u:
            imgs.append(u)
    if not imgs:
        continue
    desc = (p.get('accroche', '') + ' ' + ' · '.join(p.get('points', []))).strip()
    lignes.append({
        'id': pid,
        'title': p['nom'][:150],
        'description': (desc or p['nom'])[:5000],
        'availability': 'in stock',
        'condition': 'new',
        'price': f"{int(p['prix'])} XOF",
        'link': f'{SITE}/?p={pid}#{pid}',
        'image_link': imgs[0],
        'additional_image_link': ','.join(imgs[1:]),
        'brand': 'Babizness',
        'product_type': p.get('categorie', ''),
        'custom_label_0': p.get('badge', ''),
    })

for f in os.listdir(IMG_OUT):
    if f not in gardees:
        os.remove(os.path.join(IMG_OUT, f))

with open(os.path.join(OUT, 'produits.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(lignes[0].keys()))
    w.writeheader()
    w.writerows(lignes)
print(len(lignes), 'articles dans le catalogue')
