# -*- coding: utf-8 -*-
"""Tri de la collection, fait en regardant chaque photo (23 déc. 2026).

Règle :
- Boutique : pièces opaques, doublées ou de tous les jours, nuit et kimonos.
- Boudoir  : jarretelles, corsets, tulle et dentelle transparents, voiles.

Les adresses (slugs) ne changent jamais ; seuls le nom affiché, le rayon et la photo principale sont corrigés ici.
"""

# Rayons de la boutique : (nom utilisé par l'administration, titre affiché, adresse, phrase)
RAYONS = [
    ('Ensembles', 'Ensembles', 'ensembles', "Soutien-gorge et culotte assortis, à porter tous les jours."),
    ('Soutiens-gorge', 'Soutiens-gorge', 'soutiens-gorge', "Pigeonnants, emboîtants, triangles et minimiseurs, jusqu’au bonnet F."),
    ('Bodies', 'Bodies', 'bodies', "Doublés de voile chair, ils se portent aussi en haut."),
    ('Nuisettes', 'Nuisettes et robes de nuit', 'nuisettes', "Courtes, longues ou façon chemise, en satin et en dentelle."),
    ('Kimonos', 'Kimonos et déshabillés', 'kimonos', "Satin fluide, à nouer court ou à laisser tomber jusqu’aux chevilles."),
    ('Pyjamas', 'Pyjamas en satin et coffrets', 'pyjamas', "Caraco et short, pantalon fluide, ou l’ensemble de nuit complet avec son kimono."),
    ('Pyjamas coton', 'Pyjamas coton et velours', 'pyjamas-coton', "Coton gaufré, rayures, vichy et velours : de quoi dormir tard et petit-déjeuner longtemps."),
    ('Culottes', 'Culottes', 'culottes', "À l’unité, pour compléter un tiroir."),
]
# Rayons du Boudoir
SALONS = [
    ('Jarretelles', 'Parures à jarretelles'),
    ('Corsets', 'Corsets et guêpières'),
    ('Tulle brodé', 'Tulle brodé'),
    ('Dentelle nue', 'Dentelle transparente'),
    ('Bodies', 'Bodies'),
    ('Nuits', 'Nuisettes et voiles'),
    ('Accessoires', 'Bas et accessoires'),
]

# Même modèle vendu deux ou trois fois : on garde une fiche, les autres y renvoient.
DOUBLONS = {
    'ensemble-dentelle-bleu-ciel': 'parure-dentelle-a-franges',
    'parure-bralette-brodee': 'parure-voile-brode',
    'ensemble-fleurs-brodees': 'parure-voile-brode',
    'nuisette-dentelle-transparente': 'boudoir-nuisette-volants-string',
    'boudoir-robe-dentelle-noire': 'boudoir-deshabille-voile-dentelle',
}
# Pièces déjà masquées dans l'administration (le site suit l'administration si elles sont réaffichées)
MASQUES = {'ensemble-sans-couture-brode', 'soutien-gorge-rouge-dentelle', 'balconnet-dentelle', 'soutien-gorge-pure-dentelle',
    'body-dentelle-fleurs-noires', 'body-dentelle-ete', 'body-dos-nu-empiecements', 'body-dentelle-festonnee', 'body-dentelle-vintage',
    'nuisette-satin-emeraude', 'kimono-satin-floral', 'kimono-long-paon', 'kimono-satin-fleurs'}

K = 'https://ae-pic-a1.aliexpress-media.com/kf/'
def b(sub, name, **k): return dict(cat='Le Boudoir', sub=sub, name=name, **k)
def s(cat, name, **k): return dict(cat=cat, name=name, **k)

