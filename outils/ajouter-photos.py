"""Ajoute les photos d'un dossier à la page pangea.website/photos/.

    python outils/ajouter-photos.py "C:\\chemin\\du\\dossier"      ajoute les photos du dossier
    python outils/ajouter-photos.py --retirer soiree-1a2b3c4d          retire une photo (nom affiché dans la liste)
    python outils/ajouter-photos.py --liste                            liste les photos en ligne

Pour chaque photo : redressée selon l'appareil, réduite (grande 2400 px, miniature 900 px),
et débarrassée de ses métadonnées (position GPS, appareil...). Les doublons sont ignorés.
Les photos sont triées par heure de prise de vue. Ensuite : git add, commit et push pour publier.
"""
import hashlib, json, os, sys
from datetime import datetime
from PIL import Image, ImageOps

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = os.path.join(RACINE, 'assets', 'img', 'soiree')
LISTE = os.path.join(RACINE, 'photos', 'photos.json')
EXT = ('.jpg', '.jpeg', '.png', '.webp', '.tif', '.tiff')


def lire():
    try:
        return json.load(open(LISTE, encoding='utf-8'))
    except FileNotFoundError:
        return []


def ecrire(liste):
    liste.sort(key=lambda p: (p.get('prise', ''), p['nom']))
    with open(LISTE, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(liste, f, ensure_ascii=False, indent=1)
        f.write('\n')


def date_prise(im):
    try:
        exif = im.getexif()
        d = exif.get_ifd(0x8769).get(36867) or exif.get(306)
        return datetime.strptime(d, '%Y:%m:%d %H:%M:%S').isoformat()
    except Exception:
        return ''


def enregistrer(im, chemin, cote, qualite):
    im = im.copy()
    im.thumbnail((cote, cote), Image.LANCZOS)
    im.save(chemin, 'JPEG', quality=qualite, optimize=True, progressive=True)   # aucune métadonnée recopiée
    return im.size


def ajouter(source):
    os.makedirs(DOSSIER, exist_ok=True)
    liste = lire()
    connus = {p['nom'] for p in liste}
    fichiers = sorted(f for f in os.listdir(source) if f.lower().endswith(EXT))
    if not fichiers:
        print('Aucune photo (jpg, png, webp, tif) dans', source)
    ajoutees = 0
    for f in fichiers:
        chemin = os.path.join(source, f)
        nom = 'soiree-' + hashlib.sha1(open(chemin, 'rb').read()).hexdigest()[:8]
        if nom in connus:
            print('déjà en ligne :', f)
            continue
        with Image.open(chemin) as brut:
            prise = date_prise(brut)
            im = ImageOps.exif_transpose(brut).convert('RGB')
        l, h = enregistrer(im, os.path.join(DOSSIER, nom + '.jpg'), 2400, 84)
        enregistrer(im, os.path.join(DOSSIER, nom + '-m.jpg'), 900, 78)
        liste.append({'nom': nom, 'grande': f'/assets/img/soiree/{nom}.jpg', 'miniature': f'/assets/img/soiree/{nom}-m.jpg',
                      'largeur': l, 'hauteur': h, 'legende': '', 'prise': prise, 'origine': f})
        connus.add(nom)
        ajoutees += 1
        print('ajoutée :', f, '->', nom)
    ecrire(liste)
    print(f'{ajoutees} photo(s) ajoutée(s), {len(liste)} en tout. Publiez avec git add -A, git commit, git push.')


def retirer(nom):
    liste = lire()
    reste = [p for p in liste if p['nom'] != nom]
    if len(reste) == len(liste):
        print('Photo introuvable :', nom)
        return
    for suffixe in ('.jpg', '-m.jpg'):
        try:
            os.remove(os.path.join(DOSSIER, nom + suffixe))
        except FileNotFoundError:
            pass
    ecrire(reste)
    print('retirée :', nom, f'({len(reste)} en ligne). Publiez avec git add -A, git commit, git push.')


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args:
        print(__doc__)
    elif args[0] == '--liste':
        for p in lire():
            print(p['nom'], p.get('prise', ''), p.get('origine', ''), p.get('legende', ''))
    elif args[0] == '--retirer' and len(args) == 2:
        retirer(args[1])
    else:
        ajouter(args[0])
