# Aide

Guides pas à pas pour AutoShuttersControl (ASC). La page *AutoShuttersControl* dans la barre latérale de Home
Assistant renvoie ici avec **Help** en haut à droite.

L'interface d'ASC n'existe qu'en anglais et en allemand : avec Home Assistant en français, elle s'affiche en
anglais. Les noms des pages, champs et boutons sont donc cités en anglais, *en italique*.

**Guides** (en anglais)

- [Getting started](../en/getting-started.md) : installer, ajouter, premiers volets, en 5 minutes.
- [Setup step by step](../en/setup.md) : de l'installation aux profils, recettes pour les pièces typiques et
  passage depuis FHEM.
- [User guide](../en/usage.md) : pour tout le foyer. Ce que les volets font seuls, comment les piloter à la
  main, pourquoi un volet bouge (ou non).
- [Documentation](../en/README.md) : tous les réglages en détail.

**Comment faire … ?**

1. [Où modifier les réglages ?](#1-où-modifier-les-réglages-)
2. [Modifier plusieurs volets à la fois](#2-modifier-plusieurs-volets-à-la-fois)
3. [Supprimer une valeur propre](#3-supprimer-une-valeur-propre)
4. [Protection pluie : fermer le volet quand il pleut et que la fenêtre est ouverte](#4-protection-pluie--fermer-le-volet-quand-il-pleut-et-que-la-fenêtre-est-ouverte)
5. [Radar de pluie du DWD au lieu d'un capteur de pluie](#5-radar-de-pluie-du-dwd-au-lieu-dun-capteur-de-pluie)
6. [Protection anti-blocage à la porte-fenêtre](#6-protection-anti-blocage-à-la-porte-fenêtre)
7. [Configurer l'ombrage](#7-configurer-lombrage)
8. [Savoir pourquoi un volet bouge (ou non)](#8-savoir-pourquoi-un-volet-bouge-ou-non)
9. [Journal de débogage : suivre une erreur](#9-journal-de-débogage--suivre-une-erreur)
10. [Intimité TV : personne ne voit l'écran depuis l'extérieur](#10-intimité-tv--personne-ne-voit-lécran-depuis-lextérieur)
11. [Urgence / fumée / alarme et panique](#11-urgence--fumée--alarme-et-panique)
12. [Lumière de réveil : le volet s'ouvre avant le réveil du téléphone](#12-lumière-de-réveil--le-volet-souvre-avant-le-réveil-du-téléphone)
13. [Alertes tempête et grêle du service météo](#13-alertes-tempête-et-grêle-du-service-météo)
14. [Commander les volets à la voix (Assist, Alexa, Google)](#14-commander-les-volets-à-la-voix-assist-alexa-google)
15. [Messages sur le téléphone avec boutons](#15-messages-sur-le-téléphone-avec-boutons)
16. [Vacances : simuler une présence](#16-vacances--simuler-une-présence)
17. [Suivre les mouvements et l'entretien](#17-suivre-les-mouvements-et-lentretien)
18. [Page de l'intégration lente : moins d'entités](#18-page-de-lintégration-lente--moins-dentités)

Survolez les champs, en-têtes de colonnes, interrupteurs et boutons avec la souris : une info-bulle les
explique.

## 1. Où modifier les réglages ?

Chaque valeur s'applique dans cet ordre : **volet → profil → global → défaut**. Un champ vide reprend la valeur
du niveau suivant.

- **Global** (tous les volets) : page *AutoShuttersControl*, onglet *Globals*, bouton *Edit*. Ou *Paramètres →
  Appareils et services → AutoShuttersControl → Configurer*.
- **Profil** (un groupe, p. ex. « Côté sud ») : onglet *Edit covers*, en bas avec les profils.
- **Volet** : onglet *Edit covers*, cliquer sur le nom du volet.

Les réglages sont répartis sur des pages (*Schedule*, *Sensors*, *Window contacts*, *Shading*, *Rain, wind and
frost* …). Sous chaque champ, un texte explique son rôle. Les modifications ne s'appliquent qu'après **Save**.

Un réglage introuvable ? Au début, ASC n'affiche que les principaux. Activez la **vue expert** : dans la boîte
de dialogue avec l'entrée de menu *Switch to the expert view*, dans l'onglet *Edit covers* avec le bouton
*Expert view*. *Export*, *Import* et *Reset fields to the default* ne figurent que dans le menu de la vue
expert.

## 2. Modifier plusieurs volets à la fois

1. Ouvrir l'onglet *Edit covers*.
2. Cocher les volets à gauche.
3. Cliquer sur **Edit selected**.
4. Modifier la valeur, p. ex. sur la page *Privacy*. Les champs où les volets ont des valeurs différentes
   affichent *different values*. Ils restent ainsi tant que vous ne les modifiez pas.
5. **Save**.

## 3. Supprimer une valeur propre

- Champs de nombre et d'heure : vider le champ.
- Listes de choix : choisir l'entrée entre parenthèses, p. ex. *on (default)* ou *off (global)*. La parenthèse
  indique d'où vient la valeur.
- Ou cliquer sur **Global** ou **Default** à côté du champ.

Puis **Save**. Le volet reprend la valeur du profil, des réglages globaux ou du défaut.

## 4. Protection pluie : fermer le volet quand il pleut et que la fenêtre est ouverte

La protection pluie (*Rain protection*) est active dès le départ. Elle a besoin d'un capteur de pluie et d'un
contact de fenêtre.

1. Global, page *Sensors* : choisir le **capteur de pluie** (*Rain sensor* : capteur binaire, quantité de pluie
   ou le radar de pluie du DWD, voir [5](#5-radar-de-pluie-du-dwd-au-lieu-dun-capteur-de-pluie)).
2. Sur le volet, page *Window contacts* : saisir le **contact de fenêtre**.
3. Page *Rain, wind and frost*, tout en haut. La vue simple n'y affiche que l'interrupteur ; les champs
   ci-dessous sont dans la vue expert (voir [1](#1-où-modifier-les-réglages-)) :
   - *Rain protection drives* : *Only at the start of the rain* (défaut) ne ferme que si la fenêtre est ouverte
     au début de la pluie. Si vous l'ouvrez pendant la pluie pour aérer, le volet reste ouvert. *Always* ferme
     à chaque fenêtre ouverte tant qu'il pleut.
   - *Tilted window counts as* : *Half (50 %)* (défaut : seulement la moitié du chemin, couvre la partie
     supérieure, plus ouverte), *Open* ou *Closed*.
   - *With lock-out protection* : *Lock-out protection wins* (défaut : rien ne bouge à une porte ouverte) ou
     *Rain protection limited* (descend, mais pas plus bas que *Not further down than*, défaut 20 %).
   - *Rain protection position* (page *Positions*) : position cible, défaut 0 % = fermé.
   - *Back after the rain* : *Previous position* (défaut) ou *Target state*.
   - *Wait after the rain* (groupe *Expert*) : durée pendant laquelle le capteur doit signaler « sec » avant que
     la pluie soit considérée comme terminée (défaut 15 min). Si vous ouvrez la fenêtre ensuite, une nouvelle
     pluie compte comme début de pluie et le volet se ferme. Si votre capteur signale brièvement « sec »
     pendant les pauses de pluie, augmentez la valeur.
4. **Save**.

## 5. Radar de pluie du DWD au lieu d'un capteur de pluie

Sans capteur de pluie, vous pouvez utiliser le radar de pluie du service météorologique allemand (DWD,
uniquement pour l'Allemagne) :

1. Installer l'intégration [DWD Precipitation](https://github.com/steigerbalett/ha-dwd-precipitation) et
   ajouter votre lieu.
2. Y créer une **alerte pluie**, p. ex. « Fenêtres ». Le délai pour « bientôt » se règle là-bas.
3. Dans ASC, global, page *Sensors* : choisir l'entité *… Rain warning status* comme *Rain sensor*.
4. Page *Rain, wind and frost* : pour agir dès « pluie bientôt », activer *Already at "rain soon"* (vue expert)
   pour la protection gouttes d'eau (*Waterdrop protection*) et/ou la protection pluie.
5. **Save**.

## 6. Protection anti-blocage à la porte-fenêtre

1. Sur le volet, page *Window contacts* : saisir le **contact de porte**.
2. Choisir *Lock-out protection* : *Soft* (ne ferme pas tant que la porte est ouverte) ou *Hard* (bloque en
   plus l'actionneur, avec une entité sous *Hardware lock*).
3. **Save**.

La protection pluie ne descend à porte ouverte que si vous l'autorisez sous *With lock-out protection* (voir
[4](#4-protection-pluie--fermer-le-volet-quand-il-pleut-et-que-la-fenêtre-est-ouverte)). Les protections
gouttes d'eau et vent agissent aussi à porte ouverte, sauf avec la protection anti-blocage *Hard*.

## 7. Configurer l'ombrage

1. Global, page *Sensors* : choisir les **capteurs de luminosité** (*Brightness sensors*) et la **température
   extérieure** (*Outdoor temperature*).
2. Sur le volet (ou dans le profil), page *Shading* : régler *Shading* sur *Always*, *Only when someone is at
   home* ou *Only when nobody is at home*, et saisir l'**orientation de la fenêtre** (*Window direction*).
3. Vérifier les seuils (luminosité, température, hauteur du soleil). La vue d'ensemble montre dans la colonne
   *Shading info* si le soleil donne sur la fenêtre et quelle luminosité s'applique.
4. **Save**.

Plus de détails dans la recette [South side](../en/setup.md#south-side-shading-in-sun-and-heat) (en anglais).

## 8. Savoir pourquoi un volet bouge (ou non)

1. Page *AutoShuttersControl*, onglet *Overview*.
2. Le plus rapide : le **?** à côté du nom du volet. Il montre toutes les fonctions qui veulent quelque chose en
   ce moment (priorité la plus haute d'abord), celle qui décide et ce qui retient le volet.
3. Dans la tuile ou la ligne du volet :
   - *Target* : où ASC veut le volet, avec la raison en dessous.
   - *Not driven because* : pourquoi il n'y est pas (p. ex. manuel, pause, protection anti-blocage).
   - *Last drive* : raison et heure du dernier mouvement.
4. Le journal de bord (logbook) de Home Assistant liste chaque mouvement avec sa raison.
5. Pour essayer sans faire bouger les volets : activer l'interrupteur *Simulation*.

Plus d'informations (en anglais) : [Why does the cover (not) move?](../en/usage.md#6-why-does-the-cover-not-move)
et [When something does not work](../en/setup.md#12-when-something-does-not-work).

## 9. Journal de débogage : suivre une erreur

Le journal de débogage (*Debug log*) note pourquoi ASC bouge ou ne bouge pas un volet : valeurs des capteurs,
protections pluie, vent et gel avec leurs délais, changements de fenêtre, décisions et commandes.

1. *Paramètres → Appareils et services → AutoShuttersControl → Configurer*, page *Overview*.
2. Activer *Debug log* et **Submit**. Dans les versions bêta, il est déjà actif ; dans les versions finales,
   il est désactivé.
3. Quand l'erreur se reproduit : *Paramètres → Système → Journaux* (entrées de
   `custom_components.autoshutterscontrol`) ou, sur la page de l'intégration, les trois points →
   **Télécharger les diagnostics**. Les 1000 dernières lignes figurent sous `debug_log`.
4. Joindre le fichier à un [ticket](https://github.com/steigerbalett/ha-autoshutterscontrol/issues).
5. Désactiver ensuite le journal de débogage.

## 10. Intimité TV : personne ne voit l'écran depuis l'extérieur

1. Sur le volet, page *Special functions*, groupe *TV privacy* : saisir les *TV entities*, p. ex. le
   lecteur multimédia d'Android TV ou un capteur de puissance de la prise du téléviseur.
2. En option, régler la *TV position* (vide = *Privacy position (evening)*).
3. **Save**.

Quand un téléviseur est allumé et qu'il fait sombre (luminosité égale ou inférieure à *TV privacy below
brightness*, 1000 lx par défaut), le volet descend à la position TV. Quand le téléviseur est éteint, il
revient, mais seulement si la fonction TV l'avait fermé. Pour qu'il reste en bas : désactiver *Go back up after
TV privacy*. La fermeture du soir se fait normalement ; un volet déjà plus bas reste en place. Avec un capteur de
puissance, le téléviseur compte comme allumé à partir de *TV on from power* (20 W par défaut). Le téléviseur
doit être allumé depuis au moins une minute avant que le volet descende. Tant qu'il est *indisponible*, son dernier
état connu compte, 10 minutes au plus, aussi juste après un redémarrage de Home Assistant.

## 11. Urgence / fumée / alarme et panique

Global, page *Special functions*, groupe *Emergency / smoke / alarm and panic* :

1. *Smoke input* : vos détecteurs de fumée, ou l'entité d'alarme incendie d'une autre intégration (p. ex.
   AlarmMesh). Si l'un d'eux reste actif pendant *Smoke alarm after* (3 min par défaut), tous les volets
   s'ouvrent (*Emergency position*, page *Positions*) et les stores bannes rentrent. Si l'alarme se tait
   avant, rien ne se passe. *Emergency / alarm input* : la même chose immédiatement (ou après *Emergency /
   alarm after*), p. ex. un booléen d'entrée.
2. *Panic input* : p. ex. un bouton panique (bouton, bouton d'entrée ou entité événement) ou un interrupteur.
   Tous les volets se ferment aussitôt. Une porte ouverte avec protection anti-blocage reste ouverte, pour que
   personne ne soit enfermé dehors.
3. **Save**.

Les deux restent actifs jusqu'aux boutons *Reset emergency* ou *Reset panic* de l'appareil central
(désactivable avec *… stays until reset*). Les volets retournent ensuite à leur cible.

Astuce : l'alarme incendie fonctionne aussi avec un système d'alarme. Saisissez sous *Emergency / alarm input* sa
centrale d'alarme (elle compte quand elle est *déclenchée*) ou un interrupteur qu'une automatisation du système
d'alarme active : tous les volets s'ouvrent, p. ex. pour que les voisins ou les pompiers voient à l'intérieur. Pour une
alarme qui doit plutôt tout fermer, utilisez l'entrée panique.

## 12. Lumière de réveil : le volet s'ouvre avant le réveil du téléphone

1. Dans l'application Home Assistant du téléphone, activer le capteur *Next alarm* (application → Paramètres →
   Application compagnon → Gérer les capteurs).
2. Sur le volet de la chambre, page *Special functions*, groupe *Wake-up light* : saisir ce capteur sous
   *Alarm clock* (ou une entrée date/heure).
3. En option *Open before the alarm* (15 min par défaut), *Steps* (3 par défaut) et *Wake-up position* (vide =
   entièrement ouvert).
4. **Save**.

Le volet s'ouvre alors par paliers jusqu'au réveil, même si les occupants dorment encore et pendant les heures
calmes. Ensuite il reste ouvert jusqu'au mouvement du matin (3 heures au plus). Avec l'interrupteur *Morning drive*
désactivé (p. ex. en vacances), rien ne se passe. Dernière raison *Wake-up light*.

## 13. Alertes tempête et grêle du service météo

1. Installer une intégration d'alertes, p. ex. **Deutscher Wetterdienst (DWD) Weather Warnings** ou
   **Meteoalarm**.
2. Global, page *Protection*, groupe *Weather warnings* :
   - *Storm warning* : p. ex. le capteur du niveau d'alerte actuel du DWD. À partir de *Warning from level*
     (2 par défaut), chaque volet avec protection contre le vent va à sa position vent avant la première rafale.
   - *Hail warning* : un capteur binaire actif en cas de grêle (p. ex. un capteur binaire template sur les
     alertes du DWD). Chaque volet avec *Hail protection* (actif par défaut) se ferme à la *Hail position* (page
     *Positions*, vide = fermé), les stores bannes rentrent.
3. **Save**.

Quand l'alerte se termine, les volets retournent à leur cible.

## 14. Commander les volets à la voix (Assist, Alexa, Google)

ASC n'a besoin de rien de particulier : Home Assistant peut commander chaque volet à la voix. ASC crée en plus le
groupe *All covers* et un groupe par profil portant le nom du profil (p. ex. « Côté sud »).

1. *Paramètres → Assistants vocaux → Exposer* : exposer les groupes et les volets à Assist (ou Alexa ou Google).
2. Puis p. ex. « Ferme tous les volets » ou « Ouvre Côté sud à 50 pour cent ».

Un mouvement à la voix compte comme un mouvement manuel : l'automatisation attend ensuite (forçage manuel).

## 15. Messages sur le téléphone avec boutons

1. *Outils de développement → Actions* : chercher `notify.mobile_app` et noter le nom de votre téléphone, p. ex.
   `notify.mobile_app_pixel_8`.
2. Global, page *Extra conditions and actions*, groupe *Notifications* : le saisir sous *Notify services*
   (plusieurs séparés par des virgules).
3. Choisir ce qui doit arriver : pluie à une fenêtre ouverte, volet bloqué, urgence et panique, alerte tempête et
   grêle.
4. **Save**.

Le message a des boutons, p. ex. *Close* en cas de pluie, *Drive again* ou *Automatic off* quand un volet est
bloqué, et *Reset emergency*. Sans téléphone : activer *Also as a notification in Home Assistant*. Un bouton
ne fonctionne que tant que son message est actuel : une fois la cause terminée (ou après un redémarrage de Home
Assistant), ASC l'ignore.

## 16. Vacances : simuler une présence

1. Sur le volet (ou le profil ou en global), page *Special functions*, groupe *Presence simulation* : activer
   *Presence simulation on holiday*, en option *Simulated drives per day* (2 par défaut).
2. **Save**.
3. En vacances, activer l'interrupteur *Holiday* de l'appareil central (p. ex. par une automatisation depuis le
   calendrier).

Le volet descend alors de temps en temps à moitié dans la journée puis remonte, chaque jour différemment. Les
mouvements du matin et du soir sont en plus décalés de quelques minutes au hasard (*Holiday: shift the times up
to*).

## 17. Suivre les mouvements et l'entretien

1. Sur le volet (ou en global), page *Drive behaviour*, groupe *Maintenance* : régler *Service after drives*, p. ex. 5000.
2. **Save**.

Le capteur *Drives* montre combien de fois ASC a fait bouger le volet (aujourd'hui, au total, durée de marche
du moteur). Quand un entretien est dû, *Service due* s'active et un message arrive. Après l'entretien, appuyer
sur le bouton *Service done*.

## 18. Page de l'intégration lente : moins d'entités

Par défaut, ASC ne crée pas les réglages comme entités : la page de l'intégration reste rapide, même avec beaucoup
de volets. Tout se règle dans la boîte de dialogue et sur la page de vue d'ensemble.

S'il vous faut un réglage comme entité (p. ex. une position dans une automatisation ou un tableau de bord) :

1. *Settings → Devices & services → AutoShuttersControl → Configure*, page *Overview*.
2. Activer **Settings as entities** et **Submit**. ASC se recharge et crée environ 240 entités par volet et un
   sous-appareil par page de réglages.

Avec beaucoup de volets, la page de l'intégration devient alors longue et lente. La désactiver supprime tout.
