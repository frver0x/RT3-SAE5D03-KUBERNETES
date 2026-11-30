# CONTRAT DE PRESTATION

**CLUSTER KUBERNETES HAUTE DISPONIBILITÉ AVEC KUBEADM**

|  |  |
| --- | --- |
| Référence | **CTR-PRE-2026-001** |
| Client | Kubenstein Inc |
| Prestataire | VARP |
| Documents liés | Devis DEV-2026-001 version 1.1 et cahier des charges CDC v0.2 |
| Date | 30/11/2026 |
| Version | 1.1, remplace la version 1.0 du 30/11/2026 |

Document établi par VARP pour Kubenstein Inc.

## ENTRE LES SOUSSIGNÉS

**VARP**, SAS au capital de 10 000 €, SIRET 999 000 001 00011, RCS Paris 999 000 001, TVA intracom. FR00 999000001, 12 rue des Carpes, 75000 Paris, représentée par Pierre Urtado, en sa qualité de Président, ci-après "le Prestataire",

**Kubenstein Inc**, société de droit américain, établissement en France situé 8 avenue des Conteneurs, 69000 Lyon, représentée par Cyril Lopez, Directeur technique, ci-après "le Client".

Il a été convenu ce qui suit.

## ARTICLE 1 · OBJET

Le Prestataire conçoit, installe et documente pour le Client un cluster Kubernetes installé avec kubeadm, en haute disponibilité, redéployable à tout moment par du code versionné, avec une application de démonstration neuve. Si le Client retient l'option matériel du devis, le Prestataire fournit et installe aussi le matériel de production chez le Client.

## ARTICLE 2 · DOCUMENTS CONTRACTUELS

Le contrat se compose, par ordre de priorité décroissant : des avenants signés, de l'annexe sur les données personnelles si elle est signée (article 13), du présent contrat, du devis DEV-2026-001 version 1.1, du cahier des charges CDC v0.2 et de ses annexes (les annexes prévalent sur le document principal), puis du bon de commande du Client. En cas de contradiction, le document de rang supérieur l'emporte.

## ARTICLE 3 · PÉRIMÈTRE

* Phase de validation : 1 control plane et 1 worker, installés avec kubeadm.
* Cluster haute disponibilité : 3 control planes, 3 workers, etcd intégré.
* Réseau avec Cilium, exposition des services avec MetalLB, stockage distribué avec Rook-Ceph.
* Déploiement continu avec ArgoCD, supervision avec Prometheus et Grafana.
* Sauvegarde et restauration avec Velero, secrets gérés dans Vault.
* Application de démonstration neuve : site web, API et base PostgreSQL. La migration depuis EKS (EX-01 du bon de commande) est retirée du périmètre, à la demande orale du Client du 30/11/2026. La signature du présent contrat confirme ce retrait par écrit.
* Upgrade du cluster vers la version cible fixée au cahier des charges (section 7.6), documentée puis réalisée.

Tous les jalons sont livrés sur les machines virtuelles de la plateforme de recette. La migration d'applications depuis EKS, si le Client la demande, fait l'objet d'un avenant.

## ARTICLE 4 · LIVRABLES

* Dépôt GitHub accessible au Client contenant tout le code, la configuration et les scripts.
* Guide d'installation détaillé et scripts d'installation automatisés (kubeadm).
* Un fichier values.yaml pour chaque composant installé avec Helm.
* Pipelines ArgoCD de déploiement et de mise à jour.
* Documentation de la gestion des secrets avec Vault et de la configuration des control planes.
* Tableau de bord Grafana personnalisé.
* Documentation de l'upgrade, validée par une upgrade réelle.
* Application de démonstration (site web, API, base PostgreSQL) : code, manifestes et tests.

La liste complète des livrables est au cahier des charges (section 13).

## ARTICLE 5 · PLANNING

| Jalon | Livrable | Date |
| --- | --- | --- |
| J1 | Cluster 1 control plane + 1 worker validé | 04/12/2026 |
| J2 | Cluster complet HA 3+3 avec tous les composants | 22/01/2027 |
| J3 | Upgrade de Kubernetes documentée et validée | 27/01/2027 |
| J4 | Démonstration et remise des livrables | 29/01/2027 |

