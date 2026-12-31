---
name: design-image-reine
description: Style de maquette « image reine » appris de trois références (tableau de bord de studio sombre, configurateur de produit en matière, site éditorial de maison de vin). À utiliser pour concevoir ou refaire une page, un site vitrine, un configurateur, un devis en ligne ou un tableau de bord qui doit faire haut de gamme, cinématographique, « clean », ou quand on demande « le style des maquettes TikTok / Daniel », même sans nommer ce skill.
---

# Design « image reine »

L'image porte tout le luxe ; l'interface se tait. Une seule grande image de matière ou
de produit, éclairée comme en studio, prend 45 à 65 % de l'écran. Le reste tient en un
titre, une phrase et une action.

Test : retirer l'image. S'il reste une page « déjà jolie » (cartes, dégradés, ombres,
icônes partout), l'interface parle trop fort. S'il ne reste presque rien, c'est bon.

## Ce que les trois références ont en commun

1. **Une image par écran, cadrée comme une photo de produit.** Coupée par le bord,
   jamais centrée dans un cadre avec des marges égales. Une lumière principale rasante,
   chaude, venant de l'arrière ; le reste tombe dans l'ombre.
2. **Le fond de la page est celui de la photo.** Graphite sous le sac, bleu nuit sous
   l'interface du studio, papier ivoire derrière la bouteille. L'image fond dans la page.
3. **Un titre court et très grand** (1 à 4 mots, 2 lignes au plus), puis une seule
   phrase. L'écart de taille avec le texte courant est de 4 à 5 fois, sans palier entre.
4. **Une seule couleur d'accent, prise dans l'image**, à 5 % de la surface ou moins.
   Les photos sont étalonnées ensemble pour ne rien ajouter.
5. **Une action pleine par écran**. Les autres sont au trait ou en texte.
6. **La sélection se voit par un contour clair et une coche**, sans changer le fond.
7. **Les écrans forment une série** : même grille, même barre du haut, même place du
   titre. Seuls l'image et le contenu du panneau changent.

## Choisir le registre

| Le sujet | Registre | Fond | Titre | Accent |
|---|---|---|---|---|
| Outil, studio, suivi de projets | **Studio** | bleu nuit | grotesque très grasse, serrée | bleu vif |
| Produit à composer, matière, devis | **Atelier** | graphite chaud | serif italique | aucun : contour blanc |
| Maison, restaurant, vin, artisan | **Maison** | papier clair | serif très fine | couleur du produit |

Ne pas mélanger deux registres dans un même parcours. Les couleurs ci-dessous sont
relevées sur des photos d'écran sous une lampe jaune : ce sont des ordres de grandeur.
Prendre la couleur finale dans l'image du projet.

### Studio (tableau de bord)
- Fond `#081122` à `#0a1528`, texte blanc, filets blancs à 12-16 %.
- Colonne de navigation étroite (environ 17 %), séparée par un filet. Élément actif : aplat
  gris translucide avec contour fin. Liste « Récents » dessous, réglages tout en bas.
- Accueil par le prénom, en très grand sur deux lignes. À droite, deux chiffres isolés
  par un filet vertical, sans carte.
- Les projets sont des **couvertures** : image pleine carte, nom en capitales grasses en
  haut à gauche, référence, étape et barre de progression fine en bas. La première carte
  est plus large que les autres.
- Activité : lignes séparées par des filets, heure à droite. Pas de cartes.
- Page de collecte : mosaïque d'images jointives de tailles inégales, l'image choisie
  cernée de bleu, détails dans une colonne à droite.

### Atelier (configurateur)
- Fond `#202327` à `#2c2927`, réchauffé vers l'image.
- En haut : nom espacé à gauche, étapes numérotées au centre, étape active en pilule
  de verre. La numérotation est justifiée parce que l'ordre est réel.
- Gauche : gros plan qui sort par la gauche et le bas, un seul coin arrondi, légende en
  bas (nom en serif italique, deux lignes de texte). Droite : titre, phrase, choix.