# L'ordre de cette liste est l'ordre d'affichage : les pièces proches se suivent.
FICHES = {
 # ---------------- BOUTIQUE ----------------
 'parure-dentelle-rose-nude': s('Ensembles', 'Ensemble corbeille en dentelle fine'),
 'ensemble-brode-push-up-kaki': s('Ensembles', 'Ensemble pigeonnant à petits nœuds', desc="Un soutien-gorge pigeonnant habillé de dentelle, de petits nœuds sur les bretelles et une culotte assortie. Du 70A au 85C."),
 'ensemble-dentelle-rouge': s('Ensembles', 'Ensemble croisé en dentelle', desc="Des bretelles croisées au décolleté, une dentelle dense et sa culotte festonnée."),
 'parure-push-up-bordeaux': s('Ensembles', 'Ensemble pigeonnant et tanga', desc="Un soutien-gorge pigeonnant habillé de dentelle et son tanga assorti. Du 75B au 95C, en six coloris."),
 'ensemble-dentelle-blanc': s('Ensembles', 'Brassière et culotte couvrante en dentelle', desc="Une brassière couvrante et son shorty, tout en dentelle florale : le confort d’abord, jusqu’au XXL."),
 'ensemble-brode-lavande': s('Ensembles', 'Ensemble léger brodé'),
 'ensemble-brode-violet': s('Ensembles', 'Ensemble deux tons à broderies', desc="Un fond uni voilé de dentelle contrastée, un maintien sûr du bonnet B au E et sa culotte assortie."),
 'ensemble-floral-transparent-kaki': s('Ensembles', 'Ensemble triangle en maille fine', desc="Deux triangles sans armature et une culotte échancrée, en maille fine : la paire qu’on oublie de la journée."),
 'parure-dentelle-noire': s('Ensembles', 'Ensemble triangle en dentelle'),

 'soutien-gorge-dentelle-bonnets-d-a-f': s('Soutiens-gorge', 'Emboîtant en dentelle, bonnets D à F'),
 'soutien-gorge-dentelle-lilas': s('Soutiens-gorge', 'Plongeant en dentelle, bonnets B à E'),
 'soutien-gorge-dentelle-sans-doublure': s('Soutiens-gorge', 'Emboîtant en dentelle, bonnets C et D', main=4),
 'soutien-gorge-push-up-rouge': s('Soutiens-gorge', 'Corbeille en dentelle légère', desc="Une dentelle fine, des bretelles dédoublées et de petits nœuds. Un soutien-gorge délicat à armatures."),
 'soutien-gorge-minimiseur-dentelle': s('Soutiens-gorge', 'Minimiseur bordé de dentelle'),
 'soutien-gorge-dentelle-blanc': s('Soutiens-gorge', 'Moulé à liseré de dentelle, bonnets B à E', main=K+'HTB1NMXGlE1HTKJjSZFmq6xeYFXa5.jpg'),
 'soutien-gorge-push-up-blanc': s('Soutiens-gorge', 'Classique en satin et dentelle', desc="Un soutien-gorge enveloppant, satin en bas, dentelle en haut, avec une large bande de maintien."),
 'soutien-gorge-push-up-noir': s('Soutiens-gorge', 'Grand maintien à motif graphique', desc="Des bretelles larges, un dos montant et un motif graphique : un vrai maintien, jusqu’au 105."),
 'soutien-gorge-dentelle-beige': s('Soutiens-gorge', 'Pigeonnant en dentelle florale', main=K+'S9686d709dce94e59883cb26003923e49L.jpg'),
 'soutien-gorge-satin-noir': s('Soutiens-gorge', 'Triangle en satin, dos en Y', zoom=1.26, orig='56% 82%', main=K+'S9b7ca8af8a4e48e89d97426768bbd069P.jpg', desc="Deux triangles de satin bordés d’une dentelle à cils et un dos en Y, à laisser deviner sous un décolleté.", details=['Satin', 'Dentelle à cils', 'Dos en Y']),

 'body-transparent-noir': s('Bodies', 'Body à fines bretelles', main=K+'Sf9686fe94bd644b1b68abf77f98e78fes.jpg', desc="Une dentelle florale doublée ton chair et de très fines bretelles. Il se porte en lingerie ou avec un jean taille haute."),
 'body-transparent-manches-longues-bleu-nuit': s('Bodies', 'Body à manches longues', main=K+'Sac7e36a6fac847c282ac09773df128f6J.jpg', desc="Col montant, manches longues et dentelle doublée ton chair : un body qui remplace le chemisier."),
 'body-transparent-dos-nu-blanc': s('Bodies', 'Body fleuri dos nu', zoom=1.1, orig='50% 100%', main=K+'S74a9cc9de899455e92554cfde3936a57h.jpeg', desc="De grandes fleurs de dentelle sur une doublure ton chair, et le dos dégagé."),

 'robe-de-nuit-longue-satin': s('Nuisettes', 'Longue robe de nuit en satin', zoom=1.26, orig='50% 100%', fit='contain'),
 'nuisette-satin-ivoire': s('Nuisettes', 'Nuisette fendue à dentelle', desc="Un satin lumineux bordé de dentelle et fendu sur le côté : l’élégance d’une robe du soir."),
 'nuisette-satin-rouge': s('Nuisettes', 'Nuisette évasée en satin', desc="Un satin brillant, un ourlet de dentelle et de fines bretelles, en taille unique."),
 'nuisette-satin-lilas': s('Nuisettes', 'Nuisette à nœud et dentelle', fit='contain'),
 'nuisette-satin-brodee': s('Nuisettes', 'Nuisette brodée à coques', fit='contain'),
 'nuisette-transparente-noire': s('Nuisettes', 'Nuisette bicolore fendue', fit='contain', desc="Une nuisette ajustée, soulignée de dentelle contrastée au décolleté et sur la fente.", details=['Dentelle contrastée', 'Fente sur la cuisse']),
 'nuisette-satin-noire': s('Nuisettes', 'Nuisette en satin imprimé grues', zoom=1.5, orig='50% 100%', fit='contain', desc="Une nuisette courte en satin, imprimée de grues en vol. Existe en sept coloris."),
 'nuisette-satin-manches-longues-rose': s('Nuisettes', 'Chemise de nuit boutonnée', desc="La chemise d’homme, pour la nuit : boutonnée, à manches longues, avec une poche poitrine."),
 'pyjashort-satin-brun': s('Nuisettes', 'Longue chemise de nuit brodée', fit='contain', desc="Une chemise de nuit longue et ample, brodée à l’encolure. Taille unique, pour les nuits tranquilles.", details=['Encolure brodée', 'Coupe ample et longue', 'Taille unique']),

 'kimono-satin-blanc': s('Kimonos', 'Kimono long à plumes', zoom=1.8, orig='0% 45%', desc="Un long kimono de satin aux poignets de plumes, ceinturé à la taille : une allure de comédienne.", details=['Satin fluide', 'Poignets à plumes', 'Ceinture à nouer']),
 'kimono-long-satin': s('Kimonos', 'Kimono long en satin uni', zoom=1.3, orig='50% 100%', fit='contain'),
 'kimono-rouge-dentelle': s('Kimonos', 'Kimono long à poignets de dentelle', zoom=1.34, orig='50% 100%', fit='contain', desc="Un satin profond et des poignets de dentelle : le long kimono du soir."),
 'kimono-satin-dentelle': s('Kimonos', 'Kimono court bordé de dentelle', zoom=1.4, orig='50% 100%', fit='contain'),
 'kimono-satin': s('Kimonos', 'Kimono court en satin uni', zoom=1.36, orig='50% 100%', fit='contain', details=['Satin fluide', 'Ceinture à nouer', '18 coloris']),

 'ensemble-nuit-kimono-4-pieces': s('Pyjamas', 'Coffret nuit 4 pièces, kimono et short'),
 'kimono-satin-minuit': s('Pyjamas', 'Coffret nuit kimono, brassière et short', desc="Un kimono en satin bordé de dentelle, une brassière et une culotte en dentelle, un short assorti.", details=['Kimono en satin', 'Brassière en dentelle', 'Short assorti']),
 'pyjashort-satin-dentelle': s('Pyjamas', 'Caraco et culotte flottante en satin', fit='contain'),
 'pyjashort-satin-dentelle-noire': s('Pyjamas', 'Caraco et culotte flottante à large dentelle', fit='contain'),
 'pyjashort-transparent-rose': s('Pyjamas', 'Brassière en dentelle et short de satin', desc="Une brassière en dentelle et un short en satin noué d’un ruban : deux matières pour les matins lents.", details=['Brassière en dentelle', 'Short en satin']),
 'pyjashort-satine': s('Pyjamas', 'Caraco et short de satin uni', zoom=1.22, main=K+'Scd93f84ccf814fa189eb38cbfa8e54b4W.png'),

 'culotte-dentelle-florale': s('Culottes', 'Tanga en dentelle ajourée'),
 'culotte-transparente-taille-haute-blanche': s('Culottes', 'Culotte haute en dentelle', desc="Une taille haute tout en dentelle, douce et festonnée, du L au 2XL."),

 'ensemble-corbeille-festons': s('Ensembles', 'Ensemble corbeille à festons'),
 'ensemble-corbeille-bretelles-noeud': s('Ensembles', 'Ensemble demi-bonnet à petits nœuds'),
 'ensemble-dentelle-noeud-demi-bonnet': s('Ensembles', 'Ensemble en dentelle florale'),
 'ensemble-dentelle-pigeonnant-uni': s('Ensembles', 'Ensemble tout en dentelle'),
 'ensemble-dentelle-bretelles-doubles': s('Ensembles', 'Ensemble à bretelles doubles'),
 'brassiere-dentelle-large-bande': s('Ensembles', 'Brassière large et culotte en dentelle'),
 'ensemble-satin-lisere-dentelle': s('Ensembles', 'Ensemble en satin, liseré noir'),
 'ensemble-satin-corbeille-dentelle': s('Ensembles', 'Ensemble corbeille en satin'),
 'ensemble-satin-dentelle-a-cils': s('Ensembles', 'Ensemble satiné à dentelle de cils'),
 'ensemble-satin-romance': s('Ensembles', 'Ensemble en satin à fin liseré'),
 'ensemble-satine-feuillage': s('Ensembles', 'Ensemble brodé de feuilles'),
 'nuisette-longue-et-deshabille': s('Kimonos', 'Longue nuisette et son déshabillé'),
 'kimono-court-manches-plumes': s('Kimonos', 'Kimono court à manches de plumes', fit='contain'),

 # Ajouts du 29 déc. 2026
 'ensemble-satin-corbeille-string': s('Ensembles', 'Ensemble corbeille et string en satin'),
 'ensemble-triangle-dentelle-sans-armatures': s('Ensembles', 'Brassière triangle et culotte en dentelle'),
 'ensemble-coton-sans-armatures': s('Ensembles', 'Ensemble doux sans armatures'),
 'string-dentelle-a-cils': s('Culottes', 'String en dentelle à cils'),
 'lot-4-strings-coton': s('Culottes', 'Quatre strings en coton côtelé'),
 'nuisette-longue-kimono-satin': s('Kimonos', 'Nuisette longue et son kimono'),
 'kimono-satin-manches-plumes': s('Kimonos', 'Kimono à grandes manches de plumes'),
 'caraco-short-satin-dentelle': s('Pyjamas', 'Caraco et short, dentelle festonnée'),
 'caraco-short-satin-dentelle-blanche': s('Pyjamas', 'Caraco et short, dentelle claire'),
 'pyjama-short-satin-noeud': s('Pyjamas', 'Caraco à petit nœud et short'),
 'pyjama-satin-blanc-pantalon-large': s('Pyjamas', 'Caraco et pantalon large en satin', zoom=1.07),
 'pyjama-satin-haut-noue-pantalon': s('Pyjamas', 'Haut noué et pantalon en satin', zoom=1.07),
 'coffret-nuit-satin-5-pieces': s('Pyjamas', 'Coffret nuit 5 pièces en satin'),
 'pyjama-coton-gaufre-fleuri': s('Pyjamas coton', 'Pyjama chemise en coton fleuri'),
 'pyjama-chemise-raye-bleu': s('Pyjamas coton', 'Pyjama chemise rayé bleu', zoom=1.08, orig='50% 60%'),
 'pyjama-velours-3-pieces': s('Pyjamas coton', 'Pyjama en velours, trois pièces'),
 'pyjama-long-ruban-dentelle': s('Pyjamas coton', 'Pyjama long à ruban et dentelle'),
 'pyjama-court-raye-coton': s('Pyjamas coton', 'Pyjama court en coton, col chemise'),
 'pyjama-court-grand-col': s('Pyjamas coton', 'Pyjama court à grand col'),
 'pyjama-court-vichy': s('Pyjamas coton', 'Pyjama court en vichy'),
 'pyjama-court-cerises': s('Pyjamas coton', 'Haut à volants et short à cerises', zoom=1.08, orig='50% 60%'),
 'babydoll-raye-short': s('Pyjamas coton', 'Caraco évasé et short à rayures'),

 # ---------------- BOUDOIR ----------------
 'boudoir-body-liens-croises': b('Bodies', 'Body à liens croisés'),
 'boudoir-parure-noire-boucles-dorees': b('Jarretelles', 'Parure à boucles dorées'),
 'boudoir-parure-a-cils-brodee': b('Jarretelles', 'Parure à boucles, dentelle brodée'),
 'parure-porte-jarretelles-dentelle-noire': b('Jarretelles', 'Parure à boucles, culotte et porte-jarretelles', desc="Soutien-gorge, culotte et porte-jarretelles assortis, dans une dentelle aux transparences travaillées."),
 'boudoir-parure-cils-bordeaux': b('Jarretelles', 'Parure taille haute à jarretières', desc="Une dentelle bordée de cils, un porte-jarretelles taille haute et ses jarretières : la parure des soirs où l’on ose."),
 'boudoir-parure-a-cils-brodee-rouge': b('Jarretelles', 'Parure taille haute brodée', zoom=1.14, orig='50% 100%'),
 'boudoir-parure-a-cils-brodee-rouge-minuit': b('Jarretelles', 'Parure bicolore à sangles', zoom=1.26, orig='50% 100%'),
 'boudoir-parure-cils-chocolat': b('Jarretelles', 'Parure à dentelle de cils', desc="Quatre pièces en dentelle à cils : soutien-gorge pigeonnant, string, porte-jarretelles et jarretières."),
 'boudoir-parure-noire-nud-jarretelles': b('Jarretelles', 'Parure brodée à nœud', zoom=1.38, orig='50% 100%'),
 'boudoir-parure-dentelle-rouge': b('Jarretelles', 'Parure festonnée à jarretelles'),
 'boudoir-parure-fleurs-roses-jarretelles': b('Jarretelles', 'Parure à fleurs et jarretelles volantées', desc="Des fleurs brodées sur une dentelle transparente, un string et des jarretelles volantées : la séduction en version tendre."),
 'parure-satin-dentelle-bordeaux': b('Jarretelles', 'Parure en satin et dentelle', zoom=1.16, orig='50% 100%', desc="Quatre pièces en satin et dentelle : soutien-gorge à armatures, porte-jarretelles, liens de cuisse et culotte."),
 'parure-jarretelles-dentelle-ivoire': b('Jarretelles', 'Bustier à jarretelles en dentelle', zoom=1.62, orig='50% 100%', desc="Un bustier à armatures, son string et ses jarretelles dans une même dentelle florale. Cinq coloris."),

 'boudoir-corset-dentelle-noire': b('Corsets', 'Corset ajusté à fleurs'),
 'boudoir-corset-mariee-a-baleines': b('Corsets', 'Corset de mariée à baleines'),
 'boudoir-corset-floral-bas': b('Corsets', 'Corset à volants et ses bas'),
 'boudoir-guepiere-ivoire-brodee': b('Corsets', 'Guêpière en tulle brodé'),
 'boudoir-guepiere-dentelle-bordeaux': b('Corsets', 'Guêpière à rubans et ses bas'),
 'boudoir-guepiere-florale-a-baleines-noire': b('Corsets', 'Corset baleiné à agrafes', desc="Un corset baleiné au motif ton sur ton, fermé par des agrafes devant. Du S au 4XL."),
 'boudoir-guepiere-dentelle-blanche': b('Corsets', 'Serre-taille à agrafes', desc="Un serre-taille sous la poitrine, fermé par des agrafes devant, qui marque la taille.", details=['Se porte sous la poitrine', 'Agrafes devant']),

 'parure-voile-brode': b('Tulle brodé', 'Parure voile à petites fleurs'),
 'parure-roses-brodees': b('Tulle brodé', 'Parure à boutons de rose', desc="Des roses brodées sur un tulle transparent et des nœuds aux bretelles, en dix couleurs : la parure à collectionner."),
 'parure-contraste-rouge-blanc': b('Tulle brodé', 'Parure à liseré contrasté'),
 'ensemble-brode-rouge': b('Tulle brodé', 'Parure voile, fleurs en semis', desc="Un voile transparent semé de petites fleurs brodées et sa culotte assortie."),
 'parure-broderie-rose': b('Tulle brodé', 'Parure à broderie dense', desc="Une broderie florale dense sur tulle, en rose ou en noir."),
 'parure-noire-fleurs-fuchsia': b('Tulle brodé', 'Parure à grandes fleurs en relief'),
 'boudoir-parure-roses-noires': b('Tulle brodé', 'Parure à fleurs et liens', desc="Des fleurs brodées sur un tulle transparent, soutien-gorge et string assortis : le romantisme en clair-obscur."),
 'parure-brodee-rouge': b('Tulle brodé', 'Parure à liens et roses'),
 'parure-florale-transparente': b('Tulle brodé', 'Parure à fleurs suspendues'),
 'parure-dentelle-a-franges': b('Tulle brodé', 'Parure à broderies en relief', desc="Un tulle transparent semé de broderies en relief, en bleu ciel ou en bordeaux.", details=['Tulle transparent', 'Broderies en relief', 'Soutien-gorge + string']),
 'parure-mariee-brodee': b('Tulle brodé', 'Parure de mariée brodée'),
 'parure-satin-cafe': b('Tulle brodé', 'Parure satinée à feuillage', desc="Un satin lustré, des feuillages brodés ton sur ton : une parure chaude et sophistiquée."),

 'parure-dentelle-cils': b('Dentelle nue', 'Parure à cils sans doublure'),
 'ensemble-dentelle-noir': b('Dentelle nue', 'Parure à cils et culotte échancrée', desc="Une dentelle bordée de cils, du XS au XXL, et sa culotte très échancrée."),
 'boudoir-parure-a-cils-transparente-blanche': b('Dentelle nue', 'Parure à cils, liens réglables'),
 'parure-dentelle-ultra-fine': b('Dentelle nue', 'Parure en dentelle ultra-fine'),
 'parure-dentelle-festons': b('Dentelle nue', 'Parure à festons'),
 'parure-voile-nud': b('Dentelle nue', 'Parure voile à petits nœuds'),
 'ensemble-filet-brode': b('Dentelle nue', 'Parure pétales et voile'),
 'boudoir-parure-dentelle-fee': b('Dentelle nue', 'Parure à bretelles graphiques'),
 'boudoir-parure-brodee-florale-rose-pale': b('Dentelle nue', 'Parure et ras-de-cou', fit='contain'),
 'ensemble-brode-transparent-noir': b('Dentelle nue', 'Bandeau et culotte à plumetis', desc="Un haut à épaules dénudées et une culotte froncée, dans un voile transparent à plumetis.", details=['Voile à plumetis', 'Épaules dénudées']),

 'boudoir-body-floral-transparent-noir': b('Bodies', 'Body à liens et fleurs'),
 'boudoir-body-brode-floral-noir': b('Bodies', 'Body à col montant brodé'),
 'boudoir-body-transparent-dos-nu-noir': b('Bodies', 'Body lacé à jarretelles', desc="Un body lacé sur les côtés, croisé de liens et prolongé de jarretelles.", details=['Lacets sur les côtés', 'Jarretelles', 'Transparences']),
 'boudoir-body-transparent-push-up-bleu': b('Bodies', 'Body pigeonnant lacé'),
 'boudoir-body-transparent-framboise': b('Bodies', 'Body en voile intégral', desc="Un body entièrement en voile transparent, à fines bretelles. Treize coloris."),

 'boudoir-nuisette-dentelle-rose': b('Nuits', 'Nuisette lacée à jarretières', desc="Un buste lacé en dentelle, une jupe de voile et des jarretières."),
 'boudoir-nuisette-transparente-bordeaux': b('Nuits', 'Nuisette ouverte en voile'),
 'boudoir-nuisette-volants-string': b('Nuits', 'Nuisette à volants et string'),
 'boudoir-nuisette-transparente-noire-minuit': b('Nuits', 'Nuisette évasée en dentelle'),
 'boudoir-deshabille-voile-dentelle': b('Nuits', 'Déshabillé en voile et dentelle', zoom=1.45, orig='50% 100%'),
 'boudoir-robe-transparente-noire': b('Nuits', 'Robe moulante en voile'),
 'boudoir-robe-transparente-rouge': b('Nuits', 'Robe drapée en voile'),

 'boudoir-porte-jarretelles-nud-noir': b('Accessoires', 'Jarretières à petits nœuds', desc="Des jarretières en dentelle à attaches amovibles, ornées d’un petit nœud."),
 'boudoir-bas-floral-rouge': b('Accessoires', 'Bas à large jarretière fleurie', desc="Des bas transparents terminés par une large bande de dentelle fleurie."),
 'boudoir-bas-transparent-noir': b('Accessoires', 'Bas à bord de dentelle', desc="Des bas transparents à bord de dentelle, en cinq coloris."),
 'string-dentelle-florale': b('Accessoires', 'String en dentelle à brides brillantes', desc="Un string taille basse en dentelle, froncé devant, retenu par deux brides brillantes."),
 'boudoir-parure-empiecements-jarretelles': b('Jarretelles', 'Parure brodée à empiècements'),
 'boudoir-parure-quatre-pieces-roses': b('Jarretelles', 'Parure quatre pièces à roses'),
 'boudoir-corset-volants-romantique': b('Corsets', 'Corset romantique à volants'),
 'boudoir-bustier-dentelle-lace': b('Corsets', 'Bustier lacé en dentelle', fit='contain'),
 'boudoir-bustier-court-et-string': b('Corsets', 'Bustier court et string'),
 'boudoir-parure-fleurs-perlees': b('Tulle brodé', 'Parure voile à fleurs brodées'),
 'boudoir-parure-fleurs-pastel': b('Tulle brodé', 'Parure à fleurs pastel'),
 'boudoir-parure-triangle-fleurs-relief': b('Tulle brodé', 'Parure triangle à fleurs en relief'),
 'boudoir-parure-cils-ultra-fine': b('Dentelle nue', 'Parure à longs cils et tanga'),
 'boudoir-parure-liens-et-noeuds': b('Dentelle nue', 'Parure à liens et petits nœuds'),
 'boudoir-parure-corbeille-sans-doublure': b('Dentelle nue', 'Parure corbeille sans doublure'),
 'boudoir-parure-satin-brides': b('Dentelle nue', 'Parure à brides et dentelle', zoom=1.42, orig='14% 86%'),
 'boudoir-body-pigeonnant-noeud': b('Bodies', 'Body à ruban et liens'),

}

