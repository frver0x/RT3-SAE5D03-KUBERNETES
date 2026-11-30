# Cahier des charges : projet Koy

**Migration des ressources Kubernetes d'AWS EKS vers une solution hébergée**

| | |
|---|---|
| Projet | Koy (SAE5D03 DevCloud, BUT R&T 3e année, RT3 FISA, IUT Béziers) |
| Émetteur | VARP (Pierre Urtado, Valentin Malot, Alexandre, Romain) |
| Client | Kubenstein Inc (Cyril Lopez, directeur technique) |
| Référence | Bon de commande "00-Bon de Commande.pdf" |
| Annexes | Document "Cahier des charges Koy v0.1 Annexes" (annexes A à J) |
| Dépôt | https://github.com/frver0x/RT3-SAE5D03-KUBERNETES |
| Board | https://github.com/users/frver0x/projects/2 |
| Statut | v0.1, à valider au RDV client du 30/11/2026 |
| Date | 30/11/2026 |

## Suivi des versions

| Version | Date | Rédacteurs | Nature du changement | Validé par |
|---|---|---|---|---|
| 0.1 | 30/11/2026 | Pierre Urtado, Valentin Malot | Première version, prix du matériel relevés le 27/11/2026, versions des composants relevées le 30/11/2026, alignée sur le devis DEV-2026-001 | En attente (RDV du 30/11) |

À chaque version validée, on pose un tag Git `cdc-vX.Y` sur le dépôt. Le document est dans `docs/cahier_des_charges/`. Une demande de changement du client donne une nouvelle version de ce document.

Ce document présente l'essentiel. Le détail est dans les annexes, qui font partie du cahier des charges et gardent les numéros de section de ce document. Par exemple, l'annexe D contient le détail de la section 7.3. En cas de contradiction, les annexes l'emportent (section 19).

## Sommaire

| Sections | Sections | Annexes |
|---|---|---|
| 1. Présentation des parties | 12. Planning et jalons | A. Contexte, contraintes et décisions (sections 1, 2, 4) |
| 2. Contexte et objectifs | 13. Livrables | B. Traçabilité et plan de tests (sections 5, 14) |
| 3. Périmètre | 14. Recette | C. Ajouts priorisés (section 6) |
| 4. Contraintes et décisions | 15. Risques | D. Architecture (section 7) |
| 5. Exigences et traçabilité | 16. Maintenance et niveau de service | E. Dimensionnement et matériel (section 8) |
| 6. Ajouts priorisés (MoSCoW) | 17. Budget | F. Migration EKS (section 9) |
| 7. Architecture cible | 18. Glossaire | G. Organisation, déroulé, livrables (sections 10, 12.2, 13) |
| 8. Dimensionnement et matériel | 19. Validation | H. Registre des risques (section 15) |
| 9. Plan de migration EKS | 20. Sources | I. Glossaire (section 18) |
| 10. Organisation du projet | 21. Questions au client | J. Sources et points non vérifiés (section 20) |
| 11. RACI | | |

# 1. Présentation des parties

## 1.1 VARP

VARP est une startup spécialisée dans l'hébergement Kubernetes souverain. Son logo représente des carpes koï, d'où le nom du projet : Koy.

| Membre | Rôle projet | Lots portés |
|---|---|---|
| Pierre Urtado | Scrum Master | Secrets (Vault), stockage (Rook-Ceph), sauvegarde et PRA (Velero, S3 hors cluster, etcd), devis, pilotage de la migration |
| Valentin Malot | Product Owner, administrateur du dépôt | GitOps (ArgoCD), CI, External Secrets Operator, documentation MkDocs, application de démonstration, overlay de migration |
| Alexandre | Équipe de développement | Infrastructure (IaC OpenTofu sur l'OpenStack de l'IUT : réseau, VM, IP flottantes), cluster kubeadm, haute disponibilité, upgrade de Kubernetes, tests de résilience |
| Romain | Équipe de développement | Réseau (plan d'adressage, Cilium, MetalLB, Gateway API, DNS local `koy.internal`, TLS par l'autorité de certification interne), observabilité (Prometheus, Grafana, alertes) |

## 1.2 Kubenstein Inc

Le bon de commande ne décrit ni la taille du client ni son matériel. Selon les hypothèses de contexte communiquées oralement [Scénario], Kubenstein exploite sur AWS EKS une plateforme de la taille d'Onyxia, le datalab de l'INSEE : services de data science lancés à la demande, stockage S3, authentification centralisée, coffre à secrets. L'instance publique d'Onyxia compte environ 1 000 utilisateurs uniques par mois. Ce chiffre sert de base au dimensionnement (section 8). Détail : annexe A.

# 2. Contexte et objectifs

## 2.1 QQOQCCP

| Question | Réponse |
|---|---|
| Qui ? | Kubenstein Inc (client), ses utilisateurs data, VARP (prestataire) |
| Quoi ? | Sortir les ressources Kubernetes d'AWS EKS pour les installer sur un cluster kubeadm haute disponibilité hébergé, entièrement décrit dans Git |
| Où ? | **Tous les jalons J1 à J4 sont livrés sur VM**, sur l'OpenStack de l'IUT, seule plateforme retenue, sans plateforme de secours (risque R22). VARP y crée et gère tout le réseau du projet (section 7.3). Le scénario prévoit une production sur des serveurs neufs, fournis et installés par VARP chez le client [Scénario] : ce matériel est une proposition chiffrée (section 8), en option, dont la mise en service est hors des jalons et chiffrée après la visite de la salle (section 8.8) |
| Quand ? | Du 30/11/2026 au 29/01/2027, en 4 jalons livrés (J1 à J4) après le cadrage J0 (section 12) |
| Comment ? | kubeadm, Cilium, MetalLB, Rook-Ceph, ArgoCD, Prometheus/Grafana, Velero, Vault. Les composants sont installés par Helm ou par un Operator et déployés par ArgoCD, sauf exceptions justifiées (sections 7.4 et 7.5). Gestion de projet agile |
| Combien ? | Prestation : 40 J/H vendus 600 € HT par jour, soit 24 000 € HT. Matériel de production, en option : environ 455 k€ HT (socle recommandé). Le détail est en section 17 |
| Pourquoi ? | Réduire la dépendance à un cloud propriétaire, maîtriser les coûts et les données, garder une infrastructure qu'on peut redéployer à tout moment |

## 2.2 Situation actuelle

Sur EKS, une partie de la plateforme repose sur des services AWS qui n'existeront plus après la migration. Chacun a un remplaçant : kubeadm pour le plan de contrôle, Cilium, MetalLB et la Gateway API pour le réseau, Rook-Ceph pour EBS, EFS et S3, Vault et External Secrets Operator pour les secrets, `koy.internal` et une autorité interne pour Route 53 et ACM, Prometheus et Grafana pour CloudWatch, Velero pour AWS Backup. Tableau complet : annexe A.

## 2.3 Objectif SMART

| Lettre | Contenu |
|---|---|
| Spécifique | Un cluster kubeadm HA (3 control planes, 3 workers) sur VM qui héberge les charges migrées depuis EKS |
| Mesurable | Les tests de recette TR-01 à TR-18 sont verts (section 14). Ils ne portent que sur des exigences du bon de commande et des ajouts Must |
| Atteignable | Le périmètre est limité aux Must (section 6), et la charge est comparée à la capacité de l'équipe (section 10.6) |
| Réaliste | Technologies imposées par le client et versions épinglées pour Kubernetes 1.37, à confirmer par les tests (section 7.6) |
| Temporel | Cluster 1+1 le 04/12/2026, cluster complet le 22/01/2027, upgrade le 27/01/2027, démonstration le 29/01/2027 |

**Objectif final.** Le 27/01/2027, un cluster kubeadm HA dans la version cible de l'upgrade (section 7.6), sur VM, reconstructible depuis le seul dépôt GitHub (hors secrets de bootstrap, section 7.9), héberge l'application migrée depuis EKS, sans aucun secret en clair, avec une sauvegarde restaurée et testée. Le 29/01/2027, tout cela est démontré au client.


# 3. Périmètre

## 3.1 Inclus

* Tout ce que demande le bon de commande : les exigences EX-01 à EX-40 (section 5), livrées sur VM.
* Les exigences implicites sans lesquelles le bon de commande ne serait pas rempli correctement. Ce sont les ajouts "Must" de la section 6.1.
* La méthode de migration complète : inventaire, correspondance, répétition, bascule, retour arrière.
* Le dimensionnement et le chiffrage du matériel de production, à titre de proposition.

## 3.2 Exclus

* Le matériel de production (commande, livraison, rackage, installation). C'est une option du devis (section 8.7).
* La mise en service de Koy sur ce matériel (redéploiement depuis Git, coupure simulée et recette). Elle est chiffrée après la visite de la salle (section 8.8).
* La migration des données métier réelles de Kubenstein, tant qu'aucun export n'a été fourni (section 9.1).
* Le multi-site et le plan de reprise sur un second datacenter.
* Une plateforme de recette de secours : tout est livré sur l'OpenStack de l'IUT (risque R22).
* Un nom de domaine public et des certificats signés publiquement : les noms restent en local, dans la zone `koy.internal` (section 7.10).
* L'exploitation après le 29/01/2027. Elle fait l'objet d'un abonnement de maintenance, au choix du client (section 16).
* Les GPU. Ils sont chiffrés en option seulement (section 8.7).
* La migration des applications autres que l'application de référence. Elle est chiffrée après l'audit de l'existant EKS (600 € HT), à 300 € HT par application sans données et 900 € HT par application avec données, par avenant signé avant les travaux (devis DEV-2026-001).

