# CONTRAT DE MAINTENANCE

**CLUSTER KUBERNETES KUBEADM HA DE KUBENSTEIN INC**

|  |  |
| --- | --- |
| Référence | **CTR-MAI-2026-001** |
| Client | Kubenstein Inc |
| Prestataire | VARP |
| Contrat lié | CTR-PRE-2026-001 |
| Début | À la date fixée par écrit par les parties, au plus tôt à la recette finale (J4, prévue le 29/01/2027) |
| Version | 1.1, remplace la version 1.0 du 30/11/2026 |

Document établi par VARP pour Kubenstein Inc.

## ENTRE LES SOUSSIGNÉS

**VARP**, SAS au capital de 10 000 €, SIRET 999 000 001 00011, RCS Paris 999 000 001, TVA intracom. FR00 999000001, 12 rue des Carpes, 75000 Paris, représentée par Pierre Urtado, en sa qualité de Président, ci-après "le Prestataire",

**Kubenstein Inc**, société de droit américain, établissement en France situé 8 avenue des Conteneurs, 69000 Lyon, représentée par Cyril Lopez, Directeur technique, ci-après "le Client".

## ARTICLE 1 · OBJET

Le Prestataire assure la maintenance du cluster Kubernetes livré au titre du contrat CTR-PRE-2026-001, et du matériel de production s'il a été fourni, pour qu'ils restent disponibles, à jour et sauvegardés.

## ARTICLE 2 · PÉRIMÈTRE

Le cluster (3 control planes et ses workers) et les composants livrés au titre du contrat CTR-PRE-2026-001, dont Cilium, MetalLB, Rook-Ceph, ArgoCD, Prometheus, Grafana, Velero et Vault, ainsi que le matériel fourni par le Prestataire. Les applications du Client ne sont pas couvertes. L'OpenStack de l'IUT sert seulement à la recette : si le Client ne retient pas l'option matériel, ou tant que ce matériel n'est pas en service, les parties fixent par écrit la plateforme d'hébergement avant le début de la maintenance.

## ARTICLE 3 · PRESTATIONS INCLUSES

* Supervision des alertes pendant les heures ouvrées.
* Correctifs du système et des composants une fois par mois, dans une fenêtre annoncée à l'avance.
* Contrôle des sauvegardes Velero, etcd et Vault chaque jour ouvré (durée de garde : cahier des charges, section 7.8), et un test de restauration par trimestre.
* Pour le matériel fourni : déclaration des pannes au constructeur et suivi de l'intervention sous garantie.
* Traitement des incidents selon les délais de l'article 5, compris dans les 2 jours-homme par mois.
* Un rapport mensuel : disponibilité, incidents, mises à jour, état des sauvegardes.
* 2 jours-homme (14 heures) d'intervention par mois, non reportables d'un mois sur l'autre.

## ARTICLE 4 · EXCLUSIONS

* Les montées de version mineures de Kubernetes, chiffrées sur devis (environ 1,5 J/H par version).
* Les nouvelles fonctionnalités et les nouveaux composants.
* Les incidents causés par une modification faite par le Client sans passer par le dépôt Git et ArgoCD.
* Les pièces hors garantie et les pannes dues à l'environnement du Client : climatisation, réseau, et électricité (en amont de l'onduleur s'il est fourni par le Prestataire).

## ARTICLE 5 · NIVEAUX DE SERVICE

Heures ouvrées : du lundi au vendredi, de 9 h à 18 h, hors jours fériés. Le délai court à partir du signalement de l'incident.

| Gravité | Exemple | Prise en charge |
| --- | --- | --- |
| Critique | Cluster ou API Kubernetes indisponible | 1 heure ouvrée |
| Majeure | Service dégradé, Ceph en alerte, serveur en panne, sauvegarde en échec | 4 heures ouvrées |
| Mineure | Gêne sans impact sur la production | Jour ouvré suivant |

Les objectifs de service sont les suivants.

| Indicateur | Valeur |
| --- | --- |
| Disponibilité cible | 99,5 % d'un mois de 30 jours (720 h), soit 3 h 36 d'indisponibilité au plus. Seule l'indisponibilité pendant les heures ouvrées est comptée |
| Perte de données maximale (RPO) | 24 heures. Snapshots etcd toutes les 6 heures |
| Délai de restauration (RTO) | 4 heures ouvrées pour un namespace |

Ne comptent pas dans l'indisponibilité : les fenêtres de maintenance annoncées, les pannes de l'hébergement, du réseau ou de l'électricité du Client (en amont de l'onduleur s'il est fourni par le Prestataire), et les exclusions de l'article 4.