Ces dates supposent que le Client respecte ses obligations de l'article 7. Tout retard de sa part décale le planning d'autant. Une indisponibilité de l'OpenStack de l'IUT, seule plateforme de recette, ou un cas de force majeure (article 1218 du Code civil) décale aussi les dates concernées de la durée de l'interruption. Le Prestataire en informe le Client par écrit dès qu'il le constate.

## ARTICLE 6 · MÉTHODE ET SUIVI

Le projet est conduit en Scrum pendant les 3 sprints et en Kanban pendant la période asynchrone (cahier des charges, section 10.2). Toute action est planifiée dans le board (GitHub Projects) avant d'être commencée. Le Client peut consulter le board à tout moment et vérifier qu'il correspond au travail réel. Une revue lui est proposée à chaque jalon.

## ARTICLE 7 · OBLIGATIONS DU CLIENT

* Désigner un interlocuteur unique disposant d'un pouvoir de décision.
* Valider ou refuser chaque jalon par écrit sous 5 jours ouvrés.
* Confirmer par écrit la version cible de l'upgrade avant le 21/01/2027 (cahier des charges, section 7.6) et permettre le réglage de ses postes de démonstration (section 7.10).
* Si l'option matériel est retenue : donner accès à la salle, avec la fibre et la climatisation en service, et répondre au questionnaire sur la salle avant la commande ferme. Si les lignes électriques de 63 A et de 32 A manquent, l'électricien du Prestataire les pose, sur devis séparé après la visite.

## ARTICLE 8 · RECETTE

À chaque jalon, le Prestataire présente les livrables. Le Client dispose de 5 jours ouvrés pour valider le jalon par écrit, avec ou sans réserves (au J4, par la signature du procès-verbal de recette), ou pour le refuser. Une anomalie bloquante, au sens du cahier des charges (section 14.2), entraîne le refus du jalon : elle est corrigée sans frais avant une nouvelle présentation. Les réserves portent seulement sur des anomalies mineures, corrigées sans frais à la date fixée. Sans réponse écrite dans ce délai, le jalon est considéré comme accepté. Les tests de recette sont ceux du cahier des charges.

## ARTICLE 9 · PRIX ET PAIEMENT

La prestation est un forfait de **22 800 € HT** (27 360 € TTC), soit 38 jours-homme à 600 € HT. Elle est payée à 30 % à la signature, 30 % à la validation de J2 et 40 % au procès-verbal de recette J4 ou, à défaut de réponse du Client, à l'acceptation de J4 prévue à l'article 8. La mise en service sur le matériel, si elle est commandée, est facturée à sa réalisation.

Les factures sont payables à 30 jours date de facture, par virement. Tout retard entraîne des pénalités au taux directeur de la BCE majoré de 10 points (art. L441-10 du Code de commerce) et une indemnité forfaitaire de 40 € pour frais de recouvrement (art. D441-5).

## ARTICLE 10 · OPTION MATÉRIEL

Si le Client retient l'option matériel, il verse 40 % de son montant à la commande ferme. Le Prestataire ne passe aucune commande au fournisseur avant cet encaissement. Le solde est payé après l'installation, à la signature du procès-verbal d'installation.

Les postes mémoire et stockage sont révisables à la commande, dans la même proportion que la variation des devis fournisseurs depuis le relevé de prix du 27/11/2026. Si la révision dépasse 10 % du total du matériel, le Client peut renoncer à l'option sans frais. Les autres postes sont fermes pendant la durée de validité de l'offre, sauf le raccordement électrique, dont le prix est confirmé après la visite de la salle.

Le matériel reste la propriété du Prestataire jusqu'à son paiement complet. Le Client en a la garde dès la livraison et en supporte les risques à partir de ce moment. Les serveurs bénéficient de la garantie constructeur de 3 ans avec intervention sur site le jour ouvré suivant. Les switchs sont garantis en retour atelier, sans intervention sur site : 5 ans pour les 25G, 4 ans pour l'administration. Les autres équipements ont la garantie de leur constructeur.

