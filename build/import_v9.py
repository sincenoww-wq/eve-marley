# Import du 29/12/2026 : liste « EVE MARLY 3 » d'Ilham (28 liens, 27 articles). Relevé fait sur AliExpress :
# coût = prix du jeu complet le plus cher + livraison quand elle est toujours payante.
# Les photos /img/p/… sont recadrées et hébergées sur le site (texte ou nom de marque visible sur l'original).
import json, os
D = os.path.dirname(os.path.abspath(__file__)); K = 'https://ae-pic-a1.aliexpress-media.com/kf/'
def u(k): return f'/img/p/{k[1:]}.webp' if k[0] == '@' else K + (k if k.endswith(('.jpg', '.jpeg', '.png')) else k + '.jpg')
B, V = [], []
def a(l, item, slug, cat, cost, imgs, cols, sizes, desc, det, opt=''):
    """imgs vide : les photos des coloris servent de galerie."""
    cs = [(n.replace('_', ' '), k) for n, k in (c.split(':') for c in cols.split())]
    im = imgs.split() or [k for _, k in cs]
    p = dict(slug=slug, name='', cat=cat, cost=cost, images=[u(x) for x in dict.fromkeys(im)], colors=[dict(n=n, img=u(k)) for n, k in cs], sizes=sizes.split() if sizes != 'TU' else ['Taille unique'],
             desc=desc, details=det, supplier_url=f'https://fr.aliexpress.com/item/{item}.html')
    if opt: p['supplier_option'] = opt
    if l is V: p.update(sub='', boudoir=True)
    l.append(p)

# ---- Ensembles
a(B, '1005012646936320', 'ensemble-satin-corbeille-string', 'Ensembles', 11.99, '',
  'Bordeaux:S97e23dffc7a54d368260033de3d536973 Champagne:S805299f83f884afbb6743e10d421be3fL Noir:S6017d12cdd20403188017421400d97bfE Rouge:S6b7288c9f0894d42ab8d9c1e8dd38ce7o Bleu_nuit:Sfce310345f7c400cb6271abd9430de344 Rose:S482b8642f9d64ec2895a1658b558b1c1J Brun:Sdc7b088152fe4fccacdc9a03ef9946751 Blanc:Sf7ba5cf69b284d01962ba79d1d46a76dJ',
  'S M L XL', "Un satin lisse sans aucune dentelle, une corbeille à armatures et son string assorti. Huit coloris, du champagne au bordeaux.", ['Satin de polyester', 'Armatures, bonnets moulés', 'Soutien-gorge + string'])
a(B, '32993552143', 'ensemble-triangle-dentelle-sans-armatures', 'Ensembles', 15.49, 'HTB1oR3wNQzoK1RjSZFlq6yi4VXaB HTB1wQ7pNHPpK1RjSZFFq6y5PpXad HTB1gcMANMHqK1RjSZJnq6zNLpXaT HTB1xAcrNRLoK1RjSZFuq6xn0XXaC',
  'Corail:HTB1oR3wNQzoK1RjSZFlq6yi4VXaB Noir:HTB1hlMxNQvoK1RjSZFNq6AxMVXap Vert:HTB1_J.DNMHqK1RjSZFkq6x.WFXaZ.jpg Blanc:HTB1tjMzNQPoK1RjSZKbq6x1IXXaJ',
  '70A 70B 70C 75A 75B 75C 80A 80B 80C 85A 85B 85C', "Une brassière triangle en dentelle, souple et sans armatures, avec sa culotte ajourée sur les côtés. Du 70A au 85C.", ['Sans armatures', 'Dentelle à feuillage', 'Coton, nylon et fibres mélangées'])