## ARTICLE 6 · FORMULES ET PRIX

Le Client choisit une formule en cochant la case correspondante.

|  | Formule | Durée | Prix HT / mois |
| --- | --- | --- | --- |
| ☐ | **Souple** | Sans engagement. Résiliable chaque mois avec 1 mois de préavis. | 1 200 € |
| ☐ | **Engagement** | 12 mois, reconduits tacitement par période de 12 mois sauf dénonciation 2 mois avant l'échéance. | 990 € |

La formule Engagement fait économiser 2 520 € HT par an. Les interventions au-delà des 2 jours-homme inclus sont facturées en régie, 600 € HT par jour ou 300 € HT la demi-journée, après accord du Client.

## ARTICLE 7 · FACTURATION

La maintenance est facturée chaque mois, en début de mois, payable à 30 jours date de facture, par virement. Tout retard entraîne des pénalités au taux directeur de la BCE majoré de 10 points (art. L441-10 du Code de commerce) et une indemnité forfaitaire de 40 € pour frais de recouvrement (art. D441-5). Les prix peuvent être révisés une fois par an selon l'indice Syntec, avec un préavis de 2 mois.

## ARTICLE 8 · DURÉE ET RÉSILIATION

* Formule Souple : durée indéterminée, résiliable par chaque partie avec 1 mois de préavis.
* Formule Engagement : 12 mois à compter de la date d'effet, fixée par écrit par les parties au plus tôt à la recette finale (J4). En cas de résiliation anticipée par le Client sans manquement grave du Prestataire, les mensualités restantes jusqu'à l'échéance sont dues.
* En cas de manquement grave, résiliation 15 jours après une mise en demeure restée sans effet.

## ARTICLE 9 · OBLIGATIONS DU CLIENT

* Maintenir les accès du Prestataire au cluster, au dépôt GitHub, à la supervision et, le cas échéant, au local technique.
* Faire passer toute modification du cluster par le dépôt Git et ArgoCD.
* Désigner un interlocuteur joignable pendant les heures ouvrées.

## ARTICLE 10 · ACCÈS, CONFIDENTIALITÉ ET DONNÉES PERSONNELLES

Le Prestataire utilise des comptes nominatifs. Les secrets restent dans Vault, sauf les secrets de bootstrap (cahier des charges, section 7.9), et ne sont jamais écrits en clair. Chaque partie garde confidentielles les informations reçues de l'autre, pendant le contrat et 3 ans après sa fin. Ce qui est publié, avec l'accord du Client, dans le dépôt GitHub public du projet n'est pas couvert par cette confidentialité. Pendant le contrat, le Prestataire garde les parts de descellement (unseal) de Vault. À la fin du contrat, il les rend au Client avec les autres secrets, et ses accès sont supprimés.

Si le Prestataire accède à des données personnelles, il agit comme sous-traitant du Client au sens de l'article 28 du RGPD. Il les traite seulement sur instruction écrite, les garde dans l'Union européenne, en limite l'accès aux personnes tenues à la confidentialité, n'ajoute aucun autre sous-traitant sans accord écrit, signale toute violation sous 48 heures après en avoir eu connaissance, aide le Client à respecter ses obligations (droits des personnes, sécurité, violations) et, au choix du Client, supprime ou rend ces données à la fin du contrat. Avant tout accès, les parties signent une annexe qui fixe les données, les personnes concernées, la finalité, la durée, les mesures de sécurité et les modalités d'audit.

## ARTICLE 11 · RESPONSABILITÉ

Le Prestataire est tenu d'une obligation de moyens. Sa responsabilité, tous dommages confondus, est limitée au montant HT facturé sur les 12 mois qui précèdent le dommage ou, pendant la première année, à 12 fois le prix mensuel de la formule choisie, et ne couvre pas les dommages indirects. Ces limites ne s'appliquent pas en cas de dol, de faute lourde ou de dommage corporel.

## ARTICLE 12 · DROIT APPLICABLE

Le contrat est soumis au droit français. En cas de litige, et après une tentative de règlement amiable, **le tribunal de commerce de Béziers est seul compétent.**

Fait à ........................, le ..... / ..... / .........., en deux exemplaires.

|  |  |
| --- | --- |
| **Pour Kubenstein Inc**<br>Nom : Cyril Lopez<br>Fonction : Directeur technique<br>Formule choisie : ☐ Souple  ☐ Engagement<br>"Lu et approuvé" | **Pour** VARP<br>Nom : Pierre Urtado<br>Fonction : Président<br>"Lu et approuvé" |