## ARTICLE 11 · MODIFICATION DU PÉRIMÈTRE

Toute demande hors périmètre fait l'objet d'un avenant écrit, chiffré au taux de 600 € HT par jour, avant d'être réalisée.

## ARTICLE 12 · PROPRIÉTÉ

Le Prestataire cède au Client les droits sur le code, la configuration et la documentation produits pour lui, dès le paiement complet du prix : reproduction, représentation, adaptation et modification, sur tous supports, pour l'exploitation et l'évolution de la plateforme du Client, pour tous pays et pour la durée légale des droits. Jusque-là, le Client peut utiliser les livrables pour la recette.

Le Prestataire garde ses outils, modèles et méthodes antérieurs au contrat. S'ils sont intégrés aux livrables, le Client peut les utiliser et les modifier avec eux, sans frais supplémentaires. Les logiciels libres utilisés restent soumis à leur propre licence.

## ARTICLE 13 · CONFIDENTIALITÉ ET DONNÉES PERSONNELLES

Chaque partie garde confidentielles les informations reçues de l'autre, pendant le contrat et 3 ans après sa fin. Aucun secret (mot de passe, clé, jeton) n'est écrit en clair dans les fichiers du dépôt : les secrets sont stockés dans Vault, sauf ceux de bootstrap décrits au cahier des charges (section 7.9). À la fin du contrat, le Prestataire supprime ses accès, sauf ceux nécessaires au contrat de maintenance, et rend les secrets au Client.

Le dépôt GitHub du projet est public et il est remis au Client. Avec l'accord du Client, il contient aussi le cahier des charges et ses annexes, le devis, le présent contrat, le contrat de maintenance et les documents de réunion. Il ne contient aucun secret en clair, ni aucune autre information confidentielle du Client sans son accord écrit. Ce qui y est publié avec son accord n'est plus couvert par la confidentialité.

Si le Prestataire accède à des données personnelles, il agit comme sous-traitant du Client au sens de l'article 28 du RGPD. Il les traite seulement sur instruction écrite, les garde dans l'Union européenne, en limite l'accès aux personnes tenues à la confidentialité, n'ajoute aucun autre sous-traitant sans accord écrit, signale toute violation sous 48 heures après en avoir eu connaissance, aide le Client à respecter ses obligations (droits des personnes, sécurité, violations) et, au choix du Client, supprime ou rend ces données à la fin du contrat. Avant tout accès, les parties signent une annexe qui fixe les données, les personnes concernées, la finalité, la durée, les mesures de sécurité et les modalités d'audit. La recette se fait avec des données de test, sauf accord écrit des parties.

## ARTICLE 14 · RESPONSABILITÉ

Le Prestataire est tenu d'une obligation de moyens. Sa responsabilité, tous dommages confondus, est limitée au montant HT de la prestation. Pour les seuls dommages causés par le matériel de l'option, ce plafond est remplacé par le montant HT du matériel payé, sans cumul. Elle ne couvre pas les dommages indirects, comme une perte de chiffre d'affaires. Ces limites ne s'appliquent pas en cas de dol, de faute lourde ou de dommage corporel.

## ARTICLE 15 · RÉSILIATION

En cas de manquement grave d'une partie, l'autre peut résilier le contrat 15 jours après une mise en demeure restée sans effet, par lettre recommandée. Les travaux déjà réalisés et le matériel déjà commandé restent dus.

## ARTICLE 16 · DROIT APPLICABLE

Le contrat est soumis au droit français. En cas de litige, et après une tentative de règlement amiable, **le tribunal de commerce de Béziers est seul compétent.**

Fait à ........................, le ..... / ..... / .........., en deux exemplaires.

|  |  |
| --- | --- |
| **Pour Kubenstein Inc**<br>Nom : Cyril Lopez<br>Fonction : Directeur technique<br>"Lu et approuvé" | **Pour** VARP<br>Nom : Pierre Urtado<br>Fonction : Président<br>"Lu et approuvé" |