# Vocabulaire de la maison
MOTS = [('à effet push-up', 'pigeonnant'), ('Effet push-up', 'Pigeonnant'), ('Un push-up', 'Un soutien-gorge pigeonnant'), ('un push-up', 'un soutien-gorge pigeonnant'), ('push-up et string', 'pigeonnant et string'), ('Push-up', 'Pigeonnant'), ('push-up', 'pigeonnant'), ('Un pyjashort', 'Un ensemble de nuit'), ('pyjashort', 'ensemble de nuit')]

# Sélection d'Ilham (Google Doc « Ève marly ») : seuls ces articles AliExpress sont publiés.
# Pour remettre un produit retiré, ajouter ici son numéro d'article.
SELECTION = {
    '1005012218305341', '1005013423864459', '1005013649969502', '1005013650429488', '1005013650583206', '1005013640447192',
    '1005007162390265', '1005010561983893', '1005006960507392', '1005009022033803', '1005012809877861', '1005012499390091',
    '1005009146962362', '1005009147165300', '1005008544807237', '1005007399639551', '1005009384451504', '1005007588927862',
    # Ajouts du 24 déc. 2026
    '1005011661725862', '1005009948747136', '1005009269060840', '1005008842715257', '1005008451410512', '1005012817789438',
    '1005012013816900', '1005010398314084', '1005010744192885', '1005007160410436', '1005005969220668', '1005012453033216',
    '1005010598200115', '1005007210017051', '1005008966965834', '1005009031839679', '1005008230501152', '1005010282725262',
    '1005010097890153', '1005008921379300', '1005013467529734', '1005013531681272', '1005009847136074',
    '1005008557376105', '1005013542392948',
    # Ajouts du 29 déc. 2026 (liste « EVE MARLY 3 »)
    '1005002565785929', '1005005509740085', '1005012646936320', '1005013157007499', '1005010429332928', '1005011531078183',
    '1005011941710861', '1005010569830416', '1005010634239085', '1005009015224155', '1005002085979062', '1005012398048718',
    '1005010392521736', '1005013410992906', '1005006224751741', '1005013110946821', '1005012748715752', '1005012202308027',
    '1005013674552338', '1005012749156841', '1005008114546419', '32993552143', '4000390748039',
    # Écartés le 29 déc. : 1005013217371978, 1005013183457462 et 1005008718230710 (lingerie « style Lolita » vendue pour des filles,
    # ne jamais les ajouter) ; 1005005278104225 (épuisé, sauf 70B noir et rose).
    # En attente : 1005008557570652 (fiche prête, mais « Chanel » se lit sur toutes les photos : il faut d'autres photos).
    # Écartés : 1005009853177785 (vendu pour des filles de 9 à 16 ans, ne jamais l'ajouter), 1005013084914423 (même modèle que
    # 1005008230501152), 1005009844947939 (noté 1/5, « qualité épouvantable »).
    '1005006966337355', '1005008761097830', '1005006565195144', '1005005253761652', '1005012454891234', '1005012513111573',
}