a(B, '4000390748039', 'ensemble-coton-sans-armatures', 'Ensembles', 16.19, 'H40c39c15eca248d397b678743acf86922 H921c150ad6b64f2eb3689b37b91a2fa5E H57502026e83746039eecd86e5c4e2fa77 Hcfc348d2e5f84185a979f0b8c5a2737fX',
  'Rose:H40c39c15eca248d397b678743acf86922 Blanc:H4a1f15b8741349ac8fdd45eefb78d0d26 Noir:Hd4e678fc2117430f823619768adeb9eft Bleu_nuit:H144f836ec9264e98b726421c96c692cfH',
  '70A 70B 70C 75A 75B 75C 80A 80B 80C', "Des bonnets lisses recouverts d’une dentelle fine, aucune armature et une culotte assortie : l’ensemble qu’on oublie dès qu’on l’a mis.", ['60 % coton', 'Sans armatures', 'Du 70A au 80C'])
# ---- Culottes
a(B, '1005005509740085', 'string-dentelle-a-cils', 'Culottes', 6.47, 'S1ee6acc89f6c44868f8afa23c0562e93a S434f2ad2cbdd4efa80fce1982bff6ee2T S03a6ffcbfb304e5aa5592d7da5d7bfb03 Sd9e5b1fb4bbf4fb991304ecf0f7ecf9aG',
  'Noir:S1ee6acc89f6c44868f8afa23c0562e93a Blanc:S79649bec5f894471a27c2a67a081708fl Nude:S422823045b8c41db8fd9c591cf284378i',
  'S M L XL', "Une ceinture de dentelle à cils, un petit nœud et un voile couleur chair. Taille basse, du S au XL.", ['Dentelle à cils', 'Taille basse', 'Vendu à l’unité'])
a(B, '1005008114546419', 'lot-4-strings-coton', 'Culottes', 5.79, 'Seb96726ad44a44538d3264af0a74750d6 Sc1b9421019d84a5fb4e7a514bd052317m S460c7d5229ee4b11afcb437286186e942',
  'Noir,_rouge,_blanc_et_rose:Seb96726ad44a44538d3264af0a74750d6 Noir,_blanc,_rose_et_gris:Sd197fe11056d46b6a98a92b4569e73668 Noir:S00690c4c03db4d5486500ea8b8836e4cW Blanc:S57d3a52bca3f44e0958208e02798fe9bL Rose:S7866032f358f45dca6cff25e499dc3a8W Rouge:S362e24b72b054f928b888ab079142b4d5 Gris:S84658f3bc3de437eb1a126368fbfd2fcT',
  'S M L', "Quatre strings en coton côtelé, bordés d’un fin liseré noir et d’un petit nœud. Une seule couleur ou un assortiment.", ['Lot de 4', 'Coton côtelé extensible', 'Taille basse'])
# ---- Kimonos
a(B, '1005009015224155', 'nuisette-longue-kimono-satin', 'Kimonos', 28.24, '',
  'Champagne:Sddf62ae44b0a4f1ca14f17df192aed44h Ivoire:Sac31ca9ea11248bba5f22b05f6139c2cy Noir:Sc877383cab1b4758b2507aa8a59e21491',
  'S M L XL XXL 3XL', "Une nuisette longue au décolleté de dentelle et son kimono à manches larges, dans le même satin fluide. Du S au 3XL.", ['Nuisette et kimono', 'Satin de polyester', 'Longueur mi-mollet'], 'Robe Set (nuisette + kimono)')
a(B, '1005012398048718', 'kimono-satin-manches-plumes', 'Kimonos', 51.90, '@kimono-plumes-porte-2 @kimono-plumes-porte-1 @kimono-plumes-bleu',
  'Bleu_nuit:@kimono-plumes-bleu Rose:@kimono-plumes-rose Bordeaux:@kimono-plumes-bordeaux',
  'TU', "De grandes manches évasées, un volant et une bordure de plumes aux poignets comme à l’ourlet : le kimono des préparatifs et des grands soirs.", ['Satin de polyester', 'Bordure de plumes', 'Ceinture à nouer'])
