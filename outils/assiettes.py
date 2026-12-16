# -*- coding: utf-8 -*-
"""Pages « Histoire de l'assiette » : une page par entrée, plat et dessert du dîner du monde.

Pages NON référencées : aucun lien depuis le site, absentes du plan du site, noindex,
adresse avec un suffixe aléatoire. On y accède par les QR codes imprimés sur la carte.

    python outils/assiettes.py        (depuis la racine du site)

Pour changer un plat : modifier son bloc dans PLATS ; garder le même « url » si le QR code
est déjà imprimé (sinon un nouveau suffixe donne une nouvelle adresse).
"""
import html, io, json, math, os, re

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER = "assiettes"
SITE = "https://pangea.website"
TALLY = "https://tally.so/r/1WroXp"
TABLE = (43.6733, 7.1900)   # Saint-Laurent-du-Var

COURS = {
    "entree": ("Entrée", "01"),
    "plat": ("Plat", "02"),
    "dessert": ("Dessert", "03"),
}

PLATS = [
  # ------------------------------------------------------------------ ENTRÉES
  dict(url="mercimek-koftesi-uptmw", cours="entree", nom="Mercimek köftesi", pays="Turquie", de="de Turquie",
    ville=("Ankara", 39.93, 32.86),
    accroche="Des boulettes « de viande »... sans un gramme de viande.",
    fiche=[("Origine", "Le sud-est de la Turquie, puis toutes les cuisines du pays"),
           ("Dans l’assiette", "Lentilles corail, boulgour fin, oignon, concentré de tomate et de piment, cumin, persil, citron"),
           ("Comment le manger", "Roulé dans une feuille de laitue, avec un filet de citron")],
    histoire=[
      ("Köfte veut dire boulette... de viande",
       "En turc, köfte désigne d’ordinaire une boulette de viande hachée. Celle-ci n’en contient pas : les lentilles et le boulgour, cuits ensemble puis pétris à la main, prennent sa place. C’est la cousine végétale du çiğ köfte, une spécialité du sud-est du pays préparée à l’origine avec de la viande crue."),
      ("L’empreinte des doigts, c’est la signature",
       "Chaque boulette est serrée dans le creux de la main et garde la marque des doigts. Pas de moule, pas de forme parfaite : une assiette de mercimek köftesi trahit toujours la main qui l’a faite."),
      ("La star des après-midi entre amies",
       "En Turquie, beaucoup de femmes se reçoivent à tour de rôle, une fois par mois : c’est le « gün », le « jour ». Sur la table, des dizaines de petits plats, et presque toujours un plateau de mercimek köftesi."),
    ],
    surprises=[
      ("Le père Noël était turc",
       "Saint Nicolas, l’évêque dont la légende a donné le père Noël, vivait au IVe siècle à Myre, aujourd’hui Demre, sur la côte sud de la Turquie. Son église s’y visite encore."),
      ("La tulipe n’est pas hollandaise",
       "Avant de faire la fortune des Pays-Bas, la tulipe était la fleur des sultans ottomans. Elle est arrivée en Europe au XVIe siècle, et son nom viendrait du turc tülbent, le turban, dont sa fleur rappelle la forme."),
      ("On lit l’avenir dans le café",
       "Le café turc est inscrit au patrimoine immatériel de l’UNESCO depuis 2013. Une fois la tasse bue, on la retourne sur la soucoupe et l’on « lit » les formes du marc : c’est le kahve falı. Un proverbe dit qu’une tasse de café offerte laisse un souvenir de quarante ans."),
      ("Une ville, deux continents",
       "Istanbul est coupée en deux par le Bosphore : une rive en Europe, l’autre en Asie. Des milliers d’habitants changent de continent chaque matin pour aller travailler, en ferry ou en métro sous la mer."),
    ],
    mot=("Afiyet olsun", "a-fi-yèt ol-soun", "Bon appétit. Mot à mot : « que ce soit la santé ». On le dit en servant, et même après le repas."),
    raconter="Les mercimek köftesi portent le nom de boulettes de viande mais n’en contiennent pas, et chacune garde l’empreinte des doigts de celui qui l’a faite."),

  dict(url="bolinho-de-arroz-egysg", cours="entree", nom="Bolinho de arroz", pays="Brésil", de="du Brésil",
    ville=("Brasília", -15.79, -47.88),
    accroche="Le riz d’hier, transformé en fête.",
    fiche=[("Origine", "Les cuisines familiales du Brésil"),
           ("Dans l’assiette", "Riz cuit la veille, œuf, farine, fromage, persil"),
           ("Comment le manger", "À la main, bien chaud, comme au comptoir d’un bar de quartier")],
    histoire=[
      ("Une recette anti-gaspillage avant l’heure",
       "Au Brésil, on mange du riz et des haricots presque tous les jours, et il en reste souvent. Le lendemain, le riz est écrasé avec un œuf, de la farine et du fromage, puis frit en petites boules : rien ne se perd."),
      ("Le roi des botecos",
       "Les botecos sont les petits bars de quartier, chaises en plastique et bière bien fraîche. On y grignote des « petiscos », et le bolinho en fait partie. Un concours né à Belo Horizonte, Comida di Buteco, élit même chaque année les meilleurs plats de bar."),
      ("Un cousin à la morue",
       "Sur le comptoir, il a souvent un voisin : le bolinho de bacalhau, à la morue, héritage direct du Portugal. Vous goûterez justement le bacalhau ce soir."),
    ],
    surprises=[
      ("Le pays porte le nom d’un arbre",
       "Le pau-brasil, un arbre au bois rouge comme la braise (« brasa »), était exporté vers l’Europe pour teindre les tissus. C’est ce commerce qui a donné son nom au pays."),
      ("Une capitale européenne en Amérique",
       "En 1808, fuyant les troupes de Napoléon, la cour du Portugal s’installe à Rio de Janeiro. Pendant treize ans, la capitale d’un empire européen se trouve de l’autre côté de l’Atlantique : un cas unique dans l’histoire."),
      ("Le plus grand Japon hors du Japon",
       "Le Brésil compte la plus grande communauté d’origine japonaise au monde hors du Japon, environ deux millions de personnes, surtout à São Paulo. Les premiers immigrants sont arrivés en 1908 sur le navire Kasato Maru."),
      ("On saute sept vagues",
       "Le soir du Nouvel An, des millions de Brésiliens s’habillent en blanc. Sur les plages, on saute sept vagues en faisant un vœu à chacune, en hommage à Iemanjá, la déesse de la mer."),
    ],
    mot=("Cafuné", "ca-fou-nè", "Le geste de passer tendrement les doigts dans les cheveux de quelqu’un. Un seul mot pour ça, et aucun équivalent en français."),
    raconter="Le Brésil porte le nom d’un arbre, et pendant treize ans, la capitale du Portugal était à Rio."),

  dict(url="zaalouk-gm1hw", cours="entree", nom="Zaalouk", pays="Maroc", de="du Maroc",
    ville=("Rabat", 34.02, -6.83),
    accroche="Une salade qui se mange sans couverts.",
    fiche=[("Origine", "Tout le Maroc"),
           ("Dans l’assiette", "Aubergine, tomate, ail, paprika, cumin, coriandre, huile d’olive"),
           ("Comment le manger", "Tiède ou à température ambiante, en le ramassant avec un morceau de pain")],
    histoire=[
      ("Une salade... cuite",
       "Au Maroc, le repas commence souvent par une ronde de petites « salades » : carottes au cumin, poivrons grillés, betteraves, et le zaalouk. Elles sont cuites, mijotées même, puis servies tièdes ou froides."),
      ("Le pain sert de fourchette",
       "Traditionnellement, on ne mange pas le zaalouk avec des couverts : on le pince avec un morceau de pain, le khobz, de la main droite et du bout des doigts."),
      ("L’aubergine a fait le voyage avant vous",
       "Venue d’Inde, l’aubergine a gagné la Méditerranée avec les marchands et les savants arabes. Son nom en garde la trace : al-bâdinjân en arabe, devenu alberginia en catalan, puis aubergine en français."),
    ],
    surprises=[
      ("La plus vieille université du monde a été fondée par une femme",
       "L’université Al Quaraouiyine, à Fès, a été fondée en 859 par Fatima al-Fihri, fille d’un riche marchand. Elle est considérée comme le plus ancien établissement d’enseignement encore en activité."),
      ("Le premier ami des États-Unis",
       "En 1777, le sultan du Maroc ouvre ses ports aux navires américains : il est l’un des tout premiers à reconnaître les jeunes États-Unis. Le traité d’amitié signé en 1786 n’a jamais été rompu depuis."),
      ("Le thé à la menthe est arrivé par l’Angleterre",
       "Il semble éternel, pourtant le thé vert ne s’est vraiment répandu au Maroc qu’au XIXe siècle, apporté par des marchands britanniques. On le verse de haut pour le faire mousser : la mousse est la fierté de celui qui sert."),
      ("Une ville peinte en bleu",
       "À Chefchaouen, dans les montagnes du Rif, les habitants repeignent leurs murs en bleu. Plusieurs explications circulent, et personne n’est d’accord sur la vraie."),
    ],
    mot=("Bssaha", "b’sa-ha", "« À ta santé ». On le dit à quelqu’un qui finit son repas, sort du hammam ou étrenne un vêtement neuf."),
    raconter="La plus vieille université du monde encore ouverte est au Maroc, et c’est une femme qui l’a fondée, en 859."),

  # ------------------------------------------------------------------ PLATS
  dict(url="yassa-s52gy", cours="plat", nom="Yassa", pays="Sénégal", de="du Sénégal",
    ville=("Dakar", 14.69, -17.44),
    accroche="Des oignons, du citron, et toute la teranga sénégalaise.",
    fiche=[("Origine", "La Casamance, au sud du Sénégal"),
           ("Dans l’assiette", "Poulet ou légumes, beaucoup d’oignons, citron, moutarde, piment, riz blanc"),
           ("Comment le manger", "Sur un lit de riz, idéalement autour d’un grand plat partagé")],
    histoire=[
      ("Né en Casamance",
       "Le yassa vient de Casamance, la région verte du sud du Sénégal. Il s’est répandu dans tout le pays, puis dans toute l’Afrique de l’Ouest."),
      ("Le secret, c’est la marinade",
       "La viande passe des heures, souvent une nuit, dans le citron et les oignons émincés. Les oignons sont ensuite confits longuement jusqu’à devenir fondants : dans un bon yassa, il y en a presque autant que de viande."),
      ("Un plat qui se partage",
       "Au Sénégal, on mange souvent autour d’un grand plat commun. Chacun se sert dans la portion devant lui, et l’hôte pousse les meilleurs morceaux vers ses invités."),
    ],
    surprises=[
      ("Le pays de la teranga",
       "Teranga signifie hospitalité en wolof, et c’est une fierté nationale : l’équipe de football s’appelle les « Lions de la Teranga ». Un invité inattendu trouve toujours une part à table."),
      ("Un lac vraiment rose",
       "Le lac Retba, près de Dakar, est rose à cause d’une micro-algue qui adore le sel. Les récolteurs de sel s’enduisent la peau de beurre de karité pour la protéger. C’est là qu’arrivait autrefois le rallye Paris-Dakar."),
      ("Le bout de l’Afrique",
       "La pointe des Almadies, à Dakar, est le point le plus à l’ouest de l’Afrique continentale. Prochaine terre en face : l’Amérique."),
      ("Un poète à l’Académie française",
       "Léopold Sédar Senghor, premier président du Sénégal et grand poète, est devenu en 1983 le premier Africain élu à l’Académie française."),
    ],
    mot=("Teranga", "té-ran-ga", "L’hospitalité, en wolof. Plus qu’un mot : une manière de vivre, et la raison pour laquelle on ne repart jamais le ventre vide."),
    raconter="Au Sénégal, l’hôte pousse les meilleurs morceaux vers ses invités, et près de Dakar, il y a un lac rose."),

  dict(url="bacalhau-8najn", cours="plat", nom="Bacalhau", pays="Portugal", de="du Portugal",
    ville=("Lisbonne", 38.72, -9.14),
    accroche="Le poisson national d’un pays dont les eaux n’en ont presque pas.",
    fiche=[("Origine", "Tout le Portugal"),
           ("Dans l’assiette", "Morue salée et séchée, pommes de terre, oignons, ail, huile d’olive"),
           ("Comment le manger", "Avec un généreux filet d’huile d’olive, comme au Portugal")],
    histoire=[
      ("Une recette pour chaque jour de l’année",
       "Les Portugais disent qu’il existe 365 façons de cuisiner le bacalhau, une par jour. Certains vont jusqu’à mille. Ils le surnomment « fiel amigo », le fidèle ami."),
      ("Un poisson qui vient de très loin",
       "La morue ne vit pas au large du Portugal mais dans les eaux froides de l’Atlantique Nord. Pendant des siècles, les pêcheurs portugais sont partis jusqu’à Terre-Neuve et au Groenland. Pendant la Seconde Guerre mondiale, leurs navires étaient peints en blanc pour être reconnus comme neutres : on les appelait la « flotte blanche »."),
      ("Deux jours dans l’eau avant la casserole",
       "Le bacalhau est vendu salé et séché, raide comme une planche. Avant de le cuisiner, on le fait tremper un à deux jours en changeant l’eau plusieurs fois. Et le soir de Noël, c’est lui qui trône sur la table des familles."),
    ],
    surprises=[
      ("La plus vieille alliance du monde",
       "Le Portugal et l’Angleterre sont alliés depuis 1373. Confirmée par le traité de Windsor en 1386, c’est la plus ancienne alliance encore en vigueur au monde."),
      ("Les Anglais lui doivent leur tasse de thé",
       "En 1662, la princesse portugaise Catherine de Bragance épouse le roi Charles II et lance la mode du thé à la cour d’Angleterre."),
      ("La tempura est portugaise",
       "Les beignets japonais tempura viendraient des missionnaires portugais du XVIe siècle, qui mangeaient du poisson frit pendant les « tempora », les jours de jeûne. Le mot japonais pour le pain, « pan », vient aussi de « pão ». En revanche, « arigatō » ne vient pas d’« obrigado » : c’est une légende."),
      ("Un pays qui porte le nom d’un port",
       "Le nom Portugal vient de Portus Cale, l’ancien nom de la région de Porto. La ville a donné son nom au pays, puis à son vin."),
    ],
    mot=("Saudade", "sô-da-de", "La nostalgie douce de ce qu’on a aimé et qui n’est plus là. Les Portugais disent qu’aucune autre langue n’a de mot pour ça."),
    raconter="La morue du bacalhau vient de l’Atlantique Nord, la tempura japonaise vient du Portugal, et les Anglais doivent leur thé à une princesse portugaise."),

  dict(url="nasi-goreng-wer6g", cours="plat", nom="Nasi goreng", pays="Indonésie", de="d’Indonésie",
    ville=("Jakarta", -6.21, 106.85),
    accroche="Le riz de la veille, devenu l’un des plats préférés de la planète.",
    fiche=[("Origine", "Toute l’Indonésie"),
           ("Dans l’assiette", "Riz cuit, échalotes, ail, piment, kecap manis (sauce soja sucrée), légumes, œuf"),
           ("Comment le manger", "Le matin, le midi ou à minuit, souvent avec un œuf au plat par-dessus")],
    histoire=[
      ("Nasi goreng veut dire « riz frit »",
       "Rien de plus simple : nasi, le riz, goreng, frit. On le prépare avec le riz cuit la veille, plus sec, qui saute mieux au wok. Comme le bolinho brésilien de ce soir, c’est une recette contre le gaspillage."),
      ("Le plat qui fait « tek-tek »",
       "Le soir, des vendeurs ambulants le cuisinent sur leur charrette et tapent sur leur poêle pour annoncer leur passage. On les appelle les vendeurs « tek-tek », d’après le bruit."),
      ("Deuxième plat le plus délicieux du monde",
       "En 2011, un grand vote des lecteurs de CNN l’a classé deuxième des 50 plats les plus délicieux du monde, juste derrière le rendang... un autre plat indonésien. En 2010 à Jakarta, où il a vécu enfant, Barack Obama l’avait d’ailleurs cité parmi ses souvenirs d’enfance."),
    ],
    surprises=[
      ("Plus de 17 000 îles",
       "L’Indonésie compte plus de 17 000 îles, dont plusieurs milliers sont habitées. D’un bout à l’autre, le pays est plus large que les États-Unis."),
      ("Une langue choisie pour unir",
       "On y parle plus de 700 langues. En 1928, de jeunes nationalistes choisissent comme langue commune non pas le javanais, la plus parlée, mais une forme de malais, plus neutre : c’est devenu l’indonésien."),
      ("Le ketchup vient de là-bas",
       "En indonésien, « kecap » désigne la sauce soja, comme le kecap manis de ce plat. Le mot ketchup viendrait d’un mot chinois du sud désignant une sauce de poisson, passé par le malais avant d’arriver en anglais."),
      ("Manhattan contre une île à muscade",
       "Au XVIIe siècle, la muscade ne poussait que dans les petites îles Banda et valait une fortune. En 1667, pour garder l’île de Run, les Hollandais laissent Manhattan aux Anglais."),
    ],
    mot=("Jam karet", "djam ka-rèt", "Littéralement « l’heure en caoutchouc » : l’heure qui s’étire. Un rendez-vous à 19 h ? Disons 19 h et quelques."),
    raconter="Le mot ketchup vient d’Asie, et les Hollandais ont préféré une île à muscade à Manhattan."),

  # ------------------------------------------------------------------ DESSERTS
  dict(url="malva-pudding-aori7", cours="dessert", nom="Malva pudding", pays="Afrique du Sud", de="d’Afrique du Sud",
    ville=("Pretoria", -25.75, 28.19),
    accroche="Un gâteau que l’on arrose encore brûlant.",
    fiche=[("Origine", "L’Afrique du Sud, héritage des cuisines hollandaises du Cap"),
           ("Dans l’assiette", "Farine, sucre, œuf, confiture d’abricot, beurre, crème"),
           ("Comment le manger", "Chaud, avec une crème anglaise ou une boule de glace")],
    histoire=[
      ("Le secret est dans la sauce",
       "À la sortie du four, on verse sur le gâteau brûlant une sauce au beurre, au sucre et à la crème. Il la boit entièrement et devient moelleux comme une éponge caramélisée."),
      ("Un nom que personne n’explique",
       "Malva veut dire guimauve en afrikaans, pour sa texture fondante, disent certains. D’autres pensent au vin de Malvoisie, qui accompagnait jadis les desserts. Personne n’a tranché."),
      ("Le dessert des grandes tablées",
       "Facile à préparer en grande quantité et toujours servi chaud, il est devenu le dessert des repas de famille et des fêtes, de Johannesburg au Cap."),
    ],
    surprises=[
      ("Trois capitales pour un seul pays",
       "L’Afrique du Sud a trois capitales : Pretoria pour le gouvernement, Le Cap pour le Parlement et Bloemfontein pour la justice."),
      ("Douze langues officielles",
       "Depuis 2023, le pays compte douze langues officielles, dont la langue des signes sud-africaine."),
      ("466/64",
       "En prison sur Robben Island, Nelson Mandela portait le numéro 46664 : il était le 466e prisonnier arrivé en 1964. Ce numéro est devenu le nom de sa campagne contre le sida."),
      ("Le rooibos ne pousse que là",
       "Le rooibos, l’infusion rouge sans théine, ne pousse que dans une petite région de montagnes au nord du Cap, le Cederberg. Les tentatives de le cultiver ailleurs ont presque toutes échoué."),
    ],
    mot=("Ubuntu", "ou-boun-tou", "« Je suis parce que nous sommes. » Une idée chère à Nelson Mandela et à Desmond Tutu : on n’existe qu’à travers les autres."),
    raconter="L’Afrique du Sud a trois capitales, et le numéro de prisonnier de Mandela est devenu le nom d’une campagne contre le sida."),

  dict(url="suji-halwa-vo0rf", cours="dessert", nom="Suji halwa", pays="Inde", de="d’Inde",
    ville=("New Delhi", 28.61, 77.21),
    accroche="Le dessert que l’on offre aux dieux, puis aux invités.",
    fiche=[("Origine", "Le nord et l’ouest de l’Inde"),
           ("Dans l’assiette", "Semoule de blé (suji), ghee, sucre, lait ou eau, cardamome, amandes"),
           ("Comment le manger", "Tiède, à la cuillère")],
    histoire=[
      ("D’abord pour les dieux",
       "Lors de nombreuses cérémonies hindoues, le suji halwa est d’abord offert aux divinités, puis partagé entre tous : c’est le prasad, la nourriture bénie. Dans l’ouest de l’Inde, on l’appelle sheera."),
      ("Halwa veut dire « doux »",
       "Le mot vient de l’arabe hulw, doux. De la Turquie (helva) à l’Inde, on retrouve des cousins de ce dessert tout au long des anciennes routes marchandes : le mercimek köftesi turc et le suji halwa sont presque voisins ce soir."),
      ("Le ghee, l’or des cuisines",
       "Le ghee est un beurre clarifié, débarrassé de son eau et de son petit-lait. Il se conserve longtemps sans réfrigérateur, ce qui en a fait un trésor des cuisines indiennes."),
    ],
    surprises=[
      ("Le shampoing vient d’Inde",
       "Le mot vient du hindi « chāmpo », masser. Pyjama et bungalow sont aussi des mots arrivés dans nos langues en passant par l’Inde."),
      ("Les échecs, et les serpents et échelles",
       "Le jeu d’échecs descend du chaturanga, né en Inde vers le VIe siècle. Le jeu des serpents et échelles aussi : à l’origine, il enseignait que les bonnes actions font monter et les mauvaises font redescendre."),
      ("Nos chiffres sont indiens",
       "Les chiffres que l’on dit « arabes » sont nés en Inde, et les mathématiciens indiens ont fait du zéro un vrai nombre : Brahmagupta en donne les règles de calcul dès l’an 628."),
      ("Les dabbawalas de Bombay",
       "Chaque jour, environ 5 000 livreurs apportent quelque 200 000 repas faits maison, en gamelles, des cuisines familiales jusqu’aux bureaux, grâce à des codes peints à la main, presque sans erreur. Harvard en a fait une étude de cas."),
    ],
    mot=("Jugaad", "djou-gâd", "L’art de bricoler une solution ingénieuse avec trois fois rien. Une philosophie nationale."),
    raconter="Le mot shampoing vient d’Inde, tout comme le zéro, les échecs et le jeu des serpents et échelles."),

  dict(url="peach-cobbler-nx6qa", cours="dessert", nom="Peach cobbler", pays="États-Unis", de="des États-Unis",
    ville=("Washington", 38.90, -77.04),
    accroche="Un dessert de pionniers, bricolé avec ce qu’il y avait.",
    fiche=[("Origine", "Le sud des États-Unis"),
           ("Dans l’assiette", "Pêches, sucre, cannelle, beurre, pâte à biscuit"),
           ("Comment le manger", "Tiède, idéalement avec une boule de glace à la vanille")],
    histoire=[
      ("Un pudding anglais de fortune",
       "Les colons anglais arrivés en Amérique n’avaient ni les ingrédients ni les fours de chez eux. Ils ont recouvert des fruits d’une pâte grossière, cuite dans une marmite sur le feu : le cobbler était né."),
      ("D’où vient ce nom ?",
       "Peut-être de « cobbled together », bricolé à la va-vite. Peut-être des « cobblestones », les pavés, que rappelle la pâte toute bosselée. Les historiens hésitent encore."),
      ("Un pilier de la soul food",
       "Dans les familles afro-américaines du Sud, le peach cobbler est le dessert des dimanches et des grandes tablées. Il a même sa journée nationale, le 13 avril."),
    ],
    surprises=[
      ("La pêche est chinoise",
       "Le pêcher vient de Chine, où il est cultivé depuis des millénaires. Les Européens le croyaient perse : son nom latin, Prunus persica, garde l’erreur, et le mot « pêche » en descend."),
      ("L’État de la pêche n’est pas le premier",
       "La Géorgie se surnomme le « Peach State » et met une pêche sur ses plaques d’immatriculation. Pourtant, la Californie en produit bien plus."),
      ("Plus de 70 rues Peachtree",
       "À Atlanta, la capitale de la Géorgie, plus de 70 rues portent le nom de Peachtree. Donner rendez-vous « sur Peachtree » ne suffit pas."),
      ("Une dinde graciée chaque année",
       "Avant Thanksgiving, le président des États-Unis « gracie » officiellement une dinde, qui finira ses jours dans une ferme au lieu de finir dans un four."),
    ],
    mot=("Potluck", "pot-leuk", "Un repas où chaque invité apporte un plat à partager. Un peu comme un dîner du monde."),
    raconter="La pêche vient de Chine, le cobbler est un pudding de fortune, et chaque année le président américain gracie une dinde."),
]


