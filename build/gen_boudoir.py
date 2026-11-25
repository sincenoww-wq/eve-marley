# Génère build/boudoir.json : la collection « Le Boudoir » (réservée aux adultes).
# Sélection du 25/11/2026 à partir de la liste fournie. Coût = prix affiché + livraison standard.
# Écartés : photos avec poitrine nue ou modèles ouverts (1005013649969502, 1005010561983893,
# 1005006565195144, 1005005253761652), photos de mauvaise qualité (1005009146962362),
# doublon déjà en boutique (1005009147165300).
import json, os, re, unicodedata

CDN = 'https://ae-pic-a1.aliexpress-media.com/kf/'
SXL = ['S', 'M', 'L', 'XL']

def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

# (id, sous-catégorie, coût, nom, coloris, tailles, description, détails, images)
B = [
 ('1005013650583206', 'Jarretelles', 15.12, 'Parure Cils Chocolat', ['Chocolat', 'Bordeaux', 'Ivoire', 'Noir'], SXL,
  "Quatre pièces en dentelle à cils : soutien-gorge push-up, string, porte-jarretelles et jarretières. Un brun chocolat profond, rare et terriblement élégant.",
  ['Dentelle à cils', '4 pièces coordonnées', 'Push-up'],
  'S5d7ef707aebd4f9c8316cd75a9d17ce12 Sc06f3dc79a5444cfaff36b9ee3f6aef7y S4faa5d52b7454edf9b584da757edad3am'),
 ('1005013423864459', 'Jarretelles', 8.89, 'Parure Cils Bordeaux', ['Bordeaux', 'Bleu nuit'], ['XS', 'S', 'M', 'L', 'XL'],
  "Une dentelle bordeaux bordée de cils, un porte-jarretelles taille haute et ses jarretières : la parure des soirs où l'on ose.",
  ['Dentelle à cils transparente', '4 pièces coordonnées', 'Jarretières assorties'],
  'S688b98678ee24271a55cf14be261ebf8O S31007da5d16a466d881538fdfa89154c0 Sf89b677aa89f4cc591bde385417464ee7'),
 ('1005013640447192', 'Jarretelles', 22.65, 'Parure Noire Nœud & Jarretelles', ['Noir'], ['S', 'M', 'L'],
  "Un push-up rehaussé d'un nœud, une maille brodée transparente, un string et une ceinture porte-jarretelles : le noir dans toute sa sensualité.",
  ['Dentelle brodée et maille', 'Push-up à nœud', '3 pièces coordonnées'],
  'Sdf9757d02bb2466b9a0affc60af7cee7X See006e36d35e493d9eab5992c032a4e5a Sb9217e09e1dd4244a33494bc5085cb28K'),
 ('1005013650429488', 'Jarretelles', 14.77, 'Parure Fleurs Roses & Jarretelles', ['Blanc et rose', 'Rose'], SXL,
  "Des fleurs roses brodées sur une dentelle transparente, un string et des jarretelles volantées : la séduction en version tendre.",
  ['Broderie florale', 'Jarretelles volantées', '3 pièces coordonnées'],
  'S5325d110892446898f22ef011e7ac621w Sca46c4de12624cd6bed89e7d839f62b15 S535b610cc1924617ae51db8bb1371062V'),
 ('1005009022033803', 'Jarretelles', 13.89, 'Parure Noire Boucles Dorées', ['Noir', 'Noir modèle A', 'Vert', 'Rouge'], SXL,
  "Une dentelle noire brodée de fleurs, des boucles métal dorées et quatre pièces assorties : une parure graphique et assumée.",
  ['Dentelle brodée', 'Boucles métal dorées', '4 pièces coordonnées'],
  'S2526f0b67f55415a936bf17304efb82eZ S2c0d58b123cd4cd6beae121373478ca5Z'),
 ('1005012809877861', 'Corsets', 21.79, 'Corset Dentelle Noire', ['Noir', 'Blanc'], ['S', 'M', 'L'],
  "Un corset ajusté en dentelle florale transparente, avec string et jarretelles : il sculpte la taille et dessine la silhouette.",
  ['Corset ajusté', 'Dentelle florale transparente', 'String et jarretelles'],
  'Se9b51910a8474d679a5af042d0c46597h S2ba4981ebf614ff2b22fca735d0f6ac8p S5dc88249f80e4b5985c6119cf2033cc0Q'),
 ('1005012513111573', 'Corsets', 20.02, 'Corset Floral & Bas', ['Blanc', 'Noir'], SXL,
  "Un corset à baleines brodé de fleurs, bordé de volants, avec son string et ses bas : la pièce d'exception du boudoir.",
  ['Corset à baleines', 'Volants et broderies', 'Bas assortis'],
  'Sbab64d85c12a41e1ac1f389f4bd1447bC S7b767b08f84d41fdbcd230f64f6c06e8b S7127b05774224677aa03881b95ca1eab2'),
 ('1005012499390091', 'Corsets', 15.99, 'Corset Mariée à Baleines', ['Blanc'], ['S', 'M', 'L'],
  "Un corset blanc à baleines, brodé et romantique, avec string et jarretières : pensé pour la nuit de noces.",
  ['Corset à baleines', 'Broderie romantique', '3 pièces coordonnées'],
  'S85c48ce6559343919a93f20658faef5ck S6f7ded2c883542cca205c036ed02dfafm S90b5365b6e074c55a1e0c09901291cber'),
 ('1005012454891234', 'Corsets', 25.23, 'Guêpière Ivoire Brodée', ['Ivoire'], ['XS (34)', 'S (36)', 'M (38)', 'L (40/42)', 'XL (44)'],
  "Une guêpière ivoire en tulle brodé, à bretelles fines, avec ses jarretelles : trois pièces d'une grande délicatesse.",
  ['Tulle brodé', 'Guêpière à jarretelles', '3 pièces'],
  'S7f5a08e499004160a774f18c91e41fbd1 S3936518c7ec64b0e835e5b41996bdf7eP S0db2cba3e2d8459ab12ed75690817832A'),
 ('1005008842715257', 'Parures', 6.29, 'Parure Roses Noires', ['Noir', 'Bordeaux', 'Violet', 'Brun'], SXL,
  "Des roses brodées sur un tulle noir transparent, soutien-gorge et string assortis : le romantisme en clair-obscur.",
  ['Tulle brodé de roses', 'Armatures fines', 'Soutien-gorge + string'],
  'S70a75d1714b24495a2f7bdde9f7067f6M S448d4237200547aa98b67a6a5bdf256c6 Se16fea2212ea4e2c862253d8175ae9f78'),
 ('1005012218305341', 'Parures', 6.89, 'Parure Dentelle Ultra-fine', ['Blanc', 'Lavande'], SXL,
  "Une dentelle florale si fine qu'elle se fait oublier : un ensemble transparent, en blanc pur ou lavande.",
  ['Dentelle florale ultra-fine', 'Transparences', 'Soutien-gorge + string'],
  'S8544e5b7e4d24b19bde4ee9e634ab37c5.jpeg S5368696415174a37bab4942259e62f3eW Sde9202a923b2401485a56a585a1a0b99Y'),
 ('1005010111624475', 'Parures', 5.29, 'Parure Satin Café', ['Café', 'Bordeaux', 'Prune'], SXL,
  "Un satin brun lustré, des broderies florales ton sur ton : une parure chaude et sophistiquée.",
  ['Satin lustré', 'Broderies ton sur ton', 'Soutien-gorge + string'],
  'S0173f8322d2b4bc9844bcaf5b97ced41D.png Sb3ff70571d644d0a86ee3520cfbf83cd2 Sad4f6b4f50874bedac068ab0a55109c3V'),
 ('1005012817789438', 'Parures', 7.59, 'Parure Mariée Brodée', ['Blanc'], SXL,
  "Une dentelle blanche brodée, festonnée, et son string assorti : la parure immaculée des grands jours.",
  ['Dentelle brodée festonnée', 'Armatures', 'Soutien-gorge + string'],
  'S0ee7659395114ba3ae10580558ab9ea4L.png S75b41025d7084dbe847969f43f8a1883q Sbf53517129fc45daba4b625bbe9935dd2'),
 ('1005007162390265', 'Parures', 4.19, 'Parure Dentelle Fée', ['Rose', 'Bordeaux', 'Noir', 'Blanc', 'Rouge'], SXL,
  "Une broderie féerique sur dentelle transparente, des bretelles graphiques : légère, joueuse, irrésistible.",
  ['Dentelle brodée transparente', 'Bretelles graphiques', 'Soutien-gorge + string'],
  'S709bb6e0b71c451bbbbb3438bf0602923 S70791018c28c466c930ac9ef26bd328b0 S91d1434d0959416ea1d4d7abb4b4e068z'),
 ('1005006960507392', 'Parures', 6.79, 'Parure Roses Brodées', ['Rose', 'Bordeaux', 'Noir', 'Ivoire', 'Bleu', 'Brun', 'Bleu ciel', 'Vert', 'Lavande', 'Blanc'], SXL,
  "Des roses rouges brodées sur un tulle transparent, et une palette de dix couleurs : la parure à collectionner.",
  ['Tulle brodé de roses', 'Nœuds satinés', '10 coloris'],
  'Se3ef98e13d54412e9ef600ab3a0ec79cO.png S21738370dc6d4939938bbf360c2f86d6c Seb90f914ad9c41e9bed01a3878a83542v'),
 ('1005008544807237', 'Nuits', 7.39, 'Nuisette Volants & String', ['Rose', 'Vert', 'Bordeaux', 'Noir', 'Blanc', 'Bleu'], ['S', 'M', 'L', 'XL', 'XXL'],
  "Une nuisette fendue en satin et dentelle, des volants à l'ourlet, un string assorti : douce et provocante à la fois.",
  ['Satin et dentelle', 'Ouverture devant', 'String assorti'],
  'S367d224b2dd24032b0d7fc05f9d09196V Sdda675b238f14d648ab3ba19fd55e2124 Sbbfb61a78d6143ceaea9a50a253662a8W'),
 ('1005007399639551', 'Nuits', 3.99, 'Nuisette Satin Rouge', ['Rouge', 'Noir', 'Violet', 'Rose', 'Blanc', 'Gris'], ['Taille unique'],
  "Un satin rouge vif, un décolleté de dentelle et de fines bretelles : la nuisette de la Saint-Valentin.",
  ['Satin', 'Décolleté dentelle', 'Bretelles fines'],
  'Sacf2dfceface4c8ab9ea5ab740fcb1ecC Sd041e7a8e0084453a4808c5d1f4568c54 S2abfc3cf5917413a8eda9a6aa8618ca6r'),
 ('1005009384451504', 'Nuits', 7.99, 'Nuisette Satin Ivoire', ['Blanc', 'Noir', 'Rose', 'Rouge'], SXL,
  "Un satin ivoire lumineux bordé de dentelle champagne et fendu sur le côté : l'élégance d'une robe du soir.",
  ['Satin', 'Bordures de dentelle', 'Fente latérale'],
  'S58658b8fdc334dca9d80d7ee97d9f400X Sb8e7f28429bf43d4b4d9390cfd01ddf23 S2acc9fad845d48c29e0632fc30ae10f5N'),
 ('1005007588927862', 'Nuits', 5.59, 'Pyjashort Satin Dentelle Noire', ['Champagne', 'Noir', 'Rouge', 'Rose', 'Bleu', 'Gris', 'Bleu nuit'], ['S', 'M', 'L'],
  "Un caraco et un short en satin, bordés d'une dentelle noire généreuse : le pyjama qui n'en a que le nom.",
  ['Satin', 'Dentelle noire', 'Caraco + short'],
  'See15930175dd43358226de30e6f95abfB S2d3d636346be45a0bded65fcd52e001aq S3a486f64739a43fb9e7f8f1fecdbcfacX'),
 ('1005006966337355', 'Nuits', 16.89, 'Ensemble Nuit Kimono 4 pièces', ['Vert', 'Noir', 'Rose', 'Violet', 'Bleu marine', 'Bordeaux'], ['S', 'M', 'L', 'XL', 'XXL'],
  "Un kimono en satin, une bralette et un string en dentelle, un short assorti : le vestiaire du soir, complet.",
  ['Kimono en satin', 'Bralette et string en dentelle', '4 pièces'],
  'Sf4c7ef9cab2a47cabfea6907a05b4da51 S505de2c6e45143e2aac801c5d24781e8v S6469bbc4d8ce41d781c9c22da5fe7cabX'),
 ('1005008761097830', 'Nuits', 4.99, 'Déshabillé Voile & Dentelle', ['Noir', 'Rouge', 'Blanc', 'Rose', 'Violet'], SXL,
  "Un déshabillé en voile transparent bordé de dentelle, ceinturé, avec son string : à porter sur la peau.",
  ['Voile transparent', 'Bordures de dentelle', 'String assorti'],
  'Sb3190f954b764b2caf35035fcb048aecS S8098f5e0c6d3461092148e078c591b63C S7ba03bed34bf4acb9a2d905ca35e2e17f'),
]

out, seen = [], set()
for pid, sub, cost, name, colors, sizes, desc, details, imgs in B:
    slug = 'boudoir-' + slugify(name)
    assert slug not in seen; seen.add(slug)
    images = [CDN + (k if '.' in k else k + '.jpg') for k in imgs.split()]
    out.append(dict(slug=slug, name=name, cat='Le Boudoir', sub=sub, cost=round(cost, 2), images=images, colors=colors,
                    sizes=sizes, desc=desc, details=details, boudoir=True, supplier_url=f'https://fr.aliexpress.com/item/{pid}.html'))
json.dump(out, open(os.path.join(os.path.dirname(__file__), 'boudoir.json'), 'w'), ensure_ascii=False, indent=1)
print(len(out), 'pièces au Boudoir')