- Chaque choix de matière montre **la vraie texture**, jamais une couleur unie.
- Changer un choix change la grande image en fondu, tout de suite.
- Sous un filet, trois faits courts avec icône au trait.
- Bouton « Continuer » blanc plein ; trait de progression discret en bas à gauche.

### Maison (éditorial clair)
- Papier gris neutre `#e8e6e0`, encre `#221c1b`, bouton `#6e1f2e`. Éviter le crème chaud et la
  serif très contrastée : c'est l'habillage que tout le monde génère.
- Titre en serif de caractère qui a un vrai gras (Old Standard TT 700, police d'étiquette ancienne), 72 à 90 px.
  Texte courant et boutons sans empattement.
- Gras réservé à ce qu'on cherche des yeux : titres, noms de vins, prix, valeurs des faits, choix actif. Les
  intitulés, légendes et descriptions restent en maigre, sinon plus rien ne ressort.
- La moitié de l'écran est une photo de table ou de lieu, à fond perdu, sans coin arrondi.
- Bandeau de couleur pleine en bas de l'écran pour la sélection du moment.
- Chaque photo de lieu porte en légende le lieu réel. Angles de 3 px sur les boutons, 0 sur les photos.
- Titres concrets (« Six vins, de Bordeaux à Reims. »), jamais de promesse vague.

## Obtenir l'image (à faire en premier)

Sans bonne image, ce style ne tient pas. Dans l'ordre :

1. **Photos réelles du client**, recadrées serré, assombries, étalonnées ensemble.
2. **Photos libres de droits, réelles** (Open Images, Flickr en CC BY 2.0). Voir « Vraies photos ».
   C'est le choix par défaut dès qu'on montre un lieu, un objet du commerce ou un aliment.
3. **Rendu 3D**, seulement pour une matière en gros plan (tissu, drapé), avec les scripts de `scripts/` (Blender en module Python, sans interface) :
   drapés, tissus, laine bouclée, canapé, matelas, tapis, siège. Voir plus bas.
4. **Génération d'image**, si l'utilisateur accepte d'y dépenser des crédits. Décrire la
   lumière avant l'objet : « macro de [matière], pli sculptural, lumière rasante chaude
   venant de l'arrière gauche, fond graphite sans couture, ombres profondes, 85 mm ».

Leçon apprise : la première version de `maison-verane` était tout en 3D (soies, arches, vignes
calculées) et a été jugée « trop IA ». Un paysage, un verre ou une bouteille en 3D se repère
tout de suite. Les vraies photos ont réglé le problème.

Ne jamais remplacer l'image par un dégradé, une forme floue ou une illustration vectorielle.
Un rendu montre un support, pas une prestation : ne pas le présenter comme une réalisation.

```bash
uv venv --python 3.13 bl && uv pip install --python bl/bin/python bpy==5.2.6
cd scripts                                   # écrit drap.pkl ici
../bl/bin/python drape.py                    # simulation, une seule fois (1 min)
../bl/bin/python matiere.py boucle 1200 1200 48 sortie.png c   # c = pli, s = échantillon
../bl/bin/python objet.py canape3 1400 1000 48 sortie.png      # siege, matelas180, tapis
```
Tester à 480 px et 16 échantillons (quelques secondes) avant le rendu final. Convertir en WebP.

## Règles de construction

- **Typographie** : deux familles au plus. Italique ou graisse extrême pour les titres
  seulement. Rien sous 14 px, sauf unités.
- **Rayons** : 16 à 18 px pour les choix, 22 px pour le grand visuel, pilule pour les
  actions. Aucune ombre portée grise sous les cartes.
- **Fondre l'image** : `mask: linear-gradient(90deg, #000 62%, transparent)` plutôt
  qu'un voile coloré. Voile sombre seulement sous un texte posé sur l'image.
- **Mouvement** : réponse à une action (fondu de 0,6 s, coche, zoom de 3 %). Rien au
  défilement. Couper avec `prefers-reduced-motion`.
- **Mobile** : l'image passe en haut (45 % de la hauteur), fond vers le bas dans la page,
  le panneau suit, l'action reste collée en bas.
- **Contenu** : vrais prix, vrais noms, vraies phrases du client. Aucun chiffre inventé.

## Ne pas reprendre des références

Leurs défauts sont visibles aussi : textes gris trop petits, titres posés sur une image
claire sans voile, icônes « ? » sans explication, capitales espacées au-dessus de
chaque titre. Ne pas copier non plus leurs marques (MOTP, Maison Vérité, Studio) ni
leurs visuels : on apprend la méthode, pas l'habillage.

## Vérifier avant de livrer

Capturer chaque écran à 1440 × 900 et 390 × 844, puis comparer aux sept points communs :
image dominante, fond raccordé, titre à 4 fois le texte, un accent, une action pleine,
sélection par contour, série cohérente. Contraste du texte à 4,5 au moins.

Exemples complets : `devis/index.html` (Atelier) et `maison-verane/index.html` (Maison).

## Vraies photos

Dans `scripts/photo/`. Dossier de travail : `oi/im/` (photos), `ph/` et `ph/out/` (sorties),
`polices/` (fichiers woff2 des paquets npm `@fontsource/*`, rangés `<police>/package/files/`).

1. **Chercher.** Étiquettes et métadonnées d'Open Images V6 :
   `https://storage.googleapis.com/openimages/2018_04/{test,validation}/…-images-with-rotation.csv` et
   `…/v6/oidv6-train-images-with-labels-with-rotation.csv` (gros : le lire au fil de l'eau avec awk).
   Les images : `https://open-images-dataset.s3.amazonaws.com/{split}/{ID}.jpg`.
2. **Trier à l'œil** avec `planche.py sortie.png liste.txt début n` (lancé depuis `oi/`), une planche contact.
   Écarter les personnes reconnaissables, les logos et les photos au flash.
3. **Étalonner** avec `img.py` : saturation 0,75 à 0,9, verts calmés, recadrage, WebP.
4. **Bouteilles** : `etiq.py` dessine l'étiquette (vignette gravée à partir d'une photo), `f1.py` détoure la
   vraie bouteille, retire la marque d'origine et pose la nouvelle étiquette sur le cylindre. `bout.py` = outils.
   Dessiner l'étiquette aux proportions de l'arc déroulé, sinon elle paraît étirée.
5. **Créditer.** CC BY 2.0 demande l'auteur, le titre, le lien, la licence et la mention des retouches :
   un `<details>` « Crédits photo » en pied de page. Dire que les lieux n'ont aucun lien avec le site.

Les identifiants, contours et recadrages dans `f1.py` et `img.py` sont ceux de `maison-verane` : les remplacer.

## Une image reine en 3D, dans un vrai décor

Une seule image 3D par site, l'ouverture, et seulement si le client la demande : sur `maison-verane`, la
bouteille inclinée entre deux arches a été redemandée après le passage aux photos. Ce qui la fait tenir :

- **Le décor est une vraie photo.** `scripts/maison/fond.py` prend un coteau, refait le ciel en dégradé rose
  et réchauffe la lumière. La vigne et la maison calculées étaient ce qui faisait « IA ».
- **L'étiquette est celle des vraies bouteilles** (`photo/etiq.py`), au même format.
- **Verre noir, capsule presque noire**, un seul reflet net sur l'épaule. Le décor ne se reflète pas dans les
  arches (`visible_glossy=False`), sinon elles ont l'air en bois.
- `scripts/maison/hero.py l h spp sortie.png b` rend la scène (1720 × 1376 à 56 échantillons), depuis le
  dossier de travail (`vin/fond.png` et `vin/e_cypres.png` écrits par `fond.py`). Tester à 560 × 448, 8 échantillons.
- `grain.py` ajoute le grain de photo et convertit en WebP.
- Dire en pied de page que cette image est une image de synthèse.

Les autres scripts de `scripts/maison/` (vignes, soies, verres) sont l'ancienne méthode : ne plus les utiliser
pour un lieu ou un objet courant.