SUR = {"Turquie": "la Turquie", "Brésil": "le Brésil", "Maroc": "le Maroc", "Sénégal": "le Sénégal", "Portugal": "le Portugal",
       "Indonésie": "l’Indonésie", "Afrique du Sud": "l’Afrique du Sud", "Inde": "l’Inde", "États-Unis": "les États-Unis"}


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return round(6371 * 2 * math.asin(math.sqrt(h)), -1)


def fr(t):
    """Échappe le texte et pose les espaces insécables de la typographie française."""
    t = html.escape(t, quote=False)
    t = re.sub(r" ([:;?!»])", "\u00a0\\1", t)
    t = t.replace("« ", "«\u00a0")
    t = re.sub(r"(\d) (\d{3})", "\\1\u202f\\2", t)
    t = re.sub(r"\b(\d+) (h|km|ans|repas|livreurs|îles|langues|rues|façons)\b", "\\1\u00a0\\2", t)
    t = re.sub(r"\b(XVIe|XVIIe|XIXe|IVe|VIe) siècle", "<span class=\"sc\">\\1</span>\u00a0siècle", t)
    return t.replace("\u00a0", "&nbsp;").replace("\u202f", "&#8239;")


def nombre(n):
    return f"{int(n):,}".replace(",", "&#8239;")