## 3.3 Options hors engagement

Elles sont proposées au client, qui décide :

* la fourniture et l'installation du matériel (section 8.7), puis la mise en service de Koy sur ce matériel, chiffrée après la visite de la salle (section 8.8) ;
* l'abonnement de maintenance, par contrat séparé (section 16).


# 4. Contraintes et décisions

## 4.1 Contraintes imposées par le client

Elles viennent du bon de commande [BdC] : kubeadm, phase de validation 1 control plane et 1 worker, cible 3 control planes et 3 workers avec etcd intégré, briques Cilium, MetalLB, Rook-Ceph, ArgoCD, Prometheus et Grafana, Velero et un Vault, installation par Helm ou Operator avec justification, configuration en YAML seulement, aucune information confidentielle dans les YAML, installation redéployable à tout moment, upgrade en 1.31 documentée et réalisée.

Deux points sont notre lecture et restent à confirmer :

* "v1.3" est compris comme Kubernetes 1.30, puisque l'upgrade demandée vise 1.31. Ces deux versions ne reçoivent plus de correctifs de sécurité. Nous proposons donc d'installer 1.37.3 et de faire l'upgrade depuis cette version (Q1). Ce changement demande votre accord écrit ;
* le "système de Vault/Secret" est HashiCorp Vault (Q8).

Citations exactes : annexe A.

## 4.2 Décisions de l'équipe

Chaque décision fait l'objet d'un ADR court dans `docs/adr/`. Les principales :

| ID | Décision |
|---|---|
| ADR-0001 | Scrum pendant les 3 sprints en présentiel, Kanban pendant la période asynchrone |
| ADR-0003 | VIP de l'API server (kube-vip) dès le cluster 1+1 |
| ADR-0005, ADR-0006 | ArgoCD en app-of-apps, External Secrets Operator branché sur Vault |
| ADR-0007 | Sauvegardes sur un S3 hors du cluster |
| ADR-0024 | Secrets de bootstrap sous ansible-vault (section 7.9) |
| ADR-0025 | Recette sur l'OpenStack de l'IUT seul, sans plateforme de secours. VARP y crée tout le réseau. Risque accepté : R22 |
| ADR-0026, ADR-0027 | Zone locale `koy.internal` et autorité de certification interne, sans certificat signé publiquement (section 7.10) |

Liste complète (ADR-0001 à ADR-0028, les numéros 0022 et 0023 ne sont pas utilisés) et justifications : annexe A.

## 4.3 Points de vigilance

1. Kubernetes 1.30 et 1.31 ne reçoivent plus de correctifs de sécurité depuis 2025. Nous proposons d'installer 1.37.3, maintenue jusqu'au 28/10/2027, puis de passer en 1.38 en janvier si les composants suivent, sinon au dernier patch de 1.37, au même prix (Q1). La version 1.38 est prévue le 16/12/2026 : sa compatibilité avec les composants n'est pas encore vérifiable. L'installation réelle de 1.37.3 sera testée au spike, première tâche du sprint 1.
2. Cilium et cert-manager ne listent pas encore 1.37. Le chart de Vault est testé sur 1.37, mais l'éditeur ne la supporte pas encore. Les versions sont figées. Les composants du cluster 1+1 sont testés au spike, les autres avant leur installation, avec un repli sur 1.36.7 (section 7.6, risque R1).
3. MinIO n'a plus d'image officielle depuis octobre 2025. Le S3 hors cluster sera choisi par un spike en S1. La compatibilité de Velero avec Garage et SeaweedFS n'est pas vérifiée.
4. Promtail est en fin de vie : il n'est pas utilisé.
5. kube-vip avec kubeadm 1.29 ou plus demande un contournement documenté, vérifié au spike J1 (risque R19).
6. Le matériel n'est pas livré tout de suite (hypothèse : 4 semaines, plus les fêtes, plus 1 semaine d'installation). Tous les jalons sont tenus sur VM (section 8.8, risque R18).
7. Une seule plateforme de recette : une panne longue retarderait le projet (R22). Son réseau bloque par défaut la VIP et les IP de MetalLB : le montage reste à prouver au spike, avant `kubeadm init` (R23).

Détail : annexe A.

# 5. Exigences du bon de commande et matrice de traçabilité

Chaque ligne du bon de commande a un identifiant EX-xx, relié à un test de recette (TR-xx, section 14) et à un jalon. La solution, le livrable et le responsable de chaque exigence sont dans la matrice complète : annexe B.

| ID | Exigence [BdC] | Test | Jalon |
|---|---|---|---|
| EX-01 | Migrer les ressources Kubernetes d'EKS vers une solution hébergée | TR-15 | J3 (répétitions), J4 (démo) |
| EX-02 | Infrastructure redéployable grâce à l'IaC | TR-10 | J2 |
| EX-03 | Version intermédiaire 1 CP + 1 worker | TR-01 | J1 |
| EX-04 | Installation avec kubeadm | TR-01 | J1 |
| EX-05 | Kubernetes "v1.3" (1.30), 1.37.3 proposée (Q1) | TR-01 | J1 |
| EX-06 | 3 control planes | TR-02 | J2 |
| EX-07 | 3 workers | TR-02 | J2 |
| EX-08 | etcd intégré | TR-02 | J2 |
| EX-09 | CNI Cilium | TR-03 | J1 |
| EX-10 | MetalLB | TR-04 | J2 |
| EX-11 | Rook-Ceph | TR-05 | J2 |
| EX-12 | CI/CD avec ArgoCD | TR-06 | J2 |
| EX-13 | Prometheus et Grafana | TR-07 | J2 |
| EX-14 | Sauvegarde et restauration avec Velero | TR-08 | J2 (prouvée avant le 15/01) |
| EX-15 | Gestion de projet agile | TR-09 | J0 |
| EX-16 | Choix Scrum ou Kanban | TR-09 | J0 |
| EX-17 | Aucune action non planifiée | TR-09 | Permanent, dès le 29/11 |
| EX-18 | Board conforme à la réalité à tout moment | TR-09 | Permanent, dès le 29/11 |
| EX-19 | Redéployable à tout moment | TR-10 | J2 |
| EX-20 | Code, configuration et scripts versionnés sur GitHub | TR-10 | Permanent |
| EX-21 | Intégration à ArgoCD | TR-06 | J2 |
| EX-22 | Helm ou Operator pour chaque composant | TR-11 | J2 |
| EX-23 | Justifier Helm ou Operator | TR-11 | J2 |
| EX-24 | Jamais de configuration sans YAML | TR-06 | Permanent |
| EX-25 | YAML personnalisés sauvegardés sur GitHub | TR-06 | Permanent |
| EX-26 | Aucune information confidentielle dans les YAML | TR-12 | S1 (gitleaks), J2 |
| EX-27 | Secrets gérés par un Vault (exception : section 7.9) | TR-12 | J2 |
| EX-28 | Dépôt accessible au client et aux équipes | TR-13 | J0 |
| EX-29 | Guide d'installation détaillé | TR-10 | J2, finalisé J4 |
| EX-30 | Scripts d'installation kubeadm | TR-10 | J1 (1+1), idempotence J2 |
| EX-31 | Un values.yaml par composant Helm | TR-11 | J2 |
| EX-32 | Pipelines ArgoCD | TR-06 | J2 |
| EX-33 | Documentation des secrets Vault | TR-12 | J2 |
| EX-34 | Documentation de la configuration des control planes | TR-02, TR-12 | J2 |
| EX-35 | Dashboard Grafana personnalisé | TR-07 | J2 |
| EX-36 | Documenter l'upgrade (1.31 au bon de commande, section 7.6 et Q1) | TR-14 | Répétition 21/01, J3 |
| EX-37 | Réaliser l'upgrade (même version que EX-36) | TR-14 | J3 |
| EX-38 | Fiable, flexible, indépendante du cloud propriétaire | TR-15 | J3 |
| EX-39 | Visibilité claire des modifications via ArgoCD | TR-06 | J2 |
| EX-40 | Supervision de la performance et de la disponibilité | TR-07, TR-17 | J2 |

# 6. Au-delà du bon de commande : ajouts priorisés (MoSCoW)

Must : indispensable pour tenir une exigence ou un test, inclus dans le prix du socle. Won't : écarté de cette livraison. Aucun ajout n'est vendu en option. Détail et justifications : annexe C.

## 6.1 Must (inclus dans l'engagement)