# ---- Pyjamas en satin
a(B, '1005013157007499', 'caraco-short-satin-dentelle', 'Pyjamas', 17.37, 'Sb12b3a6b343a4f3c9e97c212d5bc983dU Sc56aab347a2148b48ef9f52b34a30138v S12cd6f8494f147099c2611eb2312bd121',
  'Bleu_ciel:Sb12b3a6b343a4f3c9e97c212d5bc983dU Blanc:@caraco-dentelle-blanc Noir:@caraco-dentelle-noir Brun:@caraco-dentelle-brun Jaune_pâle:S2159dc34d3544e8cb9b8b17dba1b5499w',
  'S M L', "Un caraco droit et son short, bordés d’une large dentelle festonnée. Cinq coloris, du bleu ciel au noir.", ['Satin de polyester', 'Dentelle festonnée', 'Caraco + short'])
a(B, '1005011531078183', 'caraco-short-satin-dentelle-blanche', 'Pyjamas', 18.08, 'S71b9172b12304180806820e13b9446300 S631d2835aba54d43bac361054fd2f7198 S3a1a87b8ba644c7bab6ed7aff994d5761 S78355931f2394a43abe8dd3b06de8b64W',
  'Brun:S71b9172b12304180806820e13b9446300 Noir:Sed2497c458a4438aa6ad034ce0977126Y Jaune:S589e9083eb9549eca23e064e0d1e53e8Z',
  'S M L XL', "Un satin profond et une dentelle claire qui le souligne partout, du décolleté à l’ourlet du short.", ['Satin de polyester', 'Dentelle contrastée', 'Taille élastiquée'])
a(B, '1005010634239085', 'pyjama-short-satin-noeud', 'Pyjamas', 14.46, '@caraco-noeud-rose @caraco-noeud-detail-1 @caraco-noeud-detail-2',
  'Rose:@caraco-noeud-rose Vert:@caraco-noeud-vert Blanc:@caraco-noeud-blanc Rouge:@caraco-noeud-rouge',
  'M L XL', "Un caraco à bonnets froncés, un petit nœud de satin et un short fluide bordé de dentelle.", ['Satin de polyester', 'Bonnets froncés', 'Caraco + short'])
a(B, '1005010429332928', 'pyjama-satin-blanc-pantalon-large', 'Pyjamas', 16.65, 'S5d3b1dd4b9314b6ab97e4d0a10251242g S9e0cce180cff490fb62837e3643e5b17y S9ddb79e596d44d83bddde6a5126be6f8D',
  'Ivoire:S5d3b1dd4b9314b6ab97e4d0a10251242g', 'S M L', "Un caraco et un pantalon large en satin ivoire, finis d’une dentelle à cils jusqu’aux chevilles.", ['Satin de polyester', 'Pantalon large', 'Dentelle à cils'])
a(B, '1005010569830416', 'pyjama-satin-haut-noue-pantalon', 'Pyjamas', 21.42, 'S27e7a0cdf6204e569b3cc5e6b23f2730I S4359e59ce4ab4992a5efbee84db1fc92R Se8fdbb29168243e49d966a3cd9ce72e4y',
  'Ivoire:S27e7a0cdf6204e569b3cc5e6b23f2730I Brun:S9d7e0764f5704302931d30cc388f8f65A', 'S M L XL', "Un haut court noué devant et un pantalon droit qui tombe bien, ourlé de dentelle.", ['Satin de polyester et élasthanne', 'Haut à nouer', 'Pantalon droit'])
a(B, '1005002085979062', 'coffret-nuit-satin-5-pieces', 'Pyjamas', 37.32, 'S97a92a86366248389be99a89ccbadafcp S857a1b1d16b94367ba338f8347ab2335U',
  'Bleu_gris:S97a92a86366248389be99a89ccbadafcp Blanc:S81014f865dba405f84b8deb6ca309009A Noir:S588a9cd9af0644ea9892aac416de19e28 Rose:S2df9cb662d184d9298ef7d669658a983z Rouge:Se206c8976b4b4367aa7be53340f67a800',
  'M L XL XXL', "Kimono, nuisette, caraco, short et pantalon dans le même satin bordé de dentelle : cinq pièces à mélanger toute l’année.", ['Cinq pièces', 'Satin de polyester et élasthanne', 'Du M au XXL'], 'Modèle « A » (5 pièces)')
