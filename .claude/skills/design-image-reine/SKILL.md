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
5. **Une action pleine par écran**, en pilule. Les autres sont au trait ou en texte.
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
- Fond papier `#ebe4d2` (plus neutre en vrai), encre presque noire, bouton `#7a2a32`.
- Titre en serif légère, 72 à 110 px, interligne proche de 1. Texte courant en serif aussi.
- Le produit est immense, incliné, coupé en haut ou en bas, devant une arche ou un drapé
  qui répète sa couleur. Le paysage d'origine est derrière.
- Bandeau de couleur pleine en bas de l'écran pour la sélection du moment.
- Pages suivantes : le même drapé revient en coin, comme une signature.

## Obtenir l'image (à faire en premier)

Sans bonne image, ce style ne tient pas. Dans l'ordre :

1. **Photos réelles du client**, recadrées serré, assombries, étalonnées ensemble.
2. **Rendu 3D** avec les scripts de `scripts/` (Blender en module Python, sans interface) :
   drapés, tissus, laine bouclée, canapé, matelas, tapis, siège. Voir plus bas.
3. **Génération d'image**, si l'utilisateur accepte d'y dépenser des crédits. Décrire la
   lumière avant l'objet : « macro de [matière], pli sculptural, lumière rasante chaude
   venant de l'arrière gauche, fond graphite sans couture, ombres profondes, 85 mm ».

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

## Images du registre Maison

Dans `scripts/maison/`, lancés depuis un dossier de travail contenant `vin/`, dans cet ordre
(les suivants utilisent les fichiers des précédents) :

1. `etiq.py <préfixe woff2>` : étiquettes et polices.
2. `paysage.py large|domaine|rangs l h spp vin/x.png`, puis `grade.py vin/x.png vin/g_x.png horizon`
   (horizon : large .53, domaine .60, rangs .42).
3. `hero.py l h spp sortie.png` : bouteille inclinée, arches de verre, soie. Lit `vin/g_large.png`.
4. `photo.py b_NOM|f_NOM|chai|mur|raisin|verre|flutes|carafe|couchee l h spp sortie.png` :
   `b_` bouteille droite et `f_` contre-plongée sont sur fond transparent.
5. `coin.py haut|bas l h spp sortie.png` : soies de coin, fond transparent.

Le feuillage est lent : 1500 × 1000 à 24 échantillons suffit, le débruitage fait le reste.
Ce qui rapproche le plus du modèle : rouge très sombre tirant sur le mauve, vignes peu
saturées, capsule presque noire. Un rouge vif fait tout de suite image de synthèse.