def appliquer(produits, tout=False):
    """Renvoie (boutique, boudoir, masqués) dans l'ordre d'affichage."""
    par = {p['slug']: p for p in produits}
    ordre = {k: i for i, k in enumerate(FICHES)}
    connus = set(FICHES) | set(DOUBLONS) | MASQUES
    assert not (set(FICHES) - set(par)), set(FICHES) - set(par)
    assert not (set(par) - connus), ('À classer dans curation.py', set(par) - connus)
    shop, bd = [], []
    for slug, p in par.items():
        if slug in DOUBLONS: continue
        if not tout and (p.get('supplier_url') or '').split('/item/')[-1].split('.')[0] not in SELECTION: continue
        f = FICHES.get(slug, {})
        q = dict(p); q['ordre'] = ordre.get(slug, 9999); q['masque'] = slug in MASQUES
        for c in ('cat', 'sub', 'name', 'desc', 'details', 'fit', 'zoom', 'orig'):
            if c in f: q[c] = f[c]
        for a, b_ in MOTS: q['desc'] = q['desc'].replace(a, b_); q['details'] = [d.replace(a, b_) for d in q['details']]
        q['sizes'] = [t.replace('°', '') for t in q.get('sizes', [])]
        m = f.get('main')
        if isinstance(m, int): q['images'] = [p['images'][m]] + [u for i, u in enumerate(p['images']) if i not in (0, m)]
        elif m: q['images'] = [m] + [u for u in p['images'][1:] if u != m]
        (bd if q['cat'] == 'Le Boudoir' else shop).append(q)
    shop.sort(key=lambda p: ([r[0] for r in RAYONS].index(p['cat']), p['ordre']))
    bd.sort(key=lambda p: ([r[0] for r in SALONS].index(p['sub']), p['ordre']))
    return shop, bd