# ---- Pyjamas coton et velours
a(B, '1005010392521736', 'pyjama-velours-3-pieces', 'Pyjamas coton', 38.04, '@velours-noir-etoiles @velours-etoiles-detail',
  'Noir_à_étoiles:@velours-noir-etoiles Crème_à_étoiles:@velours-creme-etoiles Rose_à_pois:@velours-rose-pois Crème_à_pois:@velours-creme-pois',
  'M L XL', "Un haut boutonné, un caraco et un pantalon en velours doux, bordés de dentelle. Le pyjama d’hiver qui reste élégant.", ['Trois pièces', 'Velours de polyester', 'Bordure de dentelle'])
a(B, '1005013410992906', 'pyjama-long-ruban-dentelle', 'Pyjamas coton', 30.73, 'S46be1c0d8e6148e4acbb7ac5b3a74067L.jpeg Sd850e1b882994093a91838e5e25c24fbb.jpeg S8e945dee414e439eaba85b484fb0980e9.jpeg',
  'Beige:S46be1c0d8e6148e4acbb7ac5b3a74067L.jpeg Rose:S5f37a851f36d4e64867de5c76eb8a69cY.jpeg', 'M L XL XXL', "Une maille douce et chaude, un haut boutonné bordé de dentelle, un ruban à nouer et son pantalon long.", ['30 % coton, 70 % polyester', 'Manches longues', 'Haut + pantalon'])
a(B, '1005006224751741', 'pyjama-coton-gaufre-fleuri', 'Pyjamas coton', 23.59, 'S33c1c0368bd746d682836c8274195ef7m Sfc027ebb9cb946599862e21d48f5691fU Sf89ae5835bfa4b5baab5728781092843L S9aefa91a3ec74565b52550fa5c0eda3dn',
  'Fleurs_des_champs:S33c1c0368bd746d682836c8274195ef7m Feuilles_de_bambou:Se80e004f148c43988f8b9f897ef4d625l Myrtilles:S893c4a533bd943a49afa7060070d466eN Tulipes:Sf25045d31a094922a19c15db77190706d Rayures_et_fleurettes:S3e52ed3743d34a14b7af989f31c54c1bd Liseré_rose:S2be5be10f85d440892980111fa1a8d81V Fleurs_sur_rose:S874edc120f114cb0bb73e2dd78745adbt Feuillage_clair:S1ec80f8acce74d16abd453a8797a6c98G',
  'M L XL XXL', "Un pyjama chemise tout en coton gaufré, léger et respirant, avec un liseré au col. Huit imprimés au choix.", ['100 % coton', 'Col chemise et poche', 'Haut + pantalon'], 'Imprimé 1, 4, 8, 6, 2, 5, 12 ou 13, dans l’ordre des coloris du site')
a(B, '1005012748715752', 'pyjama-chemise-raye-bleu', 'Pyjamas coton', 26.27, 'S244b55bb975c48bead7c05f605b5efd4Q S2ff5dffb45a146c28ef3ce0455a35860e Se6ef99491af841378535a62b4f349e23a',
  'Bleu_ciel:S244b55bb975c48bead7c05f605b5efd4Q', 'M L XL XXL', "La rayure bleue des chemises, un col ouvert et une surpiqûre rouge au point de feston : le pyjama classique, en mieux.", ['80 % polyester, 20 % coton', 'Surpiqûres rouges', 'Haut + pantalon long'])