TETE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{nom} · L’histoire de l’assiette · PANGEA</title>
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="referrer" content="strict-origin">
<meta name="description" content="{desc}">
<meta name="theme-color" content="{theme}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="PANGEA">
<meta property="og:title" content="{nom} · L’histoire de l’assiette">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{site}/assets/img/partage/apercu-partage.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="fr_FR">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/img/logo/pangea-favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/logo/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/css/premium.css?v=20261216a">
<link rel="stylesheet" href="/assets/css/assiettes.css?v=20261216a">
<script>document.documentElement.classList.add("js");</script>
</head>
"""


def page(i, p):
    cours, num = COURS[p["cours"]]
    rang = [q for q in PLATS if q["cours"] == p["cours"]].index(p) + 1
    dist = km(TABLE, (p["ville"][1], p["ville"][2]))
    theme = {"entree": "#f2be5c", "plat": "#cb5731", "dessert": "#1a1210"}[p["cours"]]
    out = [TETE.format(nom=p["nom"], desc=html.escape(p["accroche"]), theme=theme, site=SITE)]
    out.append(f'<body class="assiette assiette--{p["cours"]}">\n')
    out.append('<a class="evitement" href="#contenu">Aller au contenu</a>\n')
    out.append(f'''<header class="as-tete">
  <a class="as-logo" href="/" aria-label="PANGEA, le site du dîner du monde"><img src="/assets/img/logo/pangea-logo.svg" alt="" width="554" height="174"></a>
  <p class="as-repere"><span class="as-repere-num">{num}</span> {cours} <span class="as-repere-sep">/</span> {rang} sur 3</p>
</header>

<main id="contenu">
<section class="as-ouverture" aria-labelledby="titre">
  <div class="as-ouverture-fond" aria-hidden="true"><span class="as-rond as-rond--1"></span><span class="as-rond as-rond--2"></span></div>
  <p class="as-sur">L’histoire de l’assiette</p>
  <h1 id="titre" class="as-titre">{fr(p["nom"])}</h1>
  <p class="as-pays">{fr(p["pays"])}</p>
  <p class="as-accroche">{fr(p["accroche"])}</p>
  <p class="as-distance"><span class="as-distance-km">{nombre(dist)}&nbsp;km</span><span class="as-distance-txt">entre votre table et {fr(p["ville"][0])}, à vol d’oiseau</span></p>
</section>

<section class="as-fiche" id="fiche" aria-label="La fiche du plat">
  <dl class="as-carton">
''')
    for dt, dd in p["fiche"]:
        out.append(f'    <div><dt>{fr(dt)}</dt><dd>{fr(dd)}</dd></div>\n')
    out.append('''  </dl>
</section>

<section class="as-bloc" aria-labelledby="t-histoire">
  <p class="as-etiquette">Dans l’assiette</p>
  <h2 id="t-histoire" class="as-h2">Ce que raconte le plat</h2>
  <ol class="as-recits">
''')
    for k, (t, txt) in enumerate(p["histoire"], 1):
        out.append(f'    <li class="as-recit revele"><span class="as-recit-num" aria-hidden="true">{k:02d}</span><h3>{fr(t)}</h3><p>{fr(txt)}</p></li>\n')
    out.append(f'''  </ol>
</section>

<section class="as-bloc as-bloc--pays" aria-labelledby="t-pays">
  <p class="as-etiquette">Le pays</p>
  <h2 id="t-pays" class="as-h2">{len(p["surprises"])} choses que l’on ignore sur {fr(SUR[p["pays"]])}</h2>
  <ul class="as-surprises">
''')
    for t, txt in p["surprises"]:
        out.append(f'    <li class="as-surprise revele"><p class="as-surprise-sur">Le saviez-vous&nbsp;?</p><h3>{fr(t)}</h3><p>{fr(txt)}</p></li>\n')
    mot, pron, sens = p["mot"]
    out.append(f'''  </ul>
</section>

<section class="as-mot revele" aria-labelledby="t-mot">
  <p class="as-etiquette" id="t-mot">Un mot à rapporter</p>
  <p class="as-mot-mot" lang="und">{fr(mot)}</p>
  <p class="as-mot-pron">se dit «&nbsp;{fr(pron)}&nbsp;»</p>
  <p class="as-mot-sens">{fr(sens)}</p>
</section>

<section class="as-raconter revele" aria-labelledby="t-raconter">
  <p class="as-etiquette" id="t-raconter">À raconter en rentrant</p>
  <blockquote class="as-citation"><p>«&nbsp;{fr(p["raconter"])}&nbsp;»</p></blockquote>
</section>

<nav class="as-autres" aria-labelledby="t-autres">
  <p class="as-etiquette" id="t-autres">Les autres assiettes du dîner</p>
''')
    for c in COURS:
        lc, ln = COURS[c]
        out.append(f'  <div class="as-autres-cours"><p class="as-autres-titre"><span>{ln}</span> {lc}</p><ul>\n')
        for q in [q for q in PLATS if q["cours"] == c]:
            courant = ' aria-current="page"' if q is p else ''
            out.append(f'    <li><a href="/{DOSSIER}/{q["url"]}/"{courant}><span class="as-autres-nom">{fr(q["nom"])}</span><span class="as-autres-pays">{fr(q["pays"])}</span></a></li>\n')
        out.append('  </ul></div>\n')
    out.append(f'''</nav>
</main>

<footer class="as-pied">
  <p class="as-pied-devise">Le goût, l’amitié et le partage</p>
  <p class="as-pied-actions"><a class="bouton bouton--plein" href="{TALLY}">Donner mon avis sur le dîner</a><a class="lien-fleche" href="/">Le site de PANGEA <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M13 6l6 6-6 6"/></svg></a></p>
  <p class="as-pied-note">Anecdotes rassemblées par l’équipe de PANGEA pour le dîner du monde du 28&nbsp;janvier&nbsp;2027 à la Villa Medusa.</p>
</footer>

<script>
  /* Les blocs apparaissent en douceur à mesure qu'on lit (rien si le système demande moins d'animations) */
  (function () {{
    if (!("IntersectionObserver" in window) || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    document.documentElement.classList.add("avec-revele");
    var io = new IntersectionObserver(function (es) {{ es.forEach(function (e) {{ if (e.isIntersecting) {{ e.target.classList.add("vu"); io.unobserve(e.target); }} }}); }}, {{ rootMargin: "0px 0px -12% 0px" }});
    document.querySelectorAll(".revele").forEach(function (el) {{ io.observe(el); }});
  }})();
</script>
</body>
</html>
''')
    return "".join(out)


def main():
    liste = []
    for i, p in enumerate(PLATS):
        d = os.path.join(RACINE, DOSSIER, p["url"])
        os.makedirs(d, exist_ok=True)
        io.open(os.path.join(d, "index.html"), "w", encoding="utf-8", newline="\n").write(page(i, p))
        liste.append({"cours": p["cours"], "nom": p["nom"], "pays": p["pays"], "url": f"{SITE}/{DOSSIER}/{p['url']}/"})
    io.open(os.path.join(RACINE, "outils", "assiettes-adresses.json"), "w", encoding="utf-8").write(json.dumps(liste, ensure_ascii=False, indent=1))
    for l in liste:
        print(l["nom"], l["url"])


if __name__ == "__main__":
    main()