| ID | Ajout | Effort | Jalon |
|---|---|---|---|
| AJ-01 | VIP de l'API server (kube-vip) dès le cluster 1+1 | 4 h | J1 |
| AJ-02 | Plan d'adressage choisi par VARP, sans chevauchement | 3 h | J1 |
| AJ-03 | Matrice de versions épinglées | 3 h | S1 |
| AJ-04 | External Secrets Operator et `ClusterSecretStore` Vault | 8 h | Async sem. 3 et 4 |
| AJ-05 | gitleaks en pre-commit et en CI bloquante | 2 h | S1 |
| AJ-06 | Chiffrement des Secrets dans etcd | 4 h | J2 |
| AJ-07 | Snapshots etcd planifiés et restauration testée | 3 h | Async sem. 3 et 4, test en S2 |
| AJ-08 | Cible de sauvegarde S3 hors du cluster | 6 h | S1 (VM), async (Velero) |
| AJ-09 | Source "eks-sim" si le client ne fournit pas d'export | 3 h | S2 |
| AJ-10 | cert-manager et autorité de certification interne | 6 h | Values en S1, déploiement async sem. 1 |
| AJ-11 | Gateway API via Cilium | 6 h | S2 (lundi) |
| AJ-12 | 5 règles d'alerte minimales : Ceph dégradé, certificat qui expire, Vault scellé, sauvegarde en échec, etcd sans leader | 8 h | S2 |
| AJ-16 | Snapshot Raft de Vault vers le S3 hors cluster | 3 h | S2 |
| AJ-18 | metrics-server | 1 h | S2 |
| AJ-20 | CI de qualité et contrôle "la PR référence une issue" | 4 h | S1 |
| AJ-21 | Sonde HTTP continue pendant l'upgrade | 3 h | S2 |
| AJ-23 | DNS local `koy.internal` (dnsmasq sur la VM S3) | 2 h | Async sem. 1 |

Total : environ 69 h. Responsables : annexe C.

## 6.2 Won't (écartés pour cette livraison)

Logs centralisés (Loki), journal d'audit de l'API, isolation des namespaces, snapshots CSI Ceph, rapport kube-bench, contrôle automatique du board, authentification unique (Keycloak), Hubble UI, Cluster Autoscaler et Karpenter, opérateur GPU, service mesh et multi-cluster, Harbor, Kyverno, Trivy Operator, troisième copie de sauvegarde hors site (réalisable par avenant si vous fournissez un S3 externe, Q7), chiffrement etcd par KMS Vault, ingress-nginx, charts et images Bitnami, auto-unseal de Vault, external-dns. Raisons : annexe C.

# 7. Architecture cible

Détail de toute la section : annexe D.

## 7.1 Deux plateformes, un seul code

Le même dépôt déploie deux environnements. Seuls changent le provider OpenTofu et un fichier de valeurs par environnement.

| | Recette (jalons J1 à J4) | Production chiffrée (option) |
|---|---|---|
| Hébergement | VM sur l'OpenStack de l'IUT, seule plateforme, sans plateforme de secours (R22) | Serveurs neufs fournis et installés par VARP chez le client, dans une salle qui a déjà la fibre et la climatisation [Scénario] |
| Réseau, DNS, certificats | Fournis par VARP (sections 7.3 et 7.10) | VLAN de production. DNS et certificats définis avec la mise en production (section 8.8) |
| Noeuds | 3 CP + 3 workers (1 + 1 au J1) | 3 CP + 6 workers recommandés, 3 + 3 en variante conforme au BdC |
| Sauvegarde | 1 VM S3 hors cluster | 1 serveur dédié, idéalement dans une autre salle |
| Calendrier | Du 30/11/2026 au 29/01/2027 | Après la commande ferme du matériel (section 8.8) |

## 7.2 Vue logique

Cluster kubeadm avec 3 control planes et etcd empilé, derrière une VIP kube-vip. Réseau : Cilium, MetalLB, Gateway API, cert-manager. Stockage : Rook-Ceph. GitOps : ArgoCD et CI GitHub Actions. Secrets : Vault en HA et External Secrets Operator. Observabilité : kube-prometheus-stack et dashboard Koy. Sauvegarde : Velero vers un S3 hors cluster. Système : CentOS Stream et CRI-O, avec SELinux en mode permissif en recette (durcissement à étudier pour la production).

## 7.3 Réseau et plan d'adressage (règles ; valeurs figées le 01/12 dans les issues #16 à #18)

VARP fournit et choisit tout le réseau du projet sur l'OpenStack de l'IUT, créé par OpenTofu : réseau, sous-réseau, routeur vers le réseau externe, ports, groupes de sécurité, IP flottantes. Le plan est provisoire jusqu'au 01/12, date à laquelle Romain le fige.

| Élément | Règle |
|---|---|
| Sous-réseau des noeuds | Ne recoupe ni le réseau externe, ni les réseaux de l'IUT à joindre. IP fixes des noeuds hors de la plage d'allocation |
| VIP de l'API | Réservée par un port OpenStack, hors plage d'allocation et hors pool MetalLB, autorisée en adresse unique sur les ports des CP seulement |
| Pool MetalLB | Une plage /28 (16 adresses), hors plage d'allocation, autorisée sur les ports des workers |
| IP flottantes | Une pour la Gateway, une pour la VM S3. Une pour la VIP si les postes d'administration appellent l'API directement |
| Pods, services | Par exemple 10.244.0.0/16 et 10.96.0.0/12, sans chevauchement avec le reste |

* La sécurité des ports OpenStack reste active. La documentation de MetalLB demande de la désactiver : notre montage reste à prouver au spike, avant `kubeadm init`. En cas de refus, repli du risque R23.
* Depuis l'extérieur, seules les plages des postes de l'équipe et de démo sont admises. Aucune source 0.0.0.0/0 en entrée sans décision écrite.
* Si la configuration de Rook retenue pour la production sépare la réplication de Ceph, la recette reçoit un second réseau sur les 3 workers (ADR-0028).
* En production, le réseau est découpé en VLAN : administration (10), Kubernetes et Ceph public (20), réplication Ceph non routée (30), liaison avec votre réseau (40), synchronisation des switchs (99). Les numéros sont indicatifs. Les plages sont choisies avec vous, à partir du questionnaire sur la salle (section 21), sans recouper vos réseaux.

## 7.4 Ordre de démarrage (bootstrap)

1. Réseau OpenStack, VM, secrets de bootstrap, puis `kubeadm init` avec la VIP et sans kube-proxy.
2. CRD Gateway API, puis Cilium.
3. ArgoCD et la clé de l'autorité interne.
4. Par vagues ArgoCD : CRD, puis MetalLB et cert-manager, Rook-Ceph, Vault et ESO, supervision et Velero, applications.

Seules les étapes 1 à 3 se font hors d'ArgoCD. Elles sont scriptées et documentées dans le guide d'installation.

## 7.5 Helm ou Operator, composant par composant (EX-22, EX-23)

Tous les composants passent par Helm ou par un Operator, sauf exceptions justifiées : kubeadm, CRI-O et kube-vip (avant le cluster), CRD Gateway API (YAML versionné). Un ADR par composant, ADR-0010 à ADR-0021.

## 7.6 Matrice de versions (à épingler dans docs/versions.md)