a(B, '1005011941710861', 'babydoll-raye-short', 'Pyjamas coton', 18.88, 'S4fa8f37ec1e2444282b186607a4ddd46r S43f6ab19cbe84e54962b96f5a78cb6a49 S63a33552a02a44248dfd94e4300f329c7 S0c6345c29ce54a2c985faa7be8e182f1h',
  'Bleu_ciel:S4fa8f37ec1e2444282b186607a4ddd46r', 'M L', "Un caraco évasé à fines rayures bleues, bordé de dentelle, et son petit short assorti.", ['35 % coton, 65 % polyester', 'Coupe babydoll', 'Caraco + short'])
a(B, '1005013110946821', 'pyjama-court-raye-coton', 'Pyjamas coton', 13.79, 'S4f22ae3a505340e395c7c9562b3096ceL S0b4e6767b8ae48ee922bfbae798c3ee84',
  'Blanc:S4f22ae3a505340e395c7c9562b3096ceL Rose:S0210bd152cc14e949ae0857f796b51fdm Jaune:Se2b12d75e5f841b1b8a815299fce4b1ef', 'M L XL XXL', "Une chemisette et un short en coton : fines rayures en blanc, petites cerises en rose ou en jaune.", ['Coton et élasthanne', 'Col chemise et poche', 'Chemisette + short'])
a(B, '1005012202308027', 'pyjama-court-grand-col', 'Pyjamas coton', 18.74, '@pyjama-noeuds-1 @pyjama-noeuds-2 @pyjama-noeuds-3',
  'Bleu_ciel:@pyjama-noeuds-1', 'S M L XL XXL', "Un grand col bordé de broderie anglaise, une pluie de petits nœuds noirs et un short bouffant.", ['60 % coton, 40 % polyester', 'Grand col brodé', 'Du S au XXL'])
a(B, '1005013674552338', 'pyjama-court-vichy', 'Pyjamas coton', 22.79, '@pyjama-vichy-1 Sf75fc0a4302047c5b5033e9951b493d93.jpeg @pyjama-vichy-2',
  'Rose_pâle:@pyjama-vichy-1', 'M L XL XXL', "Un vichy pastel, un col volanté bordé de dentelle et un ruban à nouer. Manches courtes et short à volant.", ['30 % coton, 70 % polyester', 'Col volanté', 'Haut + short'])
a(B, '1005012749156841', 'pyjama-court-cerises', 'Pyjamas coton', 20.20, 'S1911326503ae445d9ad564db6b3e0da68 S8187c314ef3a41d5a1085bc69672e747f.jpeg S78f4620e50484dac8b1548b949e8d6efR.jpeg',
  'Rose:S1911326503ae445d9ad564db6b3e0da68', 'M L XL XXL', "Un tissu gaufré rose semé de cerises, des bretelles à volant liserées de rouge et un short léger.", ['40 % coton, 60 % polyester', 'Bretelles à volant', 'Haut + short'])
# ---- Boudoir
a(V, '1005002565785929', 'boudoir-body-liens-croises', 'Le Boudoir', 17.79, '@body-liens-noir H2c97f497ef794aca8fd1b5d072b66d9a5 H146a74549d0f4e9b873a2b84b9174df3Y H7263bfa067b54dac8dba13d15190ba79L',
  'Noir:@body-liens-noir Rouge:@body-liens-rouge Blanc:@body-liens-blanc Bleu_nuit:@body-liens-bleu', '70B 70C 75B 75C 75D 80B 80C 80D 85B 85C 85D',
  "Des bonnets de dentelle, des liens croisés au décolleté et un voile transparent jusqu’aux hanches. Il se porte aussi avec un jean.", ['Voile et dentelle', 'Taillé par bonnets', 'Bleu nuit à partir du 75B'])

if __name__ == '__main__':
    for f, l in (('products', B), ('boudoir', V)):
        p = os.path.join(D, f + '.json'); d = json.load(open(p, encoding='utf-8'))
        neufs = {x['slug'] for x in l}; d = [x for x in d if x['slug'] not in neufs]
        json.dump(d + l, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(B), len(V))
