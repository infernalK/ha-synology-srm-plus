# Historique des versions

[English](CHANGELOG.md) · **Français**

## Non publié

- Corrigé : les capteurs VPN *Clients <protocole>* affichaient le nombre maximum de connexions simultanées réglé dans SRM, et non les clients connectés. Ils s'appellent désormais *Connexions max <protocole>* (les identifiants d'entités déjà créés ne changent pas), et l'attribut `clients` des capteurs binaires *Serveur VPN <protocole> activé* devient `max_connections`. Les utilisateurs connectés sont comptés par le capteur *Connexions VPN*.
- Installation : le formulaire et la documentation précisent que le compte ne doit pas utiliser l'authentification à deux facteurs.
- Installation : après un échec, le formulaire garde la saisie (sauf le mot de passe) au lieu de revenir à `admin`.

## 0.9.1

- Corrigé : l'intégration pouvait cesser définitivement de lire le routeur, sans aucune erreur, quand le routeur redémarrait ou qu'un câble était débranché pendant une requête (capteurs et présence figés jusqu'à un rechargement). Chaque requête abandonne maintenant au bout de 30 secondes, les entités passent en indisponible tant que le routeur ne répond pas, et la lecture reprend d'elle-même.
- Une session que le routeur ne connaît plus (erreur 119) provoque maintenant une reconnexion.

## 0.9.0

- Firmware (issue #2) : une entité *Mise à jour SRM* s'active quand le routeur annonce une version de SRM plus récente. Elle fait la même vérification en lecture seule que la page de mise à jour de SRM, toutes les 6 heures ; rien n'est téléchargé ni installé, et il n'y a pas de bouton d'installation. Testée sur un routeur à jour uniquement : la réponse en cas de mise à jour disponible a été lue dans le code de l'interface SRM.

## 0.8.0

- Carte routeur : `hidden_sections` masque des blocs entiers (jauges, charge, trafic, trafic par réseau Wi-Fi, bandes Wi-Fi, points d'accès, réseau, ports, stockage), aussi depuis l'éditeur visuel (issue #2). Les entités ne sont pas touchées.

## 0.7.0

- Serveur VPN Plus (issue #1) : un capteur *Connexions VPN* (nombre d'utilisateurs connectés, sessions en attribut, hors historique), un capteur binaire *Serveur VPN <protocole> activé* et un capteur *Clients <protocole>* par protocole (SSL VPN, OpenVPN, L2TP/IPsec, PPTP, SSTP). Lus seulement si le routeur propose les APIs ; les champs qui ressemblent à des secrets sont retirés des sessions.

## 0.6.2

- Carte clients : `groups: [5G]` couvre maintenant aussi `5G-1` et `5G-2` sur les modèles tri-bande (avant, aucun client n'apparaissait). Les noms exacts comme `5G-2` ciblent toujours une seule radio.

## 0.6.1

- Correction des fichiers de traduction de la réparation de certificat pour que la validation de Home Assistant (hassfest) passe ; rien d'autre ne change. C'est la version à installer : la 0.6.0 a été étiquetée mais jamais proposée.

## 0.6.0

- Pare-feu et DHCP : nouveaux capteurs pour les règles du pare-feu (un compteur, avec la table des règles et la politique par défaut en attributs), les baux DHCP et les réservations DHCP, et un pourcentage d'utilisation du pool par réseau DHCP dont le serveur est actif. Les trois listes nomment des appareils et des adresses : elles sont **désactivées par défaut** et exclues de l'historique, activez-les dans les paramètres de l'entité quand vous en avez besoin. Elles sont lues toutes les cinq minutes, et seulement si le routeur propose les API.
- Événements : une entité *Nouveau client* se déclenche quand un appareil rejoint le réseau pour la première fois (nom, adresse, connexion, et si son adresse MAC est privée), et une entité *Changements du routeur* quand les règles ou la politique par défaut du pare-feu changent. Le dernier état est mémorisé : un changement fait pendant que Home Assistant était éteint est signalé à son retour ; ce qui existe déjà au premier démarrage n'est jamais signalé.
- Réparations (avertissements, en lecture seule) : blocage automatique désactivé, et pare-feu dont la politique par défaut laisse Internet entrer dans votre réseau local. Joindre l'interface de SRM depuis Internet n'est pas signalé ici : l'alerte sur l'interface d'administration le couvre déjà et certains le font volontairement. Une réparation reste tant que le réglage est inconnu et disparaît quand il est sûr ; vous pouvez l'ignorer.
- Certificat du routeur : le certificat propre à SRM ne peut pas être vérifié, les connexions restent donc non contrôlées comme avant, mais l'empreinte vue à l'ajout du routeur (ou au premier démarrage pour les routeurs existants) est désormais mémorisée, et une réparation vous prévient si elle change, avec un bouton pour faire confiance au nouveau. Rien ne cesse jamais de fonctionner pour cette raison.
- Les nouveaux routeurs sont nommés d'après leur modèle (par exemple *RT2600ac*) plutôt que leur adresse IP : les entités s'appellent « RT2600ac Port LAN 1 ». Les routeurs déjà installés gardent leur nom et leurs identifiants d'entité. Trois autres capteurs de liste démarrent désactivés sur les nouvelles installations : la liste de blocage Wi-Fi, les filtres MAC personnalisés et les appareils bloqués (la carte Contrôle d'accès masque ces tuiles tant qu'ils ne sont pas activés) ; les entités déjà créées ne sont pas touchées.
- Maintenance : `sensor.py` est découpé en un module par thème (aucun changement de comportement : chaque entité garde la même valeur, les mêmes attributs et les mêmes valeurs par défaut), et une suite pytest installe maintenant l'intégration dans un vrai Home Assistant, en CI.

## 0.5.30

- Confidentialité : les listes et attributs personnels ne vont plus dans la base d'historique de Home Assistant : sites signalés par Safe Access, profils de filtre MAC, BSSID et SSID, noms DDNS du routeur (ils restent lisibles en état live, les cartes ne changent pas). Les trackers n'enregistrent plus que l'endroit où était le client (connexion, bande, nœud du routeur) ; nom Wi-Fi, signal, débits et drapeau contrôle parental restent en live uniquement. Les valeurs déjà enregistrées par les versions précédentes restent jusqu'à la purge de l'historique par Home Assistant.
- Un nouveau test (`tests/test_privacy.py`, lancé en CI) échoue si une liste ou un attribut personnel est ajouté sans être exclu de l'historique.

## 0.5.29

- Déconnexion : le routeur répond au logout sans champ « data », ce que la bibliothèque signalait comme une erreur ; c'est maintenant traité comme le succès qu'il est (rien ne change pour la session, le journal de debug est juste plus propre).

## 0.5.28

- L'intégration ferme maintenant sa session sur le routeur (`SYNO.API.Auth` Logout) au rechargement, à la suppression ou à l'arrêt de Home Assistant, ainsi qu'après le test de connexion du formulaire. Avant, chaque rechargement ou redémarrage laissait une session ouverte sur le routeur (35 relevées chez un testeur).
- Carte Menaces : les connexions admin plus anciennes que la durée de session (12 h) sont grisées et marquées « expirée », et la nouvelle option `hide_expired_sessions` (éditeur visuel aussi) les masque.

## 0.5.27

- La carte Routeur affiche maintenant le CPU et la mémoire de chaque satellite dans les tuiles des points d'accès Wi-Fi (les capteurs existaient depuis la 0.5.24 mais n'étaient pas sur la carte).

## 0.5.26

- Documentation : les captures d'écran du README utilisent des URL complètes, pour s'afficher dans la Marketplace de Home Assistant (elle ne résout pas les chemins d'images relatifs).

## 0.5.25

- Le capteur des sessions d'administration s'appelle maintenant « Historique des connexions d'administration » : SRM ne renvoie qu'un historique de connexions (sans état ouvert ou fermé), jamais les sessions réellement ouvertes. Les enregistrements datés de 1970 (non renseignés) sont ignorés, ce qui évite aussi l'alerte « session d'administration depuis Internet » à cause d'eux. L'identifiant de l'entité ne change pas.
- La carte Protection contre les menaces a une option `show_admin_sessions` (aussi dans l'éditeur visuel) pour masquer la liste des connexions d'administration ; la tuile du nombre reste.
- L'utilisation du CPU et de la mémoire (%) est aussi affichée pour chaque satellite d'un mesh (« Utilisation CPU (nœud N) », « Utilisation mémoire (nœud N) ») ; le routeur principal garde ses capteurs. Le swap n'est fourni que pour le routeur principal.
- La carte Routeur a une option `show_unlinked_ports` (aussi dans l'éditeur visuel) : `false` masque les ports Ethernet sans lien, pratique pour les satellites peu câblés.
- Les capteurs des réseaux Wi-Fi ont un attribut `by_band` (clients et débits par bande), et la carte Routeur a une option `networks_by_band` (aussi dans l'éditeur visuel) pour afficher une tuile par réseau Wi-Fi et par bande, par exemple « IOT · 2.4G » et « IOT · 5G ».
- Corrigé : la carte Routeur n'affiche plus une carte vide par suivi de client depuis que les suivis ont leur propre appareil en 0.5.24.
- Nouvelle carte `synology-srm-trackers-card` : liste les clients suivis comme device trackers (nom, IP, MAC, en ligne ou non), en ligne d'abord. `show_offline: false` masque les clients hors ligne.

## 0.5.24

- Home Assistant 2026.11 et suivants : chaque suivi de client a maintenant son propre appareil (identifié par l'adresse MAC du client et nommé d'après lui), ce qui supprime l'avertissement indiquant que les suivis d'appareils sans informations d'appareil cesseront de fonctionner en 2028.11. Les versions plus anciennes de Home Assistant restent comme avant.
- Un suivi que vous arrêtez est supprimé avec son appareil quand plus rien d'autre ne l'utilise, et l'identifiant unique ne gêne plus le nettoyage des suivis sur la 2026.11.
- L'appareil d'un client peut être supprimé depuis l'interface ; celui du routeur ne le peut pas.

## 0.5.23

- Nouvelle action `synology_srm_plus.check_parallel` (Outils de développement > Actions) : un test en lecture seule, d'une dizaine de secondes, qui pose trois questions différentes au routeur en même temps, avec et sans le correctif de la 0.5.21, et compte les réponses qui appartiennent à une autre question. Sur un RT2600ac, la bibliothèque seule renvoyait environ une réponse sur dix qui était celle d'un autre appel ; avec le correctif, aucune. Collez son résultat quand vous demandez de l'aide.

## 0.5.22

- Réseaux Wi-Fi : de nouveaux capteurs par réseau Wi-Fi (le profil SRM, par exemple *IOT*) : nombre de clients (avec les bandes et SSID utilisés) et trafic de téléchargement / d'envoi.
- Carte routeur : le trafic des clients est affiché en deux sections, par connexion (Total, Filaire, bandes Wi-Fi) et par réseau Wi-Fi. Nouvelle option `traffic_by` (`both` par défaut, `bands` ou `networks`).
- Carte clients : deux rangées de filtres qui se combinent, par connexion (bande, filaire, hors ligne) et par réseau Wi-Fi, avec des compteurs qui suivent l'autre filtre. Nouvelle option `filter_by` (`both` par défaut, `connection` ou `network`). La recherche trouve aussi le nom du réseau.
- Éditeurs visuels pour les cinq cartes (titre, routeur, et les options de chaque carte).
- Adresse externe : seule une adresse valide de la bonne famille est affichée. `0:0:0:0:0:0:0:0`, une adresse MAC, une adresse locale de lien ou une IPv6 non globale donnent désormais *inconnu* au lieu d'une valeur fausse.
- Corrigé dans la carte clients : clients listés deux fois et pastille « Wi-Fi undefined » quand les capteurs par réseau étaient présents.

## 0.5.21

- Correction des réponses mélangées du routeur : la bibliothèque `synology-srm` partage un seul dictionnaire de paramètres entre tous les appels, donc des appels faits en même temps s'envoyaient mutuellement leur API, leur méthode et leur version et recevaient la mauvaise réponse (par exemple l'IP externe qui recevait l'enregistrement DDNS, ou les statistiques de menaces qui recevaient les réglages du capteur). Chaque appel a maintenant ses propres paramètres. C'était surtout visible sur les routeurs à plusieurs nœuds.
- Statistiques de menaces : si une réponse n'a pas ses données, l'appel est refait seul, puis avec les autres versions d'API que le routeur liste ; ce qui a été essayé est signalé une fois dans le journal et dans les diagnostics.
- IP externe : la réponse est aussi lue quand le routeur enveloppe la liste dans `{records: [...]}`, et l'adresse de la connexion WAN est utilisée quand le service d'IP externe n'en donne pas.
- Carte routeur : les ports sont regroupés par routeur, avec le nom du routeur en sous-titre quand il y en a plusieurs. Une petite ligne en bas indique la version des cartes et le nombre de nœuds et de ports reçus.
- Nouvelle action `synology_srm_plus.debug_report` : un court rapport texte (versions, routeurs, ports, adresse externe, statistiques de menaces, stockage, entités sans valeur), sans noms, adresses ni adresses MAC, à coller quand vous demandez de l'aide. Le même rapport, les versions d'API et l'état des entités principales figurent dans le fichier de diagnostics ; les adresses et les identifiants d'entité n'y sont pas indiqués.

## 0.5.20

- Carte routeur : correction d'une carte *Routeur* vide en trop affichée au-dessus de la vraie (introduite en 0.5.17). Elle venait des suivis de présence, qui n'appartiennent à aucun appareil routeur et sont maintenant ignorés.

## 0.5.20

- Cartes : elles sont maintenant chargées par un petit chargeur auto-réparateur (comme dans l'intégration Skolengo). Sous Firefox, les cartes pouvaient rester sur « Erreur de configuration » jusqu'à un rafraîchissement manuel ; le chargeur réimporte les cartes, recommence si les éléments manquent encore et demande à Lovelace de reconstruire les cartes restées en erreur. La ressource Lovelace existante est migrée automatiquement.

## 0.5.19

- Carte routeur : avec plusieurs nœuds de routeur (mesh), les ports du routeur principal ne sont plus mélangés à ceux des autres ; chaque autre nœud affiche ses propres ports dans sa tuile. Les tuiles sans valeur (par exemple l'IP externe d'un routeur secondaire) sont masquées.

## 0.5.18

- Carte clients : l'icône de câble des clients filaires est maintenant colorée comme les barres de signal Wi-Fi (vert à partir de 1 Gbit/s, jaune à 100 Mbit/s, rouge en dessous).

## 0.5.17

- Safe Access : le profil d'un réseau, que SRM nomme `$lbr0$`, `$lbr2$`…, prend maintenant le nom de ce réseau (par exemple *Primary Network*), lu dans les réseaux locaux du routeur. Les identifiants d'entité ne changent pas.
- Carte routeur : avec plusieurs routeurs, elle affiche maintenant une carte par routeur (elle mélangeait leurs ports, leur stockage et leurs adresses, et pouvait choisir un routeur secondaire sans IP externe). Un routeur sans stockage n'affiche plus 0 %.
- IP externe : si aucune entrée `WAN` ne porte d'adresse, n'importe quelle entrée qui en a une est utilisée.

## 0.5.16

- Clients filaires : la liste du trafic en direct du routeur est vide au premier appel après une pause (elle ne se remplit que pendant qu'on la demande), donc une réponse vide est maintenant redemandée au bout de deux secondes.

## 0.5.15

- Les clients filaires ont maintenant un débit de téléchargement / d'envoi (il valait toujours 0) : SRM n'en donne aucun dans la liste des appareils, il est donc lu dans le trafic en direct du routeur, qui ne liste que les appareils ayant échangé des données pendant la dernière seconde.

## 0.5.14

- Service *Explorer les API* (filtre `Traffic`) : écrit aussi dans le journal le trafic en direct de chaque client, par nom.

## 0.5.13

- Service *Explorer les API* : avec le filtre `Traffic`, il essaie aussi des appels de trafic par appareil avec des paramètres, pour trouver où lire le débit des clients filaires (toujours à 0 jusque-là).

## 0.5.12

- Après la première installation, une notification vous invite à recharger la page sans cache pour que les cartes du tableau de bord apparaissent (aussi documenté dans le README).

## 0.5.11

- Documentation : la section d'installation commence maintenant par la recherche de *Synology SRM Plus* dans HACS, l'intégration étant désormais dans le catalogue par défaut.

## 0.5.10

- Les réglages de connexion (hôte, compte, mot de passe, port, HTTPS) peuvent maintenant être modifiés avec *Reconfigurer* sur l'intégration, sans la supprimer et la rajouter. Les entités et l'historique sont conservés. Laissez le mot de passe vide pour garder l'actuel.

## 0.5.9

- Carte *Routeur* : nouvelle section *Points d'accès Wi-Fi* pour les autres nœuds du routeur (un répéteur comme le MR2200ac) : état, modèle, firmware, durée de fonctionnement, appareils connectés et débit. Les tuiles du routeur principal utilisent maintenant toujours le nœud 0, quel que soit l'ordre des entités.

## 0.5.8

- Carte *Contrôle d'accès* : nouvelle option `show_blocked_ips: false` qui masque la liste des adresses IP bloquées et ne garde que leur nombre (utile quand le routeur en bloque des dizaines de milliers). La liste reste affichée par défaut.

## 0.5.7

- Nouvelle option **Utiliser Safe Access** (*Configurer* sur l'intégration, activée par défaut). Désactivée, les appels Safe Access ne sont plus faits et les entités Safe Access sont supprimées, pour les routeurs qui n'utilisent pas le contrôle parental.

## 0.5.6

- Confidentialité : le compte, le mot de passe et l'identifiant de session (envoyés par SRM en paramètres d'URL) sont effacés des messages d'erreur et des journaux de débogage de `urllib3` ; une connexion échouée n'écrit plus de trace dans le journal.
- Le fichier de diagnostics masque maintenant les adresses IP, les adresses MAC (aussi comme clés de dictionnaire), les noms, les SSID et les secrets partout, et plus seulement sous quelques clés ; le journal de l'exploration masque aussi les noms de compte, d'utilisateur, d'hôte et de SSID.

## 0.5.5

- Un appel qui échoue pendant que d'autres tournent est refait une fois, seul, avant d'être signalé (le routeur peut répondre à une requête chargée par une réponse incomplète).
- Le routeur est interrogé sur quelques fils d'exécution : l'installation et les mises à jour sont bien plus rapides (le premier relevé prenait environ une minute, ce qui retardait le démarrage de Home Assistant).
- Nouvelle carte *Contrôle d'accès* (IP bloquées avec les réglages du blocage automatique, liste de blocage Wi-Fi, filtres MAC personnalisés, appareils bloqués), séparée de la carte *Protection contre les menaces*.
- Les capteurs de filtrage MAC Wi-Fi portent maintenant les noms que SRM leur donne : *Liste de blocage système Wi-Fi* (valable pour tous les SSID et prioritaire sur les filtres personnalisés ; elle contient aussi les appareils bloqués par la prévention des tempêtes de diffusion, dont les réglages sont des attributs) et *Filtres MAC personnalisés*.
- *Adresses IP bloquées* : les réglages du blocage automatique (activé, tentatives échouées, fenêtre, expiration) et les adresses bloquées sont maintenant des attributs du capteur.

## 0.5.4

- Filtrage MAC (lecture seule) : nombre de profils de filtre, appareils de la liste de filtrage, utilisation d'un filtre par chaque réseau Wi-Fi, et appareils que le routeur bloque. Affiché dans la carte de protection contre les menaces.
- Les réglages des réseaux Wi-Fi sont réduits à des champs sans risque avant d'être stockés (les données brutes contiennent les mots de passe Wi-Fi).

## 0.5.3

- Cartes : les débits et les durées Safe Access sont maintenant lus dans l'unité où Home Assistant les affiche (Mbit/s, heures). Avant, le débit du routeur, les tuiles de trafic des clients et le total Safe Access pouvaient être beaucoup trop petits.
- Safe Access : un appareil appartient à un seul profil.

## 0.5.2

- Safe Access : les appareils de chaque profil (état en ligne, IP, temps sur internet) en attribut et dans la carte (cliquez sur un profil pour le déplier) ; chaque client indique son profil Safe Access.

## 0.5.1

- L'utilisation du disque USB et les IP bloquées fonctionnent maintenant : certaines API de DSM se trouvent derrière un autre point d'accès que `entry.cgi`, lu dans la liste des API du routeur.
- Un appel d'API qui échoue est écrit une fois comme avertissement, puis au niveau débogage.

## 0.5.0

- Vrai débit du routeur, débit par bande, appareils connectés et état du routeur (depuis les API des nœuds mesh).
- Ports Ethernet : état du lien et vitesse (WAN et chaque port LAN).
- Utilisation du disque USB (%, utilisé, total).
- Sécurité : menaces détectées (24 h / 7 jours), nouveaux appareils, sessions d'administration, IP bloquées, redirections de ports, protection contre les menaces, et alertes quand l'interface d'administration est joignable depuis Internet ou qu'une session d'administration vient de l'extérieur.
- Safe Access (contrôle parental) : par profil, temps sur internet, état, « bloqué en ce moment » et filtres actifs.
- Les capteurs de canal Wi-Fi portent maintenant la largeur de canal, la puissance d'émission et le mode.
- Clients hors ligne avec leur dernière connexion (conservée entre les redémarrages).
- Nouvelles cartes de tableau de bord *Protection contre les menaces* et *Safe Access* (deux cartes séparées) ; les cartes routeur et clients affichent les nouvelles données ; les clients peuvent être triés par IP et par dernière connexion.
- `explore_api` masque maintenant les secrets, les adresses MAC et les IP publiques dans le journal.
- Suivi de présence : choisissez quels clients reçoivent une entité de présence ; les autres sont supprimés (pas d'entités fantômes).
- Icône de marque, README en anglais et en français, workflow de validation (hassfest + HACS), licence MIT.

## 0.4.x

- Détails des clients en attributs des capteurs de connexion, entités de présence facultatives par client, cartes de tableau de bord routeur et clients chargées comme ressource Lovelace.
- Service `explore_api`, téléchargement des diagnostics.

## 0.1 – 0.3

- Premières versions : capteurs CPU, mémoire, réseau, Wi-Fi, stockage et clients.