| Composant | Version épinglée |
|---|---|
| Kubernetes | 1.37.3 à l'installation (fin de support le 28/10/2027), repli 1.36.7 |
| Version cible de l'upgrade | 1.38.x (sortie prévue le 16/12/2026), sinon le dernier patch de 1.37 |
| Cilium, CRD Gateway API | 1.20.5 (1.37 non listée, spike J1), v1.6.3 |
| MetalLB, cert-manager | 0.16.2, 1.21.3 (1.37 non listée) |
| Rook, Ceph | 1.21.3, Tentacle 20.2.4 |
| Argo CD | 3.6.3 |
| Vault, External Secrets | 2.2.2 (chart 0.35.0, testé sur 1.37, mais 1.37 absente de la liste de support de l'éditeur), 2.15.0 |
| Velero | 1.19.0 si le chart officiel la livre, sinon 1.18.2 |
| CRI-O, kube-vip | 1.37.4, 1.3.2, spike J1 |
| kube-prometheus-stack | Chart 94.2.2 (version minimale annoncée : 1.25), vérifié avant son installation |

"Spike J1" : version à confirmer par une installation réelle avant le J1. Si le spike montre un blocage en 1.37.3, nous installons 1.36.7, listée par Cilium, cert-manager et Vault, et l'upgrade vise alors 1.37 si le blocage est levé, sinon le dernier patch de 1.36. Le choix de la version cible est confirmé par écrit avec le client avant la répétition du 21/01, et revu avec lui si cette répétition échoue (risques R1 et R10).

## 7.7 Gestion des secrets

* Dans Git : des références (`ExternalSecret`) et des fichiers ansible-vault chiffrés, jamais de valeur en clair. gitleaks contrôle en pre-commit et en CI.
* Unseal de Vault : seuil de 3 parts sur 5. Quatre parts chez les quatre membres, hors ligne, la cinquième dans un coffre hors ligne.
* Pendant l'upgrade : un worker drainé à la fois, descellement de Vault après chaque drain, contrôle `SecretSynced` avant le noeud suivant.

## 7.8 Sauvegarde (règle 3-2-1)

* Copie 1 : données en production, sur Ceph (réplica 3).
* Copie 2 : Velero, snapshots etcd et snapshot Raft Vault, sur le S3 hors cluster (AJ-07, AJ-08, AJ-16).
* Copie 3 : réplication de la copie 2 hors site. Non comprise, réalisable par avenant si le client fournit un S3 externe. Sans elle, la règle 3-2-1 n'est pas complète.
* Hors ligne : parts d'unseal, clé de chiffrement etcd et secrets de bootstrap, dans un coffre documenté.

Une sauvegarde ne compte qu'une fois restaurée. Un test daté est fait pour chaque type : namespace, volume, etcd, Vault.

## 7.9 Secrets de bootstrap

Certains secrets existent avant Vault ou doivent survivre à sa perte. C'est une exception à EX-27, justifiée dans l'ADR-0024 et soumise à votre accord (Q8). Ils ne sont jamais en clair dans Git. Méthode retenue : ansible-vault. Sont concernés : token kubeadm, clé de chiffrement etcd, identifiants OpenStack, clé de l'autorité interne, identifiants S3, accès d'ArgoCD au dépôt s'il est privé, parts d'unseal et token root (ces deux derniers hors ligne uniquement). Méthode pour chacun : annexe D.

## 7.10 Noms, DNS et certificats

Tout reste en local : ni nom de domaine public, ni certificat signé publiquement (ADR-0026, ADR-0027).

* Noms : zone `koy.internal`, servie par dnsmasq sur la VM S3, hors cluster. CoreDNS reste le DNS du cluster.
* Certificats : émis par une autorité interne gérée par cert-manager (AJ-10).
* Postes de démo : ils doivent envoyer les requêtes `koy.internal` vers ce DNS et importer le certificat de l'autorité. Repli pour les noms : fichier `hosts`. Procédure fournie pour macOS, Linux et Windows (section 13).

# 8. Dimensionnement et matériel

Toutes les valeurs sont des hypothèses, à confirmer avec l'inventaire AWS du client (Q5). Le matériel de production est une proposition : il n'intervient dans aucun jalon J1 à J4. Détail : annexe E.

## 8.1 Hypothèses

Environ 1 000 utilisateurs actifs par mois (H1), environ 200 sessions au pic (H2) de 2 vCPU et 8 Go (H3), pas de GPU dans le socle (H4), charge tenue avec un worker en panne ou en maintenance (H5), matériel neuf, serveurs garantis 3 ans sur site (H6), prix fermes 15 jours, sauf la mémoire et les disques, révisables à la commande ferme, et le raccordement électrique, confirmé après la visite de la salle (H7), livraison environ 4 semaines après la commande ferme plus 1 semaine d'installation (H8).

## 8.2 Plateforme de recette (VM)

| | VM | vCPU | RAM | Disque |
|---|---|---|---|---|
| Cluster de recette (3 CP, 3 workers, 1 VM S3) | 7 | 20 | 64 Go | environ 740 Go |
| Total au pic, avec eks-sim et le cluster de test (S2 et S3) | 10 | 30 | 84 Go | environ 880 Go |

Les requêtes par défaut de Rook-Ceph demandent à elles seules presque tous les vCPU des 3 workers. Selon les quotas, le spike choisit entre des workers plus gros (pic à 42 vCPU et 132 Go) et des requêtes réduites, qui peuvent dégrader les performances. VARP vérifie les quotas du projet OpenStack et la possibilité d'attacher un volume brut à chaque worker au spike, avant la création des VM du 01/12 (risque R8).

## 8.3 Production : pourquoi 6 workers et pas 3

Avec 6 hôtes, Ceph se reconstruit seul après une perte. Avec un worker en moins, il reste environ 240 sessions pour un pic prévu de 200. Une extension à 13 workers, pour se rapprocher de la taille du SSP Cloud, coûterait environ 430 k€ HT de plus. Le 3 + 3 du bon de commande reste la cible de la recette, et une variante de production 3 + 3 est chiffrée.

## 8.4 Fiches des noeuds de production

Control planes HPE ProLiant DL325 Gen11 (16 coeurs, 64 Go), workers Thomas-Krenn RA1224 (64 coeurs, 512 Go, 4 NVMe de 7,68 To pour Ceph), serveur de sauvegarde Thomas-Krenn RA1212 (environ 144 To utiles en RAID 6). Fiches complètes : annexe E.

## 8.5 Capacité Ceph

Avec 6 workers : 184,3 To bruts, 61,4 To utiles en réplica 3, 43,5 To utiles sûrs (seuil 0,85 et perte d'un hôte absorbée). Un pool S3 en erasure coding 3+2 demanderait un ADR et l'accord du client.

## 8.6 Baie, brassage, énergie et réseau

VARP fournit et installe toute l'infrastructure : baie, onduleur, distribution électrique, switchs, brassage et serveurs. Kubenstein apporte la salle, avec la fibre et la climatisation. Ses quelques serveurs actuels, pas assez puissants, ne sont pas réutilisés [Scénario]. Les points qui dépendent de votre salle sont dans un questionnaire séparé, envoyé si vous retenez le matériel (section 21).

| Sujet | Proposition et besoins dans votre salle |
|---|---|
| Baie | 42U, 600 x 1 200 mm. Occupation 31U (25U en variante). Environ 575 kg, soit environ 800 kg par m² au sol (490 kg en variante). 150 mm libres derrière l'onduleur, passage devant et derrière la baie |
| Énergie | 5,2 kW en crête, 3,1 kW en usage typique (variante : 3,5 et 2,1 kW). Environ 8 100 € HT par an (5 500 € HT en variante), avec un PUE de 1,5 et 0,20 € HT le kWh |
| Chaleur | Au plus 6,1 kW, environ 20 800 BTU/h (4,2 kW en variante), à évacuer par votre climatisation, qui n'est pas secourue par l'onduleur. Deux unités sont préférables |
| Lignes électriques | Ligne A : 63 A monophasée dédiée. Ligne B : 32 A monophasée dédiée. Une barrette de terre dans la salle. Notre électricien pose ce qui manque, sur devis séparé après la visite de la salle |
| Électricien VARP | Compris dans le devis : raccordement de l'onduleur, coffret avec prise 32 A pour la PDU A, mise à la terre de la baie |
| Onduleur | 11 kVA, autonomie calculée d'environ 25 minutes en crête et 50 minutes en usage typique, à mesurer. Arrêt automatique après 2 minutes sur batterie, en environ 15 minutes, testé par une coupure simulée à la mise en service |
| Voies A et B | Chaque serveur et chaque switch a deux alimentations. La voie A passe par l'onduleur, la voie B par une ligne secteur séparée |
| Réseau | 2 switchs 25G en paire, un lien 100G de chaque switch vers votre réseau (modules pour fibre monomode, changés avant la commande ferme si besoin). Les modules de votre côté ne sont pas compris. 1 switch d'administration |
| Brassage | Arrivée fibre par un boîtier en haut de la baie, étiquette aux deux bouts de chaque câble. Nous suivrons vos règles de nommage |
| Sauvegarde | Le serveur de sauvegarde devrait idéalement être dans une autre salle |
| Garanties | Serveurs : 3 ans sur site. Switchs : 5 ans pour les 25G, 4 ans pour l'administration, échange en atelier, sans intervention sur site. Autres équipements : garantie de leur constructeur |

## 8.7 Liste de matériel (prix de vente HT, relevés le 27/11/2026)

La liste complète est dans l'annexe E et dans le devis DEV-2026-001, qui détaille les prix unitaires.

| Offre | Prix de vente HT |
|---|---|
| Socle recommandé (3 CP + 6 workers) | 454 979 |
| Variante conforme au BdC (3 CP + 3 workers) | 279 558 |

Limites de la variante 3 + 3 : Ceph ne se reconstruit pas seul après la perte d'un worker, et avec un worker en moins il reste environ 96 sessions, contre 200 visées (H5 non tenue).

Les prix s'appuient sur des consultations de fournisseurs du 27/11/2026, à confirmer à la commande ferme. La mémoire et les SSD représentent environ 60 % du montant du socle et un peu plus de 50 % de celui de la variante : le socle peut varier d'environ 424 k€ à 595 k€ HT. Mémoire et disques sont donc révisables jusqu'à la commande ferme, avec une sortie sans frais si la révision dépasse 10 % du total du matériel (section 17.4). Les prix du matériel sont valables 15 jours, jusqu'au 15/12/2026.

| Option matériel | Prix de vente HT |
|---|---|
| Ligne électrique 63 A pour l'onduleur, posée par notre électricien si la salle ne l'a pas | sur devis de l'électricien |
| Ligne électrique 32 A pour la voie B, posée par notre électricien si la salle ne l'a pas | environ 850, sur devis de l'électricien |
| Bras de gestion de câbles pour les 6 workers et le serveur de sauvegarde (3 workers en variante) | 1 329 (710 en variante) |
| Câble DAC 100G de rechange pour le lien MLAG | 38 |
| Switch FS N8560-48BC de rechange | 5 811 |
| Second onduleur avec son module de batteries, sur la voie B à la place de la ligne secteur (hors ligne de 63 A et raccordement) | 14 889 |
| 2 workers GPU (2 x NVIDIA L40S chacun) | environ 125 000 |
| Taille SSP Cloud : +7 workers, 2e baie avec ses PDU, 2e onduleur, câbles réseau | environ 430 000 |

Ces options ne figurent pas dans le devis DEV-2026-001. Ce sont des estimations indicatives, chiffrées par un devis séparé sur demande.

## 8.8 Approvisionnement et mise en service (option)

La mise en production sur le matériel n'est pas dans les jalons. Elle suit la commande ferme et l'encaissement de l'acompte (durées : hypothèse H8) :

* avant : visite de la salle et retour du questionnaire, devis de l'électricien, choix des modules optiques ;
* livraison : environ 4 semaines, davantage pendant les fêtes ;
* rackage, câblage, firmwares et tests de charge : environ 1 semaine ;
* redéploiement de Koy depuis Git, coupure simulée et recette : à chiffrer après la visite de la salle.

# 9. Plan de migration EKS

Détail : annexe F.

## 9.1 D'où vient la source ?

À ce jour, aucun accès à l'environnement EKS source ne nous a été fourni.

* Option A, idéale, demandée le 30/11 (Q4) : le client fournit un export (sauvegarde Velero ou manifestes, liste des buckets et des secrets, noms seulement). Coût : 0 €.
* Option B, par défaut si A est impossible : "eks-sim", un petit cluster kind ou k3d avec toutes les dépendances AWS. Coût : environ 3 h.
* Option C, seulement si le client fournit le compte : un vrai cluster EKS temporaire, facturé à l'heure par AWS (tarif non vérifié).

L'application migrée est une mini-pile de type Onyxia : un frontend, une API, une base PostgreSQL avec un PVC, un service Jupyter, un bucket S3 et un secret applicatif.

## 9.2 Les 7 phases

Inventaire, correspondance, transformation, gel (TTL DNS baissé à J-7, gel fonctionnel à J-2), bascule, retour arrière, non-régression. Les objets déclaratifs passent par Git et ArgoCD, Velero ne transporte que l'état.

## 9.3 Correspondance AWS et solution hébergée

Le tableau de l'annexe F donne, pour chaque service AWS, son équivalent, l'impact sur les manifestes et le responsable.

## 9.4 Runbook de bascule

Dix étapes : décision go ou no-go tracée, sauvegarde de la cible, coupure des écritures, delta final, restauration, tests de non-régression avant de toucher au DNS, bascule DNS par une PR, surveillance pendant 1 h, réouverture des écritures, source en lecture seule pendant 7 à 14 jours. Chef de bascule : Pierre.

## 9.5 Retour arrière

Durées cibles. Avant la bascule DNS : moins de 10 min. Entre la bascule DNS et la réouverture des écritures : moins de 15 min, plus la propagation. Après la réouverture : selon le volume, avec une procédure répétée au moins une fois.

## 9.6 Critères go/no-go et non-régression

Un seul critère rouge suffit pour un no-go. Les huit critères : répétition complète chronométrée avec retour arrière, J2 validé, sauvegardes de moins d'une heure avec une restauration déjà prouvée, delta final plus court que la fenêtre et `rclone check` sans écart, 100 % des secrets inventoriés dans Vault et gitleaks vert, compatibilité avec la version installée et la version cible de l'upgrade, 100 % des tests de non-régression verts avant la bascule DNS, runbook relu et client informé. Performance : latence p95 et taux d'erreur dégradés de 20 % au plus.

# 10. Organisation du projet

## 10.1 Rôles Scrum

Product Owner : Valentin Malot. Scrum Master : Pierre Urtado. Équipe de développement : Alexandre, Romain, Pierre, Valentin, avec un binôme de secours sur les lots indiqués en section 11. Le client valide aux revues et signe le PV de recette. Détail : annexe G.

## 10.2 Méthode hybride (ADR-0001)

* Scrum, sprints d'une semaine : S1 (30/11 au 04/12), S2 (18 au 22/01), S3 (25 au 29/01).
* Kanban en période asynchrone (07/12 au 15/01) : au plus 2 cartes "In progress" par personne, un point synchrone par semaine.

## 10.3 Cérémonies

| Cérémonie | Quand | Durée | Trace |
|---|---|---|---|
| Sprint planning | Le lundi de chaque sprint (le 30/11, après le RDV client) | 1 h | Objectif de sprint écrit dans le milestone |
| Daily | Chaque jour de sprint, 9 h | 15 min | Board mis à jour pendant le daily |
| Daily asynchrone | En asynchrone, un commentaire sur l'issue en cours tous les 2 jours d'activité | | Commentaire daté |
| Point hebdomadaire | En asynchrone, une fois par semaine | 30 min | CR dans `docs/meetings/` |
| Affinage du backlog | Milieu de sprint | 30 min | Issues mises à jour |
| Revue | 04/12, 22/01, 27/01 (J3), 29/01, avec le client | 30 à 45 min | CR validé par mail |
| Rétrospective | Fin de chaque sprint | 30 min | Actions d'amélioration transformées en issues |
| Audit du board | Chaque vendredi, par le Scrum Master, avec le script de comparaison | 15 min | CR d'audit (écarts trouvés, corrigés) |

## 10.4 Definition of Ready

Une carte ne passe en "Ready" que si :

* elle est rédigée sous la forme "En tant que... je veux... afin de...", ou comme une story technique claire ;
* elle a au moins un critère d'acceptation vérifiable ;
* elle est liée à une exigence EX-xx ou AJ-xx ;
* elle a une estimation (champ Estimate, en heures) et une taille (XS à XL) ;
* elle a un responsable et un jalon ;
* ses dépendances sont identifiées.

## 10.5 Definition of Done

Une carte n'est "Done" que si :

* tout est en YAML ou en values dans Git, avec des versions épinglées ;
* c'est déployé par ArgoCD, sans `kubectl` manuel en dehors du bootstrap documenté ;
* gitleaks et le lint (AJ-20) sont au vert ;
* la PR a été relue et approuvée par un autre membre ;
* la documentation est à jour ;
* une preuve est jointe à l'issue (sortie de commande ou capture) ;
* le temps passé est renseigné ;
* l'issue est fermée par la PR ("Closes #x"), jamais à la main.

**Exception pour les tâches sans code** (devis, CR, RDV, audit, cahier des charges) : l'issue est fermée par le Product Owner, avec en commentaire un lien vers la preuve (document du dépôt ou du Drive, CR).

## 10.6 Capacité

* Capacité des 3 sprints en présentiel (85 h par personne, x 4, x 0,8) : environ 272 h.
* Engagement (socle) : environ 290 h, environ 321 h avec une réserve de 15 % sur la partie technique.

Le devis vend 40 J/H, soit 280 h au forfait. L'écart avec la charge estimée et la réserve restent à la charge de VARP, sans surcoût pour vous.

Le socle avec sa réserve demande au moins 49 h en période asynchrone. Le plan y place environ 70 h de Must (80 h avec la réserve) : Alexandre 15 h, Pierre 22 h, Valentin 18 h, Romain 15 h.

Règles de pilotage : en cas de retard, on rééquilibre avec le binôme, puis on reporte en début de S2 et le client est informé au RDV suivant. Détail : annexe G.

## 10.7 Outils et conventions

Board GitHub Projects n°2 (colonnes Backlog, Ready, In progress, In review, Done), milestones J0 à J4 avec un objectif vérifiable chacun, sous-issues GitHub, branche `main` protégée avec relecture obligatoire, documentation MkDocs. Ordre du jour envoyé avant chaque RDV, CR validé par mail, toute demande de changement passe par une nouvelle version du CDC. Détail : annexe G.

## 10.8 Conformité et contrôle du board

**Ce qui compte comme un écart** (base du TR-09) :

1. une carte "In progress" sans activité (commit, commentaire, PR) depuis plus de 48 h pendant un sprint, ou plus de 7 jours en période asynchrone ;
2. une issue ouverte absente du board ;
3. une PR qui ne référence aucune issue (`#n`) ;
4. une issue créée après le premier commit qui la concerne ;
5. une issue fermée sans PR, hors exception "tâche sans code" de la section 10.5.

**Comment on le contrôle :**
* en continu : la CI refuse une PR qui ne référence pas d'issue (AJ-20) ;
* chaque vendredi : le Scrum Master lance un script de comparaison des dates (création de l'issue, premier commit, PR, dernière activité) à partir de `gh`, et consigne les écarts et leur correction dans un CR d'audit.

# 11. RACI

R = réalise, A = rend compte (une seule personne par ligne), C = consulté, I = informé.

| Lot | Pierre | Valentin | Alexandre | Romain | Client |
|---|---|---|---|---|---|
| Cahier des charges, CR de RDV | A, R | R | C | C | C |
| Gestion Scrum, audit du board | A, R | C | I | I | I |
| Devis et chiffrage matériel | A, R | C | C | C | I |
| Infrastructure IaC (réseau OpenStack, VM) | I | C | A, R | C | I |
| Cluster kubeadm, HA, VIP | C | I | A, R | R (secours) | I |
| Plan d'adressage, Cilium, MetalLB | I | I | C | A, R | I |
| Gateway API, cert-manager et autorité interne, DNS local | I | C | I | A, R | C |
| Rook-Ceph | A, R | I | R (secours) | C | I |
| Vault, secrets de bootstrap | A, R | R (secours) | C | I | I |
| External Secrets Operator | R | A, R | I | I | I |
| ArgoCD, CI | C | A, R | C | C | I |
| Monitoring, dashboard, alertes | I | R (secours) | I | A, R | C |
| Velero, S3 hors cluster, etcd, PRA | A, R | I | R (secours) | C | C |
| Migration EKS | A, R | R | R | R | C |
| Upgrade de Kubernetes (et sa répétition) | C | C | A, R | R | I |
| Tests de résilience (#22) | R | I | A, R | R | I |
| Documentation (guide, MkDocs) | R | A, R | R | R | I |
| Recette et PV | R | A | R | R | C (signe) |

Pour réduire le risque de connaissance concentrée sur une personne (R13), ESO passe à Valentin, la VM eks-sim à Alexandre, la traduction ALB et DNS à Romain, et les snapshots etcd se font en binôme avec Alexandre.


# 12. Planning et jalons

## 12.1 Jalons

Tous les jalons sont livrés sur VM.

| Jalon | Date | Critère de validation |
|---|---|---|
| J0 Cadrage | 30/11/2026 | CDC v0.1 présenté et validé (tag `cdc-v0.1`), réponses aux questions de la section 21 ou date de réponse inscrite au compte rendu, board conforme |
| J1 Cluster 1+1 | 04/12/2026 | 2 noeuds Ready (1 CP + 1 worker), `cilium status` OK, VIP en place, `kubeadm-config.yaml` et values Cilium dans Git |
| J2 Cluster complet | 22/01/2027 | 3 + 3 Ready, tous les composants Synced et Healthy, Vault et ESO opérationnels, restauration Velero prouvée (faite avant le 15/01), reconstruction chronométrée, répétition d'upgrade réussie sur le cluster de test |
| J3 Upgrade validée | 27/01/2027 | Tous les noeuds dans la version cible de l'upgrade (section 7.6), application migrée restée en ligne (mesure de la sonde), documentation corrigée, répétition de migration n°2 faite |
| J4 Démo et rendu | 29/01/2027 | Démo, PV de recette, dépôt final tagué `v1.0.0` |

## 12.2 Déroulé

| Période | Contenu |
|---|---|
| 27 au 29/11 | CDC v0.1, module OpenTofu du 1+1, plan d'adressage prévisionnel |
| S1, lundi 30/11 | RDV client, J0, sprint planning. Spike (paquets 1.37, CRI-O, kube-vip, Cilium, réseau OpenStack, quotas), terminé avant la création des VM du 01/12 |
| S1, mardi 01/12 | Plan d'adressage figé, matrice de versions, réseau OpenStack et VM du 1+1 |
| S1, 02 et 03/12 | Le 02 : `kubeadm init` avec VIP, CRD Gateway API, Cilium, CI. Le 03 : join du worker, guide 1+1, VM S3 hors cluster, values MetalLB et cert-manager, squelette ArgoCD |
| S1, vendredi 04/12 | Revue J1 avec le client |
| Asynchrone, semaines 1 et 2 (07/12 au 15/01 : 4 semaines ouvrées, hors fêtes) | OpenTofu complet, HA 3 + 3, app-of-apps ArgoCD, MetalLB, cert-manager, DNS local, Rook-Ceph |
| Asynchrone, semaines 3 et 4 | Vault HA, ESO, Velero et test de restauration (avant le 15/01), snapshots etcd, kube-prometheus-stack |
| S2, 18 au 20/01 | Gateway API, metrics-server, sonde, eks-sim, snapshot Vault, dashboard et alertes. Le 20/01 : répétition de migration n°1, restauration etcd (TR-16) |
| S2, 21 et 22/01 | Le 21 : reconstruction chronométrée, répétition de l'upgrade sur le cluster de test. Le 22 : recette interne, revue J2 |
| S3, 25 et 26/01 | Gel des fonctionnalités, tag `v1.0.0-rc`, upgrade de Kubernetes, répétition de migration n°2 |
| S3, 27 au 29/01 | Le 27 : validation J3, présentée au client. Le 28 : documentation finalisée, répétition de la démo. Le 29 : démo J4 et PV de recette |

Déroulé par jour et par personne : annexe G.

# 13. Livrables

| Livrable | Emplacement | Échéance |
|---|---|---|
| Cahier des charges | `docs/cahier_des_charges/` | J0 |
| Devis DEV-2026-001 | `docs/devis/` | 30/11/2026 |
| Contrats CTR-PRE-2026-001 et CTR-MAI-2026-001 | `docs/contrats/` | 30/11/2026 |
| Scripts kubeadm (shell au J1, Ansible au J2) | `infra/sh_setup/`, puis `cluster/ansible/` | J1 (1+1), finalisés J2 |
| IaC du réseau OpenStack et des VM | `infra/` | Réseau en S1 (01/12), le reste en asynchrone, au plus tard J2 |
| Un values.yaml par composant Helm | `platform/*/` | J2 |
| Pipelines ArgoCD | `gitops/` | J2 |
| Guide d'installation | `docs/installation/` | J2, finalisé J4 |
| Réglage d'un poste de démo : DNS local `koy.internal` et import du certificat de l'autorité interne (macOS, Linux, Windows) | `docs/installation/` | J2 |
| Documentation des secrets Vault et des secrets de bootstrap | `docs/securite/vault.md`, `docs/securite/bootstrap.md` | J2 |
| Documentation des control planes | `docs/cluster/control-plane.md` | J2 |
| Dashboard Grafana Koy | `platform/monitoring/dashboards/` | J2 |
| Documentation de l'upgrade (PDB Vault, descellement, contrôles) | `docs/cluster/upgrade.md` | Répétée le 21/01, J3 |
| Upgrade réalisée | Board | J3 |
| ADR | `docs/adr/` | Au fil de l'eau |
| Dossier de migration (inventaire, correspondance, runbook, retour arrière, rapports de répétition) | `docs/migration/` (l'inventaire réel du client reste sur le Drive) | J3 |
| Runbooks d'exploitation (unseal, ajout d'un noeud, remplacement d'un OSD, restaurations, certificats expirés) | `docs/runbooks/` | J4 |
| PRA, avec les résultats des tests chronométrés | `docs/pra.md` | J3 |
| Matrice de traçabilité | `docs/projet/tracabilite.md` | J4 |
| Plan de tests et PV de recette | `docs/recette/` | J4 |
| CR de RDV, de sprint et d'audit du board | `docs/meetings/` | Après chaque RDV, sprint et audit |

Format de chaque livrable : annexe G.

# 14. Recette

## 14.1 Plan de tests

Tous les tests portent sur des exigences du bon de commande ou des ajouts Must. Scénarios complets : annexe B.

| TR | Couvre | Test | Résultat attendu |
|---|---|---|---|
| TR-01 | EX-03, 04, 05 | Noeuds et version du cluster 1+1 | 2 noeuds Ready en 1.37.3 (ou 1.36.7, section 7.6) |
| TR-02 | EX-06, 07, 08, 34 | Arrêt d'un control plane | API toujours joignable, 3 membres etcd, quorum tenu |
| TR-03 | EX-09 | `cilium status`, `cilium connectivity test` | Tout est vert |
| TR-04 | EX-10 | Service LoadBalancer appelé depuis le sous-réseau, Gateway appelée depuis un poste de démo | IP du pool, réponse HTTP dans les deux cas |
| TR-05 | EX-11 | PVC RBD, volume CephFS partagé entre deux pods, bucket, arrêt d'un OSD pendant une écriture, redémarrage | HEALTH_OK, PVC Bound, lecture et écriture S3. OSD arrêté : HEALTH_WARN, I/O sans interruption. Retour à HEALTH_OK. Reconstruction vers un autre hôte attendue seulement en production à 6 workers |
| TR-06 | EX-12, 21, 24, 25, 32, 39 | PR qui modifie une value, merge | Déployée sans intervention, reliée au commit, aucun écart |
| TR-07 | EX-13, 35, 40 | Cibles Prometheus, dashboard Koy | Cibles UP. Panneaux minimaux : Ceph, etcd, dernières sauvegardes Velero et etcd, certificats, Vault, charge et état des noeuds. Aucun dashboard importé tel quel |
| TR-08 | EX-14 | Suppression d'un namespace avec un PVC, restauration | Namespace et données restaurés à l'identique |
| TR-09 | EX-15 à 18 | Contrôle surprise du board | Zéro écart au sens de la section 10.8 |
| TR-10 | EX-02, 19, 20, 29, 30 | Reconstruction depuis `git clone` avec le seul guide, par une personne extérieure à l'équipe ou, à défaut, le membre le moins impliqué | Cluster fonctionnel, durée relevée, aucun fichier hors dépôt (hors secrets de bootstrap documentés), second passage Ansible sans changement |
| TR-11 | EX-22, 23, 31 | Revue des composants et des ADR | Values, version figée et justification pour chaque release |
| TR-12 | EX-26, 27, 33, 34 | gitleaks sur tout l'historique, Vault, ESO, lecture d'un Secret dans etcd | Aucune fuite, Vault descellé, `SecretSynced`, Secret chiffré |
| TR-13 | EX-28 | Accès du client au dépôt et au board | Accès confirmé |
| TR-14 | EX-36, 37 | Upgrade en suivant la doc, avec sonde continue | Noeuds dans la version cible de l'upgrade (section 7.6), taux d'erreur mesuré et affiché, Vault descellé et `SecretSynced` après chaque noeud, doc corrigée |
| TR-15 | EX-01, 38 | Migration, non-régression, retour arrière | 100 % des tests verts, aucune dépendance AWS, durées relevées |
| TR-16 | AJ-07 | Restauration etcd sur le cluster de test | Cluster restauré, durée relevée |
| TR-17 | EX-40, AJ-12 | Alerte de test pour chacune des 5 règles minimales | Alerte reçue sur le canal choisi (Q10) |
| TR-18 | AJ-16 | Restauration d'un snapshot Raft de Vault | Secrets relus à l'identique |

## 14.2 Déroulé

1. **Recette interne** : chaque TR est joué par un membre autre que l'auteur, à J2 puis à J3.
2. **Version candidate** : tag `v1.0.0-rc`, gel des fonctionnalités le 25/01.
3. **Recette client** : chaque jalon est validé ou refusé par écrit sous 5 jours ouvrés (contrat CTR-PRE-2026-001, art. 7 et 8). Recette finale le 29/01, sur les scénarios que choisit le client.
4. **Décision** :
   * acceptée ;
   * acceptée avec réserves (anomalies mineures, avec une date de correction) ;
   * refusée.

Une anomalie est **bloquante** si une exigence EX-xx ou un ajout Must n'est pas rempli, et **mineure** dans tous les autres cas. Le PV est signé par le client. Un mail de validation vaut signature.

# 15. Risques

Criticité C = probabilité x impact (de 1 à 3 chacun). Le registre est revu à chaque sprint. Voici les risques de criticité maximale et le risque R22 (Q2). Le registre complet (R1 à R36) est dans l'annexe H.

| # | Risque | C | Parade | Resp. |
|---|---|---|---|---|
| R1 | Kubernetes 1.37 récent : Cilium et cert-manager ne le listent pas encore, l'éditeur de Vault ne le supporte pas encore | 9 | Matrice de versions épinglées, installation testée dans un spike en tête du sprint 1, repli sur 1.36.7 sans réinstallation jusqu'au 02/12, puis changement de version du composant ou réinstallation avec l'accord du client, choix de version accepté par écrit par le client | Alexandre |
| R2 | Pas de source EKS réelle | 9 | Export client, sinon eks-sim | Pierre |
| R10 | Composants non prêts pour 1.38 au moment de l'upgrade (Cilium ne liste pas encore 1.37), ou 1.38 sortie en retard | 9 | 1.38 retenue seulement si aucun composant ne la déclare incompatible et si la répétition du 21/01 passe. Sinon, dernier patch de la version installée, avec l'accord du client | Alexandre |
| R14 | Période asynchrone : heures réelles inférieures au besoin | 9 | Plan par personne (section 10.6), Kanban, point hebdomadaire, rééquilibrage puis report annoncé au client | Pierre |
| R22 | Panne de l'OpenStack de l'IUT pendant un jalon, sans plateforme de secours | 6 | Risque accepté. Infrastructure recréée depuis Git, preuves gardées à chaque jalon, client prévenu dès qu'une panne menace un jalon | Pierre |

Autres risques de criticité 6 qui vous concernent : hausse du prix de la mémoire et des disques (R16), délai de livraison du matériel (R18), IP flottantes injoignables depuis la salle de démo ou votre poste (R25), climatisation de la salle (R32).

# 16. Maintenance et niveau de service

Les valeurs ci-dessous sont celles du contrat de maintenance CTR-MAI-2026-001, qui fait foi.

| Élément | Proposition |
|---|---|
| Disponibilité cible | 99,5 % d'un mois de 30 jours (720 h), soit 3 h 36 d'indisponibilité au plus. Seule l'indisponibilité pendant les heures ouvrées est comptée, hors fenêtres annoncées |
| RPO | 24 h au plus (Velero quotidien). Snapshots etcd toutes les 6 h |
| RTO | 4 heures ouvrées au plus pour un namespace, à mesurer lors du test PRA |
| Support | Jours ouvrés, 9 h à 18 h |
| Prise en charge | À partir du signalement. Critique : 1 heure ouvrée. Majeur : 4 heures ouvrées. Mineur : jour ouvré suivant (heures ouvrées : du lundi au vendredi, 9 h à 18 h, hors jours fériés) |
| Maintenance courante | Correctifs système et charts une fois par mois, dans une fenêtre annoncée |
| Versions Kubernetes | Environ 3 versions mineures sortent par an, chacune supportée environ 14 mois (source : annexe J). kubeadm ne monte que d'une version mineure à la fois : le playbook d'upgrade livré sert de modèle |
| Montées de version | Les versions mineures suivantes sont chiffrées sur devis (environ 1,5 J/H par version), en commençant par la matrice de compatibilité des charts |
| Formules | Souple : 1 200 € HT par mois, sans engagement. Engagement : 990 € HT par mois sur 12 mois. 2 J/H inclus par mois dans les deux cas (contrat CTR-MAI-2026-001) |
| Matériel | Serveurs : garantie constructeur de 3 ans sur site, jour ouvré suivant. Switchs : 5 ans pour les 25G, 4 ans pour l'administration, en retour atelier, renouvellement à prévoir à 5 ans |
| Batteries de l'onduleur | À remplacer tous les 3 à 5 ans. Hors garantie, elles ne sont pas couvertes par la maintenance (contrat CTR-MAI-2026-001, article 4) |

# 17. Budget

Tous les montants sont HT, TVA à 20 %. Taux journalier : 600 €. Le matériel est proposé en option, aux prix de la section 8.7. Ces montants sont ceux du devis DEV-2026-001 du 30/11/2026.

## 17.1 Prestation (socle engagé : 40 J/H)

| Lot | J/H | Prix HT |
|---|---|---|
| Cadrage, CDC, devis, gestion Scrum, RDV | 5 | 3 000 |
| Infrastructure IaC (OpenTofu : réseau OpenStack et VM), kubeadm 1+1 puis HA, VIP, plan d'adressage | 4,5 | 2 700 |
| Réseau : Cilium, MetalLB, cert-manager et autorité interne, Gateway API, DNS local | 4 | 2 400 |
| Stockage : Rook-Ceph (RBD, CephFS, RGW) | 2,5 | 1 500 |
| GitOps : ArgoCD, CI (gitleaks, lint, contrôle de l'issue liée) | 2,5 | 1 500 |
| Secrets : Vault, ESO, chiffrement etcd, secrets de bootstrap | 3,5 | 2 100 |
| Observabilité : Prometheus, Grafana, metrics-server, dashboard Koy, alertes, sonde continue | 4 | 2 400 |
| Sauvegarde : Velero, S3 hors cluster, snapshots etcd et Vault, tests | 3 | 1 800 |
| Migration EKS | 3 | 1 800 |
| Upgrade de Kubernetes (documentation, répétition et réalisation) | 2 | 1 200 |
| Documentation (guide, doc secrets et control planes, runbooks) | 3,5 | 2 100 |
| Recette, démo, PV | 2,5 | 1 500 |
| **Total socle** | **40** | **24 000** |

Le forfait de 40 J/H est ferme : les aléas sont couverts par VARP, sans surcoût pour le client.

## 17.2 Abonnement de maintenance et mise en service

| Prestation | J/H | Prix HT |
|---|---|---|
| Mise en service de Koy sur le matériel (redéploiement depuis Git, coupure simulée et recette, section 8.8) | à chiffrer après la visite de la salle | |
| Abonnement de maintenance, au choix du client (section 16) | 2 inclus par mois | 1 200 par mois (Souple) ou 990 par mois (Engagement 12 mois) |

## 17.3 Synthèse

| Offre | Prestation | Matériel | Total HT | Total TTC |
|---|---|---|---|---|
| Prestation seule (livraison sur VM, jalons J1 à J4) | 24 000 | | 24 000 | 28 800 |
| Avec socle matériel recommandé (3 CP + 6 workers) | 24 000 | 454 979 | 478 979 | 574 774,80 |
| Avec variante matérielle conforme au BdC (3 CP + 3 workers, limites en 8.7) | 24 000 | 279 558 | 303 558 | 364 269,60 |

Coûts récurrents à prévoir côté client :
* électricité, environ 8 100 € HT par an pour le socle et 5 500 € HT pour la variante (hypothèses en section 8.6) ;
* remplacement des batteries de l'onduleur, tous les 3 à 5 ans ;
* abonnement de maintenance, si le client le choisit.

Une comparaison du coût total sur 3 ans avec EKS peut être réalisée dès réception de vos factures AWS actuelles.

## 17.4 Conditions

Ce sont celles du devis DEV-2026-001 et du contrat de prestation CTR-PRE-2026-001.

| Condition | Contenu |
|---|---|
| Prestation | 30 % à la signature, 30 % au jalon J2, 40 % au procès-verbal de recette J4 |
| Acompte matériel | 40 % du montant du matériel à la commande ferme ; aucune commande fournisseur avant son encaissement |
| Solde matériel | Après l'installation, à la signature du procès-verbal d'installation |
| Validité de l'offre | Prestation : 30 jours, jusqu'au 30/12/2026. Matériel : 15 jours, jusqu'au 15/12/2026 |
| Révision des prix | Mémoire et disques révisables à la commande ferme, sur la base des devis fournisseurs (mémoire et SSD : environ 60 % du montant du socle, un peu plus de 50 % de celui de la variante). Si la révision dépasse 10 % du total du matériel, le client peut renoncer à l'option matériel sans frais. Le prix du raccordement électrique est confirmé après la visite de la salle |
| Délai de livraison | Environ 4 semaines après la commande ferme, plus 1 semaine d'installation (H8), remplacé par le délai ferme des fournisseurs |
| Transfert de propriété | Le matériel reste la propriété de VARP jusqu'au paiement complet (réserve de propriété) |
| Garantie | Serveurs : garantie constructeur de 3 ans sur site, jour ouvré suivant. Switchs : 5 ans pour les 25G, 4 ans pour l'administration, en retour atelier |
| Délais | Un retard du client, une indisponibilité de l'OpenStack de l'IUT ou un cas de force majeure décale le planning d'autant (contrat CTR-PRE-2026-001, art. 5). Aucune pénalité de retard de livraison n'est prévue |
| Paiement | 30 jours date de facture, par virement. Retard : taux directeur de la BCE majoré de 10 points et indemnité forfaitaire de 40 € (art. L441-10 et D441-5 du Code de commerce) |


# 18. Glossaire

Termes les plus utilisés dans ce document. Glossaire complet : annexe I.

| Terme | Définition |
|---|---|
| ADR | Architecture Decision Record : une décision technique écrite, avec son contexte et ses conséquences |
| BTU/h | Unité de puissance de chauffe ou de froid utilisée pour la climatisation. 1 kW vaut environ 3 412 BTU/h |
| Control plane (CP) | Noeud qui fait tourner l'API Kubernetes, etcd et les contrôleurs |
| ESO | External Secrets Operator : copie les secrets de Vault dans le cluster |
| GitOps | Git est la seule source de vérité, et le cluster s'y aligne automatiquement |
| IP flottante | Adresse du réseau externe d'OpenStack, associée à une adresse interne pour la rendre joignable depuis le réseau de l'IUT |
| PDU | Bandeau de prises de la baie. Les modèles prévus mesurent la consommation, consultable par le réseau |
| PRA | Plan de reprise d'activité |
| PUE | Rapport entre l'énergie consommée par la salle et celle des équipements informatiques. 1,5 veut dire 50 % de plus pour la climatisation et les pertes |
| RPO, RTO | Perte de données maximale acceptée, durée de remise en service maximale |
| Secrets de bootstrap | Secrets nécessaires avant que Vault existe, ou après sa perte (section 7.9) |
| Spike | Essai court qui vérifie un point technique avant de s'engager |
| Unseal | Déverrouillage de Vault après un démarrage |
| VIP | Adresse IP virtuelle portée par un des control planes et reprise automatiquement par un autre en cas de panne |
| VLAN | Réseau virtuel : plusieurs réseaux séparés sur les mêmes switchs |

# 19. Validation

Les annexes A à J (document "Cahier des charges Koy v0.1 Annexes") font partie du cahier des charges. La validation porte sur les deux documents. En cas de contradiction entre eux, les annexes l'emportent.

| Partie | Nom | Date | Décision | Signature |
|---|---|---|---|---|
| Client, Kubenstein Inc | Cyril Lopez, directeur technique | | Validé / Validé avec réserves / Refusé | |
| VARP, Product Owner | Valentin Malot | | | |
| VARP, Scrum Master | Pierre Urtado | | | |

Un mail de validation du client vaut signature.


# 20. Sources

* [BdC] Bon de commande "00-Bon de Commande.pdf" (relu le 27/11/2026).
* [Scénario] Hypothèses de contexte communiquées oralement (client de la taille d'Onyxia, serveurs neufs installés chez lui, salle qui a déjà la fibre et la climatisation, serveurs actuels pas assez puissants), absentes du bon de commande et à confirmer par écrit (Q2).
* Dépôt et issues : https://github.com/frver0x/RT3-SAE5D03-KUBERNETES.

Les autres sources et la liste complète des points non vérifiés sont dans l'annexe J. Les principaux points non vérifiés à ce jour : l'installation réelle de Kubernetes 1.37.3, la compatibilité avec 1.38, plusieurs versions de la section 7.6, les quotas OpenStack, le passage du trafic de la VIP et de MetalLB, la joignabilité des IP flottantes depuis la salle de démo, l'autonomie réelle de l'onduleur, le montant du raccordement électrique, le délai de livraison du matériel et les heures réellement disponibles en période asynchrone.

# 21. Questions au client

**Versions et périmètre**

* **Q1.** "v1.3" veut-il bien dire Kubernetes 1.30 ? Cette version et la 1.31 ne reçoivent plus de correctifs de sécurité. Acceptez-vous par écrit, au même prix, l'installation de 1.37.3, puis l'upgrade en 1.38 en janvier si les composants suivent, sinon au dernier patch de 1.37 ? Si le spike montre un blocage, acceptez-vous l'installation de 1.36.7, puis l'upgrade en 1.37 si le blocage est levé, sinon au dernier patch de 1.36 (section 7.6) ?
* **Q2.** Le scénario "serveurs neufs, taille Onyxia" n'est pas écrit dans le bon de commande : pouvez-vous le confirmer par écrit ? Validez-vous que les jalons J1 à J4 sont livrés sur VM, sur l'OpenStack de l'IUT seul et sans plateforme de secours (risque R22), et que le matériel est une proposition chiffrée ? Pour le matériel : confirmez-vous qu'il sera installé chez vous, que la salle a déjà la fibre et la climatisation, et que vos serveurs actuels ne sont pas réutilisés ?
* **Q3.** Validez-vous que VARP fournit et choisit tout le réseau du projet sur l'OpenStack de l'IUT : réseau et sous-réseau, routeur vers le réseau externe, plages de la VIP et de MetalLB, résolveurs DNS des VM, IP flottantes (section 7.3) ? Validez-vous aussi des noms en local, dans la zone `koy.internal` servie par notre DNS hors cluster, et des certificats émis par une autorité interne gérée par cert-manager, sans certificat signé publiquement (section 7.10) ? Les postes de démo devront utiliser ce DNS et importer le certificat de l'autorité : est-ce possible sur vos postes ?

**Migration**

* **Q4.** Pouvez-vous fournir un export de la source EKS (sauvegarde Velero, manifestes, liste des buckets et des secrets) ? Sinon, validez-vous notre cluster "eks-sim" comme source ?
* **Q5.** Quelle est la volumétrie réelle : nombre d'utilisateurs, pic de sessions simultanées, types d'instances EKS, taille des volumes EBS et des buckets S3, croissance mensuelle ? Pouvez-vous aussi nous transmettre vos factures AWS actuelles (section 17.3) ?
* **Q6.** Faut-il migrer aussi les données (volumes, buckets) et les images ECR ? Quelle fenêtre de coupure est acceptable pour la bascule ?

**Exploitation et sécurité**

* **Q7.** Quels RPO, RTO et durée de rétention pour les sauvegardes ? Une copie hors site est-elle exigée, et pouvez-vous fournir un S3 externe ?
* **Q8.** Le bon de commande parle d'un "système de Vault/Secret" : HashiCorp Vault vous convient-il ? Acceptez-vous l'exception des secrets de bootstrap sous ansible-vault (section 7.9) ? Voulez-vous détenir une part d'unseal ?
* **Q9.** Qu'attendez-vous exactement dans la "documentation de la configuration des control planes" : chiffrement d'etcd, certificats, droits d'accès ?
* **Q10.** Quels indicateurs voulez-vous sur le dashboard Grafana, en plus des panneaux minimaux du TR-07 ? Sur quel canal recevoir les alertes ?
* **Q11.** Pour l'upgrade de Kubernetes : une coupure de service est-elle tolérée ? L'upgrade doit-il se faire en direct pendant la démo ou avec des preuves ?

**Projet et livraison**

* **Q12.** La méthode hybride (Scrum pendant les sprints, Kanban pendant la période asynchrone) vous convient-elle ? Souhaitez-vous un accès au board pour vos contrôles ? La définition d'un écart (section 10.8) vous convient-elle ?
* **Q13.** Le dépôt GitHub du projet est public et vous est remis avec les livrables. Il contient aussi le cahier des charges, le devis et les contrats, donc les prix. Cela vous convient-il ?
* **Q14.** Validez-vous les ajouts hors bon de commande inclus dans le socle (OpenTofu, Ansible, kube-vip, ESO, cert-manager, Gateway API, metrics-server, alertes minimales, DNS local) ? La règle "Helm ou Operator" s'applique-t-elle aussi à eux ?
* **Q15.** Quelles options retenez-vous : matériel en socle 3 + 6 ou variante 3 + 3, puis mise en service de Koy sur ce matériel ? Prenez-vous l'abonnement de maintenance, et dans quelle formule (Souple ou Engagement, contrat CTR-MAI-2026-001) ? Les conditions de la section 17.4 vous conviennent-elles ?
* **Q16.** Quel format de rendu attendez-vous (MkDocs, PDF) ? Quels sont vos critères d'acceptation ? La démonstration finale (J4) est prévue le 29/01/2027 : quels horaire, durée et déroulé attendez-vous ?
* **Q17.** Avez-vous besoin de GPU ? Si oui, combien, et pour quels usages ?

**Matériel de production.** Si vous retenez le matériel, nous vous enverrons un questionnaire sur la salle d'hébergement (fibre et réseau, électricité, froid, bâtiment et livraison, emplacement du serveur de sauvegarde, règles de nommage), dont les réponses fixeront les derniers choix avant la commande ferme : modules optiques, plages d'adresses de production et raccordement électrique.

