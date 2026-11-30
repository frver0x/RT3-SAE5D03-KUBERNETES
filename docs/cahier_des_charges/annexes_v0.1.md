# Cahier des charges Koy : annexes

**Détail du cahier des charges v0.1**

| | |
|---|---|
| Projet | Koy (SAE5D03 DevCloud, BUT R&T 3e année, RT3 FISA, IUT Béziers) |
| Émetteur | VARP (Pierre Urtado, Valentin Malot, Alexandre, Romain) |
| Client | Kubenstein Inc (Cyril Lopez, directeur technique) |
| Référence | Bon de commande "00-Bon de Commande.pdf" |
| Dépôt | https://github.com/frver0x/RT3-SAE5D03-KUBERNETES |
| Board | https://github.com/users/frver0x/projects/2 |
| Document principal | "Cahier des charges Koy v0.1" |
| Statut | v0.1, à valider au RDV client du 30/11/2026 |
| Date | 30/11/2026 |

## Lecture des annexes

Ces annexes font partie du cahier des charges. Les titres gardent les numéros de section du document principal : "section 7.3" désigne le résumé dans le document principal et le détail dans l'annexe D. Les sections 3, 11, 12.1, 16, 17, 19 et 21, ainsi que 1.1, 2.1, 2.3, 10.3, 10.4, 10.5, 10.8 et 14.2, sont complètes dans le document principal.

## Sommaire

| Annexe | Contenu | Sections |
|---|---|---|
| A | Contexte, contraintes et décisions | Sections 1, 2, 4 |
| B | Traçabilité et plan de tests | Sections 5, 14 |
| C | Ajouts priorisés (MoSCoW) | Section 6 |
| D | Architecture cible | Section 7 |
| E | Dimensionnement et matériel | Section 8 |
| F | Plan de migration EKS | Section 9 |
| G | Organisation, déroulé et livrables | Sections 10, 12.2, 13 |
| H | Registre des risques | Section 15 |
| I | Glossaire | Section 18 |
| J | Sources et points non vérifiés | Section 20 |

# Annexe A. Contexte, contraintes et décisions (sections 1, 2, 4)

## 1.2 Kubenstein Inc

Le bon de commande ne décrit ni la taille du client ni son matériel. Selon les hypothèses de contexte communiquées oralement [Scénario], Kubenstein exploite aujourd'hui sur AWS EKS une plateforme de la taille d'Onyxia. Onyxia est le datalab open source de l'INSEE ; son instance publique s'appelle SSP Cloud (https://www.onyxia.sh/). Concrètement, c'est :

* des services de data science lancés à la demande par les utilisateurs (Jupyter, RStudio, VSCode) ;
* un stockage objet S3 pour les données ;
* de l'authentification centralisée (OIDC) et un coffre à secrets ;
* de nombreux utilisateurs, chacun dans son propre espace isolé.

Pour donner un ordre de grandeur, le SSP Cloud tourne sur environ 20 serveurs, avec 10 To de RAM, 1 100 processeurs, 34 GPU et 150 To de stockage, pour environ 1 000 utilisateurs uniques par mois (source : INSEE, document de travail M2025/05, juillet 2025, https://www.insee.fr/fr/statistiques/8614378). Ces chiffres servent de base au dimensionnement du matériel proposé (section 8).

## 2.2 Situation actuelle

Sur EKS, une partie de la plateforme repose sur des services AWS qui n'existeront plus après la migration. Chacun doit avoir un remplaçant :

| Service AWS actuel | Remplaçant dans Koy |
|---|---|
| Plan de contrôle géré EKS | kubeadm, 3 control planes, etcd intégré, adresse virtuelle (VIP) kube-vip |
| VPC, sous-réseaux, passerelles Internet et NAT | En recette : réseau, sous-réseau et routeur OpenStack créés par OpenTofu, IP flottantes. En production : VLAN (section 7.3) |
| VPC CNI, Security Groups for Pods | Cilium et CiliumNetworkPolicy |
| ELB (NLB, CLB) | MetalLB |
| ALB Ingress Controller | Gateway API portée par Cilium |
| ACM (certificats) | cert-manager et une autorité de certification interne |
| Route 53 (DNS) | DNS local de la zone `koy.internal` (dnsmasq hors cluster) ; CoreDNS dans le cluster |
| EBS (blocs), EFS (fichiers) | Rook-Ceph : RBD pour les blocs, CephFS pour les fichiers |
| S3 | Ceph RGW (S3 compatible) |
| Secrets Manager, SSM, IAM/IRSA | Vault et External Secrets Operator |
| KMS (chiffrement des Secrets) | Chiffrement des Secrets dans etcd, clé gardée hors de Git |
| ECR | GHCR |
| CloudWatch | Prometheus, Grafana, Alertmanager (les logs centralisés ne sont pas compris) |
| AWS Backup, snapshots EBS | Velero, snapshots etcd, snapshots Vault |
| Cluster Autoscaler, Karpenter | Capacité fixe dimensionnée et HPA (metrics-server, AJ-18) |

Le détail par manifeste et le responsable de chaque ligne sont en section 9.3.

## 4.1 Contraintes imposées par le client

Source : bon de commande [BdC]. Les citations entre guillemets sont exactes.

| Thème | Contrainte |
|---|---|
| Installation | kubeadm. "Version de Kubernetes : v1.3", que nous comprenons comme 1.30, puisque l'upgrade demandé vise 1.31 (à confirmer, question Q1). Nous proposons 1.37.3 à la place |
| Phase de validation | 1 control plane et 1 worker |
| Cible | 3 control planes, 3 workers, "ETCD intégré pour assurer la résilience" |
| Briques imposées | Cilium, MetalLB, Rook-Ceph, ArgoCD, Prometheus et Grafana, Velero, gestion des secrets par un Vault |
| Gestion de projet | "Gestion de projet Agile", "Scrum ou Kanban ?", "Aucune action ne doit être commencée si elle n'est pas planifiée", "Un contrôle qualité entre le board kanban/Srum et la réalité peut être effectué à tout moment et doit donc correspondre" |
| Code | "L'installation doit être redéployable à tout moment." Code, configuration et scripts versionnés sur GitHub |
| Installation des composants | "Tous les composants doivent si possible être installé via un Operator ou par Helm, vous devrez justifier votre choix." |
| Configuration | "Vous ne devez pas appliquer de configuration sans passer par un fichier yaml" |
| Secrets | "Aucune information confidentielle ne doit apparaître directement dans les fichiers YAML." "Toutes les informations sensibles doivent être gérées via un système de Vault/Secret." Livrable : "Gestion des secrets via un Vault". Nous retenons HashiCorp Vault (à confirmer, Q8) |
| Upgrade | Documenter l'upgrade en 1.31 et "faire l'upgrade afin de valider cette documentation" |

## 4.2 Décisions de l'équipe

Chaque décision fait l'objet d'un ADR court dans `docs/adr/` (contexte, options, choix, conséquences).

| ID | Décision | Justification |
|---|---|---|
| ADR-0001 | Méthode hybride : Scrum pendant les 3 sprints en présentiel, Kanban avec limite de travail en cours pendant la période asynchrone | Le bon de commande laisse le choix. Du 07/12 au 15/01, l'équipe n'a pas de créneau commun [QFQ v2] : un sprint à engagement fixe n'a pas de sens |
| ADR-0002 | OpenTofu pour créer le réseau OpenStack et les VM, Ansible pour préparer les noeuds et la VM S3, puis lancer kubeadm | L'infrastructure est déclarative et rejouable. Les scripts shell servent au 1+1 du J1 et au bootstrap documenté. Au J2, Ansible remplace ceux du 1+1 |
| ADR-0003 | VIP de l'API server avec kube-vip dès le cluster 1+1 | On ne peut pas changer facilement le `controlPlaneEndpoint` après `kubeadm init`. Erreur fréquente : un endpoint pointé sur un seul control plane donne une fausse HA [Ancien] |
| ADR-0004 | Cilium en remplacement de kube-proxy, avec la Gateway API | ingress-nginx a été retiré en mars 2026 (https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/). Cilium fournit déjà la Gateway API |
| ADR-0005 | ArgoCD en mode "app-of-apps" avec des vagues de synchronisation | Un seul point d'entrée, et un ordre de déploiement explicite |
| ADR-0006 | External Secrets Operator branché sur Vault | Git ne contient que des références (`ExternalSecret`), jamais de valeurs. Cela reste compatible avec GitOps |
| ADR-0007 | Sauvegardes sur un stockage S3 hors du cluster | Sauvegarder dans le Ceph qu'on protège ne protège de rien |
| ADR-0008 | Aucun chart ni image Bitnami | Plus de mises à jour sur docker.io/bitnami depuis le 28/08/2025 (https://community.broadcom.com/blogs/beltran-rueda-borrego/2025/08/18/how-to-prepare-for-the-bitnami-changes-coming-soon) |
| ADR-0009 | Toutes les versions (Kubernetes, charts, images) sont épinglées dans une matrice versionnée | Une version non figée peut changer sans prévenir et ne plus correspondre à la version de Kubernetes installée (section 7.6) |
| ADR-0010 à ADR-0021 | Un ADR "Helm ou Operator" par ligne du tableau 7.5 (numéro indiqué dans le tableau) | Exigence EX-23 |
| ADR-0024 | Méthode de gestion des secrets de bootstrap (ansible-vault) | Ces secrets existent avant Vault ou doivent survivre à sa perte (section 7.9) |
| ADR-0025 | Recette sur l'OpenStack de l'IUT seul, sans plateforme de secours. VARP y crée tout le réseau avec OpenTofu : réseau et sous-réseau, routeur vers le réseau externe, ports, groupes de sécurité, IP flottantes. Romain en choisit les valeurs au plus tard le 01/12 (section 7.3) | Une seule plateforme et un seul provider OpenTofu à maîtriser. Le réseau se recrée depuis Git, comme les VM. Risque accepté : R22 |
| ADR-0026 | Noms en local : zone `koy.internal`, servie par dnsmasq sur la VM S3, hors cluster. CoreDNS reste le DNS du cluster | Pas besoin de domaine public pour la recette. Le DNS ne dépend pas du cluster qu'il sert. Les postes de démo doivent l'utiliser (section 7.10) |
| ADR-0027 | Certificats émis par une autorité de certification interne gérée par cert-manager, sans certificat signé publiquement | Un nom en `.internal` ne peut pas recevoir de certificat public. Le certificat de l'autorité est à importer sur les postes de démo (section 7.10) |
| ADR-0028 | Réseau de Ceph (Rook) : réseau de l'hôte ou des pods, réplication séparée ou non. Si la production sépare la réplication, la recette reçoit un second réseau OpenStack, sans routeur, sur les 3 workers | Ce réglage de Rook ne peut plus changer après le premier déploiement : il est choisi avant, et la recette teste la configuration de la production (section 7.3) |

## 4.3 Points de vigilance

1. **Version de Kubernetes.** Les versions 1.30 et 1.31 ne reçoivent plus de correctifs de sécurité depuis 2025. La version stable actuelle est 1.37 (https://endoflife.date/kubernetes). Nous proposons d'installer 1.37.3, maintenue jusqu'au 28/10/2027, puis de faire l'upgrade en 1.38 en janvier si les composants suivent, sinon au dernier patch de 1.37. Le prix ne change pas. Ce changement par rapport au bon de commande demande votre accord écrit (Q1).
   * Vérifié le 30/11/2026 : le dépôt `https://pkgs.k8s.io/core:/stable:/v1.37/rpm/` contient les paquets kubeadm, kubelet et kubectl `1.37.3-150500.1.1`.
   * Non vérifiable à ce jour : la compatibilité des composants avec 1.38 (CRI-O n'a pas encore de paquet 1.38), dont la sortie est prévue le 16/12/2026.
   * Non vérifié : une installation réelle des paquets. Elle sera testée dans une issue "spike" (essai technique court, pour lever un doute avant de s'engager), première tâche du sprint 1, avant la création des VM du 01/12.
2. **Compatibilité des composants.** Cilium et cert-manager ne listent pas encore 1.37. Le chart de Vault est testé sur 1.37, mais l'éditeur ne la supporte pas encore. Les versions sont donc figées. Les composants du cluster 1+1 sont testés au spike, les autres avant leur installation, avec un repli sur 1.36.7 (section 7.6, risque R1).
3. **MinIO.** L'édition communautaire n'a plus d'image Docker officielle depuis octobre 2025 et son dépôt est en maintenance (https://github.com/minio/minio). Le choix du S3 hors cluster se fera par un spike en S1 : Garage, SeaweedFS, image MinIO compilée ou Ceph RGW séparé.
   * Non vérifié : la compatibilité de Velero avec Garage et SeaweedFS.
4. **Promtail** est en fin de vie depuis le 02/03/2026. Il n'est pas utilisé (https://grafana.com/docs/loki/latest/send-data/promtail/).
5. **kube-vip en pod statique avec kubeadm 1.29 ou plus.** Pendant `kubeadm init`, `admin.conf` n'a pas encore les droits nécessaires. Le contournement est documenté par kube-vip (https://kube-vip.io/docs/installation/static/) : utiliser `super-admin.conf` pendant l'init, puis revenir à `admin.conf`. `kubeadm init` crée ce fichier sur le premier CP ; les CP qui rejoignent ensuite utilisent `admin.conf`. La procédure est écrite dans le playbook et vérifiée dans le spike J1 (risque R19).
6. **Matériel.** Un serveur commandé n'est pas livré tout de suite : nous retenons l'hypothèse de 4 semaines de livraison, plus les fêtes de fin d'année, plus 1 semaine d'installation. C'est pourquoi tous les jalons sont tenus sur VM (section 8.8, risque R18).
7. **Une seule plateforme de recette, un réseau qui filtre.** Tous les jalons sont livrés sur l'OpenStack de l'IUT, sans plateforme de secours : une panne longue pendant un jalon retarderait le projet (risque R22). Par défaut, OpenStack bloque aussi le trafic d'une adresse qu'il n'a pas donnée à la VM : la VIP et les IP de MetalLB doivent être autorisées sur les ports des noeuds. La documentation de MetalLB demande de désactiver cette protection sur toutes les VM du cluster ; VARP veut la garder active. Ce point reste à prouver au spike, avant `kubeadm init` (section 7.3, risque R23).

# Annexe B. Traçabilité et plan de tests (sections 5, 14)

Chaque ligne du bon de commande a un identifiant EX-xx. La matrice relie chaque exigence à sa solution, au livrable, au test de recette (TR-xx, section 14), au responsable et au jalon. L'arborescence du dépôt est la suivante : `infra/`, `cluster/`, `platform/{network,storage,vault,monitoring,backup}/`, `gitops/`, `docs/`, `tools/`, `tests/`, `.github/`.

## 5.1 Contexte et validation initiale

| ID | Exigence [BdC] | Solution | Livrable | Recette | Resp. | Jalon |
|---|---|---|---|---|---|---|
| EX-01 | Migrer les ressources Kubernetes d'EKS vers une solution hébergée | Méthode en 7 phases (section 9), overlay `onprem`, Gateway API et cert-manager à la place de l'ALB et d'ACM, Velero pour l'état, rclone pour S3 | `docs/migration/`, `gitops/overlays/onprem/` | TR-15 : répétition chronométrée, 100 % des tests de non-régression verts | Pierre | J3 (répétitions), J4 (démo) |
| EX-02 | Infrastructure redéployable grâce à l'IaC | OpenTofu, Ansible, ArgoCD | `infra/`, `cluster/ansible/` | TR-10 | Alexandre | J2 |
| EX-03 | Version intermédiaire 1 CP + 1 worker | kubeadm avec VIP dès le départ | `cluster/kubeadm-config.yaml` | TR-01 : 2 noeuds Ready | Alexandre | J1 |
| EX-04 | Installation avec kubeadm | `ClusterConfiguration` et `InitConfiguration` versionnées | `cluster/kubeadm-config.yaml` | TR-01 | Alexandre | J1 |
| EX-05 | Kubernetes "v1.3" (1.30), remplacé par 1.37.3 si vous l'acceptez (Q1) | 1.37.3 épinglée (section 7.6), paquets bloqués avec `dnf versionlock` | `docs/versions.md` | TR-01 : `kubectl version` | Alexandre | J1 |

## 5.2 Infrastructure cible

| ID | Exigence [BdC] | Solution | Livrable | Recette | Resp. | Jalon |
|---|---|---|---|---|---|---|
| EX-06 | 3 control planes | `kubeadm join --control-plane` derrière la VIP kube-vip | Playbook `cluster/ansible/` | TR-02 : un CP coupé, l'API répond toujours | Alexandre | J2 |
| EX-07 | 3 workers | `kubeadm join` | Playbook | TR-02 : 3 workers Ready | Alexandre | J2 |
| EX-08 | etcd intégré | etcd empilé sur les 3 CP, disque dédié en production | `kubeadm-config.yaml` | TR-02 : 3 membres, quorum tenu avec un CP en panne | Alexandre | J2 |
| EX-09 | CNI Cilium | Chart Helm officiel, remplacement de kube-proxy, Hubble | `platform/network/cilium/values.yaml` | TR-03 : `cilium status` et `cilium connectivity test` | Romain | J1 |
| EX-10 | MetalLB | Chart Helm, `IPAddressPool` et `L2Advertisement` en YAML. Pool pris dans le sous-réseau OpenStack, hors de sa plage d'allocation, et autorisé sur les ports des workers (7.3) | `platform/network/metallb/` | TR-04 : IP du pool joignable depuis le sous-réseau, Gateway joignable depuis un poste de démo par son IP flottante | Romain | J2 |
| EX-11 | Rook-Ceph | Operator installé par Helm (`rook-ceph` puis `rook-ceph-cluster`), RBD par défaut, CephFS et RGW | `platform/storage/` | TR-05 : HEALTH_OK, PVC Bound, volume CephFS partagé, bucket accessible, arrêt d'un OSD sans interruption des I/O | Pierre | J2 |
| EX-12 | CI/CD avec ArgoCD | Chart Helm argo-cd, app-of-apps | `gitops/` | TR-06 | Valentin | J2 |
| EX-13 | Prometheus et Grafana | kube-prometheus-stack (Helm, embarque l'opérateur Prometheus) | `platform/monitoring/` | TR-07 : cibles UP | Romain | J2 |
| EX-14 | Sauvegarde et restauration avec Velero | Chart Helm Velero, plugin S3, sauvegarde des volumes par kopia, cible hors cluster | `platform/backup/` | TR-08 : namespace supprimé puis restauré | Pierre | J2 (restauration prouvée avant le 15/01) |

## 5.3 Gestion de projet

| ID | Exigence [BdC] | Solution | Livrable | Recette | Resp. | Jalon |
|---|---|---|---|---|---|---|
| EX-15 | Gestion de projet agile | Méthode hybride Scrum et Kanban (section 10) | Board, `docs/projet/` | TR-09 | Pierre | J0 |
| EX-16 | Choix Scrum ou Kanban | ADR-0001 | `docs/adr/0001-methode.md` | TR-09 : ADR présent | Pierre | J0 |
| EX-17 | Aucune action non planifiée | Une issue existe avant tout commit, PR "Closes #x", contrôle CI "la PR référence une issue" (AJ-20), `main` protégée, exception documentée pour les tâches sans code (10.5) | `.github/` (modèles d'issue et de PR, workflow de contrôle) | TR-09 : aucun écart au sens de la section 10.8 | Pierre | Permanent, dès le 29/11 |
| EX-18 | Board conforme à la réalité à tout moment | Mise à jour au daily, audit chaque vendredi par le Scrum Master avec un script de comparaison des dates, accès au board pour le client | Board, script `tools/board-audit`, CR d'audit | TR-09 : contrôle surprise, zéro écart au sens de la section 10.8 | Pierre | Permanent, dès le 29/11 |

## 5.4 Redéploiement, Helm et YAML

| ID | Exigence [BdC] | Solution | Livrable | Recette | Resp. | Jalon |
|---|---|---|---|---|---|---|
| EX-19 | Redéployable à tout moment | Test de reconstruction complet, chronométré, rejoué par une personne extérieure à l'équipe ou, à défaut, par le membre le moins impliqué | `docs/recette/reconstruction.md` | TR-10 | Alexandre | J2 |
| EX-20 | Code, configuration et scripts versionnés sur GitHub | Tout dans le dépôt, rien sur les postes (sauf les secrets de bootstrap, section 7.9) | Dépôt | TR-10 : aucun fichier hors dépôt utilisé, hors secrets de bootstrap documentés | Valentin | Permanent |
| EX-21 | Intégration à ArgoCD | Tout ce qui vient après le bootstrap est géré par ArgoCD | `gitops/apps/` | TR-06 | Valentin | J2 |
| EX-22 | Helm ou Operator pour chaque composant | Tableau en section 7.5 | `docs/composants.md` | TR-11 | Valentin (revue), chaque porteur | J2 |
| EX-23 | Justifier Helm ou Operator | Un ADR par ligne du tableau 7.5 (ADR-0010 à ADR-0021) | `docs/adr/` | TR-11 | Chaque porteur | J2 |
| EX-24 | Jamais de configuration sans YAML | Règle inscrite dans la DoD, ArgoCD avec `selfHeal` qui annule toute modification manuelle | DoD, `gitops/` | TR-06 : écart ArgoCD vide | Valentin | Permanent |
| EX-25 | YAML personnalisés sauvegardés sur GitHub | Values et manifestes dans `platform/` | Dépôt | TR-06 | Valentin | Permanent |

## 5.5 Secrets

| ID | Exigence [BdC] | Solution | Livrable | Recette | Resp. | Jalon |
|---|---|---|---|---|---|---|
| EX-26 | Aucune information confidentielle dans les YAML | `ExternalSecret` seulement, gitleaks en pre-commit et en CI bloquante | `.pre-commit-config.yaml`, `.github/workflows/` | TR-12 : gitleaks vert sur tout l'historique | Pierre | S1 (gitleaks), J2 |
| EX-27 | Secrets gérés par un Vault | Vault en HA (stockage Raft), auth Kubernetes, External Secrets Operator. Exception justifiée pour les secrets de bootstrap (section 7.9, ADR-0024) | `platform/vault/` | TR-12 : Vault descellé, `ExternalSecret` en `SecretSynced` | Pierre | J2 |

## 5.6 Livrables

| ID | Exigence [BdC] | Solution | Livrable | Recette | Resp. | Jalon |
|---|---|---|---|---|---|---|
| EX-28 | Dépôt accessible au client et aux équipes | Dépôt public, remis au client avec les livrables (Q13) | Dépôt | TR-13 | Valentin | J0 |
| EX-29 | Guide d'installation détaillé | Site MkDocs | `docs/installation/` | TR-10 : rejoué sans aide orale par une personne extérieure à l'équipe, à défaut par le membre le moins impliqué dans le lot | Valentin (A), tous | J2, finalisé J4 |
| EX-30 | Scripts d'installation kubeadm | Scripts shell pour le 1+1 du J1, repris au J2 en playbooks Ansible idempotents | `infra/sh_setup/` (J1), `cluster/ansible/` (J2) | TR-10 : un second passage ne change rien | Alexandre | J1 (1+1), idempotence J2 |
| EX-31 | Un values.yaml par composant Helm | Un dossier par release, version de chart figée | `platform/` (un `values.yaml` par release) | TR-11 | Chaque porteur | J2 |
| EX-32 | Pipelines ArgoCD | Applications ArgoCD, CI GitHub Actions (lint, gitleaks, contrôle de l'issue liée) | `gitops/`, `.github/workflows/` | TR-06 : une PR mergée est déployée seule | Valentin | J2 |
| EX-33 | Documentation des secrets Vault | Arborescence des chemins, policies, rôles, unseal, rotation, ajout d'un secret, secrets de bootstrap, sans aucune valeur | `docs/securite/vault.md`, `docs/securite/bootstrap.md` | TR-12 (revue de la doc) | Pierre | J2 |
| EX-34 | Documentation de la configuration des control planes | kubeadm, VIP, certificats, etcd, chiffrement des Secrets (et garde de sa clé) | `docs/cluster/control-plane.md` | TR-02, TR-12 | Alexandre | J2 |
| EX-35 | Dashboard Grafana personnalisé | Dashboard "Koy" créé par l'équipe, JSON dans une ConfigMap, panneaux minimaux listés au TR-07 | `platform/monitoring/dashboards/` | TR-07 | Romain | J2 |
| EX-36 | Documenter l'upgrade (1.31 au bon de commande, version cible de la section 7.6 si vous l'acceptez, Q1) | Procédure : snapshot etcd, plan, apply, drain un noeud à la fois, PDB sur Vault, descellement après chaque drain, mise à jour des noeuds. Répétée sur le cluster de test avant l'upgrade réelle | `docs/cluster/upgrade.md` | TR-14 | Alexandre | Répétition 21/01, J3 |
| EX-37 | Réaliser l'upgrade (même version que EX-36) | Playbook d'upgrade (Kubernetes et CRI-O), joué avec les applications en ligne, sonde HTTP continue (AJ-21) | `cluster/ansible/upgrade.yml` | TR-14 : tous les noeuds dans la version cible, sonde continue, `SecretSynced` après chaque noeud | Alexandre | J3 |

## 5.7 Remarques du client

| ID | Exigence [BdC] | Solution | Livrable | Recette | Resp. | Jalon |
|---|---|---|---|---|---|---|
| EX-38 | Fiable, flexible, indépendante du cloud propriétaire | Aucune dépendance AWS dans les manifestes finaux | `gitops/overlays/onprem/` | TR-15 : recherche des annotations `eks.amazonaws.com` et `aws-load-balancer` sans résultat | Pierre | J3 |
| EX-39 | Visibilité claire des modifications via ArgoCD | Historique de synchronisation relié aux commits, notifications ArgoCD | `gitops/` | TR-06 | Valentin | J2 |
| EX-40 | Supervision de la performance et de la disponibilité | Dashboard Koy (charge et état), règles d'alerte minimales (AJ-12) | `platform/monitoring/` | TR-07, TR-17 | Romain | J2 |

## 14.1 Plan de tests

Tous les tests portent sur des exigences du bon de commande ou des ajouts Must.

| TR | Exigences couvertes | Scénario | Résultat attendu |
|---|---|---|---|
| TR-01 | EX-03, 04, 05 | `kubectl get nodes`, `kubectl version`, ConfigMap `kubeadm-config` | 2 noeuds Ready en 1.37.3 (ou 1.36.7, section 7.6) |
| TR-02 | EX-06, 07, 08, 34 | Arrêt d'un CP pendant qu'une requête tourne en boucle sur l'API, puis `etcdctl member list` | 3 CP et 3 workers Ready avant l'arrêt, puis API toujours joignable, 3 membres etcd, quorum tenu |
| TR-03 | EX-09 | `cilium status`, `cilium connectivity test` | Tout est vert |
| TR-04 | EX-10 | Création d'un Service LoadBalancer, appelé depuis une VM du sous-réseau, puis appel de la Gateway (adresse du pool) depuis un poste de démo par son IP flottante | IP prise dans le pool, réponse HTTP dans les deux cas |
| TR-05 | EX-11 | `ceph status`, PVC RBD de test, volume CephFS partagé entre deux pods, bucket RGW, puis arrêt d'un OSD pendant une écriture continue, et redémarrage | HEALTH_OK, PVC Bound, lecture et écriture S3. OSD arrêté : HEALTH_WARN avec des PG dégradés, les I/O continuent. OSD redémarré : retour à HEALTH_OK. La reconstruction automatique vers un autre hôte n'est attendue qu'en production à 6 workers (section 8.3) |
| TR-06 | EX-12, 21, 24, 25, 32, 39 | PR qui modifie une value, merge | Déployée sans intervention, historique ArgoCD relié au commit, aucun écart |
| TR-07 | EX-13, 35, 40 | Cibles Prometheus, ouverture du dashboard Koy | Cibles UP (noeuds, Cilium, Ceph, etcd). Le dashboard Koy contient au minimum : état Ceph, santé etcd (leader, latence), dernière sauvegarde Velero et dernier snapshot etcd, expiration des certificats, Vault scellé ou non, charge et état des noeuds. Aucun dashboard importé tel quel |
| TR-08 | EX-14 | Sauvegarde, suppression d'un namespace avec un PVC, restauration | Namespace et données restaurés à l'identique |
| TR-09 | EX-15 à 18 | Contrôle surprise du board, par le client ou le Scrum Master, avec le script de comparaison | Zéro écart au sens de la section 10.8 |
| TR-10 | EX-02, 19, 20, 29, 30 | Reconstruction complète depuis `git clone`, en suivant seulement le guide, sans aide orale, par une personne extérieure à l'équipe ou, à défaut, par le membre le moins impliqué dans le lot | Cluster fonctionnel, durée relevée, aucun fichier hors dépôt (hors secrets de bootstrap documentés), second passage Ansible sans changement |
| TR-11 | EX-22, 23, 31 | Revue du tableau des composants et des ADR | Chaque release a ses values, une version figée et une justification |
| TR-12 | EX-26, 27, 33, 34 | gitleaks sur tout l'historique, état de Vault et d'ESO, lecture directe d'un Secret dans etcd, revue des documentations des secrets et des control planes | Aucune fuite, Vault descellé, `SecretSynced`, Secret chiffré dans etcd |
| TR-13 | EX-28 | Accès du client au dépôt et au board | Accès confirmé |
| TR-14 | EX-36, 37 | Upgrade en suivant la doc, avec une sonde HTTP continue (AJ-21) | Tous les noeuds dans la version cible de l'upgrade (section 7.6), taux d'erreur mesuré et affiché, Vault descellé et `SecretSynced` après chaque noeud, doc corrigée |
| TR-15 | EX-01, 38 | Migration depuis la source, tests de non-régression (noms `koy.internal` et HTTPS par l'autorité interne compris, depuis un poste de démo), retour arrière | 100 % des tests verts, aucune dépendance AWS, durées relevées |
| TR-16 | AJ-07 | Restauration d'un snapshot etcd sur le cluster de test | Cluster restauré, durée relevée |
| TR-17 | EX-40, AJ-12 | Déclenchement d'une alerte de test pour chacune des 5 règles minimales | Alerte reçue sur le canal choisi (Q10) |
| TR-18 | AJ-16 | Restauration d'un snapshot Raft de Vault | Secrets relus à l'identique |

# Annexe C. Ajouts priorisés (MoSCoW) (section 6)

Les priorités se lisent ainsi :

* **Must** : non écrit dans le bon de commande, mais sans lui une exigence n'est pas réellement remplie ou un test de recette n'a rien sur quoi s'appuyer. Inclus dans le prix du socle.
* **Won't** : écarté pour cette livraison, avec sa justification.

Les efforts sont donnés en heures ; ils sont suivis sur le board (champ Estimate et temps passé).

## 6.1 Must (inclus dans l'engagement)

| ID | Ajout | Pourquoi c'est indispensable | Effort | Resp. | Jalon |
|---|---|---|---|---|---|
| AJ-01 | VIP de l'API server (kube-vip) dès le cluster 1+1 | Sans VIP, la HA d'EX-06 est fausse | 4 h | Alexandre | J1 |
| AJ-02 | Plan d'adressage choisi par VARP sur OpenStack, sans chevauchement (sous-réseau des noeuds, plage d'allocation, VIP, pool MetalLB, pods, services, IP flottantes) | Les pods ne doivent pas partager le réseau des noeuds. Valeurs figées le 01/12 (issues #16 à #18) | 3 h | Romain | J1 |
| AJ-03 | Matrice de versions épinglées, pour 1.37 et la version cible de l'upgrade | Sans elle, l'upgrade du J3 peut échouer (section 7.6) | 3 h | Alexandre | S1 |
| AJ-04 | External Secrets Operator et `ClusterSecretStore` Vault | C'est ce qui rend Vault utilisable en GitOps (EX-26, EX-27) | 8 h | Valentin, Pierre | Async sem. 3 et 4 |
| AJ-05 | gitleaks en pre-commit et en CI bloquante | Preuve automatique d'EX-26. | 2 h | Pierre | S1 |
| AJ-06 | Chiffrement des Secrets dans etcd (`EncryptionConfiguration`), clé hors de Git | Sinon les Secrets sont seulement encodés en base64 dans etcd, donc en clair | 4 h | Alexandre | J2 |
| AJ-07 | Snapshots etcd planifiés et restauration testée | Velero ne sauvegarde pas etcd | 3 h | Pierre (Alexandre en binôme) | Async sem. 3 et 4, test en S2 |
| AJ-08 | Cible de sauvegarde S3 hors du cluster | Une sauvegarde stockée sur le Ceph qu'elle protège ne vaut rien | 6 h | Pierre | S1 (VM), async (Velero) |
| AJ-09 | Source de migration "eks-sim" si le client ne fournit pas d'export | Sans source, EX-01 ne se teste pas (section 9.1) | 3 h | Alexandre, Valentin | S2 |
| AJ-10 | cert-manager et `ClusterIssuer` d'une autorité de certification interne, sans certificat signé publiquement. Clé de l'autorité gardée en secret de bootstrap (7.9), certificat de l'autorité fourni pour les postes de démo | Sans lui, le test "HTTPS valide" d'EX-01 (9.6) n'a pas de base. Il émet aussi les certificats de Vault et d'ArgoCD | 6 h | Romain | Values en S1, déploiement async sem. 1 |
| AJ-11 | Gateway API via Cilium, avec une `HTTPRoute` par interface | La correspondance "ALB devient HTTPRoute" (9.3) de la migration EX-01 en dépend ; ingress-nginx est retiré | 6 h | Romain | S2 (lundi) |
| AJ-12 | Règles d'alerte minimales : Ceph dégradé, certificat qui expire, Vault scellé, sauvegarde en échec, etcd sans leader | Demandées par EX-40 (supervision de la disponibilité). Fusionne les issues #28 à #30 | 8 h | Romain | S2 |
| AJ-16 | Snapshot Raft de Vault planifié vers le S3 hors cluster | Velero ne sauvegarde pas proprement Vault : sans lui, le PRA (7.8) est incomplet (TR-18) | 3 h | Pierre | S2 |
| AJ-18 | metrics-server | `kubectl top` et HPA, promis en 2.2 à la place de l'autoscaling AWS | 1 h | Romain | S2 |
| AJ-20 | CI de qualité : yamllint, helm lint, kubeconform sur la version installée et la version cible de l'upgrade, contrôle "la PR référence une issue" | Exigé par la DoD (10.5) ; preuve automatique d'EX-17 | 4 h | Valentin | S1 |
| AJ-21 | Sonde HTTP continue et annotations Grafana à chaque noeud pendant l'upgrade | Exigée par EX-37 et TR-14 : prouve que l'upgrade n'a pas coupé le service | 3 h | Romain, Alexandre | S2 |
| AJ-23 | DNS local : dnsmasq sur la VM S3, hors cluster, qui sert la zone `koy.internal` (entrée générique vers la Gateway). Configuration dans Git, générée par Ansible depuis les sorties d'OpenTofu | Sans noms, pas de HTTPS valide depuis un poste de démo (9.6, TR-15) ni d'accès aux interfaces par leur nom | 2 h | Romain | Async sem. 1 |

Total : environ 69 h (36 h pour AJ-01 à AJ-09, 33 h pour AJ-10 à AJ-23).

## 6.2 Won't (écartés pour cette livraison)

| Élément | Raison |
|---|---|
| Logs centralisés (Loki et Grafana Alloy), journal d'audit de l'API | Aucune exigence du bon de commande n'en dépend. La supervision et les alertes sont dans le socle |
| Isolation des namespaces entre eux (Pod Security Admission, NetworkPolicies de cloisonnement par défaut, quotas) | Aucune exigence n'en dépend, et une seule application est migrée. Les NetworkPolicies de cette application sont comprises (sections 9.3 et 9.6) |
| Snapshots CSI Ceph | Les sauvegardes passent par Velero, déjà dans le socle |
| Rapport kube-bench | Aucune exigence n'en dépend |
| Contrôle automatique du board | Le script lancé à la main chaque vendredi suffit (10.8) |
| Authentification unique (Keycloak), Hubble UI | Aucune exigence n'en dépend |
| Cluster Autoscaler, Karpenter | Les serveurs sont physiques : il n'y a pas de noeud à créer à la volée |
| Opérateur GPU NVIDIA | Pas de GPU dans le socle. À rouvrir si le client prend l'option GPU |
| Service mesh (Istio, Linkerd), multi-cluster | Hors besoin, coût élevé pour 4 personnes |
| Harbor (registre privé et cache Docker Hub) | 12 h, compatibilité 1.37 non vérifiée. La limite de pull Docker Hub est traitée par des images épinglées et un compte authentifié ou un miroir |
| Kyverno | N'a d'intérêt qu'avec l'isolation des namespaces, écartée. Compatibilité 1.37 non vérifiée : trop de risque pour le gain |
| Trivy Operator | Compatibilité 1.37 non vérifiée. Les vulnérabilités peuvent être scannées en CI sans opérateur |
| Troisième copie de sauvegarde hors site | Dépend d'un S3 externe fourni par le client (Q7). Réalisable par avenant |
| Chiffrement etcd par un plugin KMS Vault | Pas de plugin officiel connu. On garde `aescbc` ou `secretbox`. La copie hors ligne de la clé est la source de vérité, Vault n'en garde qu'une copie de confort (section 7.9) |
| ingress-nginx | Retiré en mars 2026 |
| Charts et images Bitnami | Plus maintenus (ADR-0008) |
| Auto-unseal de Vault | Il faudrait un second Vault ou un KMS cloud. On garde un unseal manuel, documenté, avec une étape de descellement dans le runbook d'upgrade (section 7.7) |
| external-dns | Inutile en recette : la zone `koy.internal` est décrite dans Git et déployée par Ansible sur dnsmasq, avec une entrée générique vers la Gateway (AJ-23) |

# Annexe D. Architecture cible (section 7)

## 7.1 Deux plateformes, un seul code

Le même dépôt déploie deux environnements. Seuls changent de l'un à l'autre le provider OpenTofu et un fichier de valeurs par environnement : adresses, noms d'interfaces, VLAN, MTU, second réseau.

| | Recette (jalons J1 à J4) | Production chiffrée (option) |
|---|---|---|
| Hébergement | VM sur l'OpenStack de l'IUT (issue #1), seule plateforme, sans plateforme de secours (risque R22) | Serveurs neufs fournis et installés par VARP chez le client, dans une salle qui a déjà la fibre et la climatisation [Scénario] |
| Réseau, DNS, certificats | Fournis par VARP : réseau, sous-réseau, routeur et IP flottantes OpenStack créés par OpenTofu (section 7.3), zone locale `koy.internal` et autorité de certification interne (section 7.10) | VLAN de production (section 7.3). DNS et certificats définis avec la mise en production (section 8.8) |
| Noeuds | 3 CP + 3 workers (1 + 1 au J1) | 3 CP + 6 workers recommandés, 3 + 3 en variante conforme au BdC (section 8) |
| Sauvegarde | 1 VM S3 hors cluster | 1 serveur de sauvegarde dédié, idéalement dans une autre salle |
| Calendrier | Du 30/11/2026 au 29/01/2027 | Après la commande ferme du matériel (section 8.8) |

## 7.2 Vue logique

| Couche | Composants |
|---|---|
| Système | CentOS Stream, CRI-O (cgroups gérés par systemd), sans Docker sur les noeuds. SELinux en mode permissif en recette, durcissement à étudier pour la production |
| Cluster | kubeadm 1.37.3 puis version cible de l'upgrade (section 7.6), 3 CP avec etcd empilé, VIP kube-vip, chiffrement des Secrets |
| Réseau | Cilium (remplacement de kube-proxy, NetworkPolicies, Hubble, Gateway API, tunnel VXLAN, réglages en 7.4), MetalLB L2, cert-manager avec une autorité de certification interne, CoreDNS dans le cluster, DNS local `koy.internal` hors cluster (sections 7.3 et 7.10) |
| Stockage | Rook-Ceph : RBD (StorageClass par défaut), CephFS, RGW (S3) |
| GitOps | ArgoCD, app-of-apps, vagues de synchronisation, CI GitHub Actions |
| Secrets | Vault HA (Raft), auth Kubernetes, External Secrets Operator, secrets de bootstrap sous ansible-vault |
| Observabilité | kube-prometheus-stack, metrics-server, dashboard Koy, Alertmanager |
| Sauvegarde | Velero (objets et volumes via kopia), snapshots etcd, snapshot Raft Vault, S3 hors cluster |
| Applications | Application migrée depuis eks-sim |

## 7.3 Réseau et plan d'adressage (règles ; valeurs figées le 01/12 dans les issues #16 à #18)

VARP fournit et choisit tout le réseau du projet sur l'OpenStack de l'IUT. OpenTofu crée le réseau et le sous-réseau Neutron, le routeur relié au réseau externe (accès Internet des VM), les ports, les groupes de sécurité et les IP flottantes. Cette section fixe les règles. Romain choisit les valeurs au plus tard le 01/12 et les note dans les issues #16 à #18.

| Plage ou élément | Rôle | Règle |
|---|---|---|
| Sous-réseau des noeuds | Adresses des CP, des workers et de la VM S3 | Créé par OpenTofu dans un réseau qui appartient au projet. Ne recoupe ni le réseau externe d'OpenStack, ni les réseaux de l'IUT que les VM ou les postes doivent joindre |
| Plage d'allocation du sous-réseau | Adresses données automatiquement par OpenStack (port DHCP, nouvelles VM) | Une seule plage. Elle ne contient ni l'adresse de la passerelle (le routeur), ni les IP fixes des noeuds, ni la VIP, ni le pool MetalLB |
| IP fixes des noeuds | Une par VM | Hors plage d'allocation, fixées par OpenTofu sur le port de chaque VM : le DHCP d'OpenStack lui redonne toujours la même |
| VIP de l'API | Une IP du sous-réseau des noeuds | Réservée par un port OpenStack non attaché, hors plage d'allocation, hors pool MetalLB. Autorisée en adresse unique sur les ports des CP seulement (paires d'adresses autorisées), sinon OpenStack bloque son trafic |
| Pool MetalLB | Une plage /28 du sous-réseau des noeuds (16 adresses) | Hors plage d'allocation, sans chevauchement. La plage entière est autorisée par une seule paire d'adresses sur les ports des workers seulement. L'adresse de la Gateway, qui porte une IP flottante, est réservée par un port OpenStack non attaché et a en plus sa propre paire : certaines versions d'OpenStack n'associent une IP flottante qu'à une adresse écrite seule (à tester au spike). Annonces limitées aux workers et à l'interface du sous-réseau des noeuds (`L2Advertisement`) |
| IP flottantes | Accès depuis le réseau de l'IUT (postes de l'équipe et de démo) | Une par adresse exposée : la Gateway, qui porte HTTP et HTTPS de toutes les applications sur une IP fixe du pool, et la VM S3 (DNS local, rebond SSH). La VIP en plus si les postes d'administration appellent l'API directement. Ressources OpenTofu protégées contre la destruction, car le DNS local pointe dessus |
| Résolveurs DNS des VM | Noms d'Internet pour les noeuds | Indiqués dans le sous-réseau OpenStack (ceux de l'IUT si le DNS public est filtré). Les noeuds ne dépendent pas de la VM S3 pour ces noms |
| Pods | Par exemple 10.244.0.0/16 | Ne recoupe ni le sous-réseau OpenStack, ni le réseau externe, ni la plage des services. Cilium en IPAM `cluster-pool` aligné sur cette plage, en tunnel VXLAN : seules les adresses des noeuds circulent sur le réseau OpenStack |
| Services | Par exemple 10.96.0.0/12 (valeur par défaut de kubeadm) | Ne recoupe aucune des plages ci-dessus |

**Sécurité des ports.** Elle reste active sur tous les ports. La VIP et les IP du pool passent par les paires d'adresses autorisées, jamais par une paire 0.0.0.0/0. La documentation de MetalLB ne décrit pas ce montage : elle demande de désactiver la protection d'OpenStack sur toutes les VM du cluster. Il reste donc à prouver au spike, avant `kubeadm init` : une adresse de test posée sur une VM est jointe depuis une autre VM et par une IP flottante, puis déplacée vers une autre VM. Le spike vérifie aussi comment donner à la Gateway une IP fixe du pool : la documentation de Cilium ne le décrit qu'avec son propre IPAM, coupé ici (section 7.4). Si OpenStack refuse ce montage, VARP applique le repli du risque R23.

**Groupes de sécurité.** Entre les noeuds, tout le trafic est permis par une règle dont la source est le groupe des noeuds (API, etcd, kubelet, VXLAN 8472/udp, santé de Cilium 4240/tcp, MetalLB 7946 en tcp et udp). Depuis l'extérieur, seules les plages des postes de l'équipe et de démo sont admises : 6443/tcp vers les CP, 80 et 443/tcp vers les workers, 53 en udp et tcp et 22/tcp vers la VM S3. L'API S3 de la VM S3 n'est ouverte qu'aux noeuds. Aucune source 0.0.0.0/0 en entrée sans décision écrite.

**MTU.** OpenStack fixe la MTU de son réseau, souvent inférieure à 1500, et la transmet aux VM. Elle n'est jamais forcée, ni dans les VM ni dans Cilium, qui la détecte. Elle est contrôlée au J1.

**Second réseau des workers.** Si la configuration de Rook retenue pour la production sépare le réseau de réplication de Ceph, VARP ajoute sur la recette un second réseau OpenStack, sans routeur, relié aux 3 workers seuls, pour y tester la même configuration. Le réglage réseau de Rook ne peut plus changer après le premier déploiement : le choix est fait par ADR (ADR-0028) avant de déployer Rook.

**Production (option matériel).** Le réseau de production est découpé en VLAN. Les numéros de VLAN sont indicatifs : nous reprenons les vôtres si vous en imposez. Les plages d'adresses de production sont choisies avec vous avant la mise en service, à partir du questionnaire sur la salle (section 21). Elles suivent la même règle qu'en recette : aucune plage n'en recoupe une autre, ni l'un de vos réseaux, y compris vos VPN et le VPC AWS de la source EKS.

| VLAN | Rôle | Passerelle | MTU |
|---|---|---|---|
| 10 | Administration : iLO et IPMI des serveurs, PDU, onduleur, gestion des switchs | Votre routeur | 1500 |
| 20 | Kubernetes et Ceph public : adresses des noeuds, VIP de l'API, pool MetalLB | Adresse partagée par les deux switchs (VRRP) | 1500 |
| 30 | Réplication Ceph, entre workers seulement | Aucune, ce réseau n'est pas routé | 9000 |
| 40 | Liaison avec votre réseau | Votre routeur | 1500 |
| 99 | Synchronisation entre les deux switchs | Aucune | 1500 |

* Les serveurs sont branchés en accès simple, sans étiquette de VLAN : leur premier agrégat est dans le VLAN 20, le second dans le VLAN 30. Les control planes et le serveur de sauvegarde n'ont que le premier agrégat.
* Le VLAN 30 utilise des trames de 9000 octets pour accélérer la réplication. Le VLAN 20 reste à 1500, car il échange avec votre réseau.
* Les plages des pods et des services sont les mêmes qu'en recette (tableau ci-dessus).

## 7.4 Ordre de démarrage (bootstrap)

L'ordre résout le problème de la poule et de l'oeuf : ArgoCD a besoin de secrets, et Vault a besoin de stockage.

| Étape | Action | Méthode |
|---|---|---|
| 1 | Créer le réseau OpenStack et les VM, préparer les noeuds et la VM S3 (cible de sauvegarde, dnsmasq), déposer les secrets de bootstrap (section 7.9), puis `kubeadm init` avec la VIP et sans kube-proxy (`skipPhases: [addon/kube-proxy]`) | OpenTofu, Ansible, YAML kubeadm, ansible-vault |
| 2 | Appliquer les CRD Gateway API v1.6.3, puis installer Cilium | Script de bootstrap pour les CRD (fichier YAML versionné, ADR-0021), puis Helm, une seule fois. La documentation de Cilium demande qu'elles soient installées avant lui. ArgoCD reprend ensuite les CRD et Cilium |
| 3 | Installer ArgoCD, puis charger la clé de l'autorité interne dans un Secret du namespace de cert-manager (section 7.9) | Helm, une seule fois, puis ArgoCD se gère lui-même. Le Secret est créé par le script de bootstrap, avant l'installation de cert-manager par ArgoCD. Le dépôt est public : aucun identifiant n'est nécessaire pour le lire. S'il passe en privé (Q13), la clé de lecture du dépôt est un secret de bootstrap (section 7.9) |
| 4 | Vague -2 : reprise des CRD Gateway API appliquées à l'étape 2 | ArgoCD |
| 5 | Vague -1 : MetalLB, cert-manager (intégration Gateway API activée) et l'autorité de certification interne | ArgoCD |
| 6 | Vague 0 : opérateur Rook puis cluster Ceph | ArgoCD |
| 7 | Vague 1 : Vault (unseal manuel documenté), puis External Secrets Operator | ArgoCD |
| 8 | Vague 2 : monitoring, metrics-server, Velero | ArgoCD |
| 9 | Vague 3 : applications (application migrée) | ArgoCD |

Seules les étapes 1 à 3 se font hors d'ArgoCD. Elles sont scriptées et documentées dans le guide d'installation.

**Réglages de Cilium**, dans les values versionnées :
* remplacement de kube-proxy (`kubeProxyReplacement: true`), avec `k8sServiceHost` et `k8sServicePort` sur la VIP de l'API : sans kube-proxy, l'agent ne peut pas joindre l'API par son ClusterIP ;
* IPAM `cluster-pool`, avec `clusterPoolIPv4PodCIDRList` sur la plage des pods (7.3) : la valeur par défaut, 10.0.0.0/8, recouvre la plage des services ;
* tunnel VXLAN (valeur par défaut), MTU détectée par Cilium et jamais forcée ;
* annonces L2 de Cilium coupées (`l2announcements.enabled: false`), `defaultLBServiceIPAM: none` et aucun `CiliumLoadBalancerIPPool` : MetalLB est seul à attribuer et à annoncer les IP LoadBalancer ;
* Gateway API activée (`gatewayAPI.enabled: true`) ;
* interfaces (`devices`) fixées dans le fichier de valeurs de chaque environnement : l'interface du sous-réseau des noeuds en recette, `bond0` en production ;
* 2 réplicas de l'opérateur Cilium.

**Reprise de Cilium par ArgoCD.** Une application ArgoCD reprend ensuite Cilium avec le même chart, la même version et les mêmes values : ArgoCD génère lui-même les manifestes et les applique. Pour ne pas afficher un écart permanent, il ignore les objets `CiliumIdentity` (exclusion de ressource) et les certificats de Hubble que Cilium régénère (`ignoreDifferences` sur `hubble-ca-cert`, `hubble-server-certs` et `hubble-relay-client-certs`), comme le demande la documentation de Cilium.

## 7.5 Helm ou Operator, composant par composant (EX-22, EX-23)

| ADR | Composant | Méthode | Justification |
|---|---|---|---|
| 0010 | kubeadm, CRI-O, kube-vip | Scripts shell au J1, Ansible au J2, pod statique pour kube-vip | Le cluster n'existe pas encore : Helm est impossible à ce stade. Exception justifiée |
| 0011 | Cilium | Helm (chart officiel) | Le chart embarque cilium-operator. C'est la méthode documentée par le projet |
| 0012 | MetalLB | Helm, plus des CR en YAML | Un composant sans état. Les CR décrivent la configuration |
| 0013 | Rook-Ceph | Operator, installé par Helm | Ceph a un état. L'opérateur gère les OSD, les MON et les upgrades. |
| 0014 | ArgoCD | Helm (argo-helm), version figée | Chart à version figée, contrairement au manifeste de l'URL `stable`, qui peut changer sans prévenir |
| 0015 | kube-prometheus-stack | Helm (embarque prometheus-operator) | Prometheus, Grafana et Alertmanager en une seule release |
| 0016 | metrics-server | Helm (chart kubernetes-sigs) | Chart officiel, une seule release. Le chart 3.14.0 livre 0.9.0 : l'image est fixée en 0.9.1 dans les values |
| 0017 | Vault | Helm (chart HashiCorp) | Il n'existe pas d'opérateur officiel pour le serveur Vault |
| 0018 | External Secrets Operator | Helm (c'est un opérateur) | Réconcilie en continu les secrets à partir de Vault |
| 0019 | cert-manager | Helm | Contrôleur qui émet et renouvelle les certificats de l'autorité interne |
| 0020 | Velero | Helm (chart vmware-tanzu) | Configuration de la cible S3 en values. Le chart officiel livre encore Velero 1.18.2 : la 1.19.0 n'est prise que si un chart officiel la livre (section 7.6) |
| 0021 | CRD Gateway API | YAML versionné (v1.6.3) | Pas de chart officiel. Version alignée sur Cilium 1.20. Appliquées avant Cilium par le script de bootstrap, puis reprises par ArgoCD (7.4) |

Interdit : `helm template` suivi d'un `kubectl apply` à la main. Rien ne suivrait alors la version installée, ni pour l'upgrade ni pour le retour arrière [Ancien]. Cilium et ArgoCD sont installés une fois par `helm install` (section 7.4). Ensuite, tous les charts sont gérés par ArgoCD : il génère lui-même les manifestes à partir du chart, à la version épinglée dans Git, et gère les mises à jour et les retours arrière depuis Git.

## 7.6 Matrice de versions (à épingler dans docs/versions.md)

La colonne "Kubernetes 1.37" reprend la documentation officielle de chaque composant, relevée le 30/11/2026. Chaque version est figée au patch près, sauf la version cible de l'upgrade et Velero. La mention "spike J1" signale une version à confirmer par une installation réelle avant le J1. "Non listée" : 1.37 n'est pas dans les versions annoncées par l'éditeur. "Non nommée" : l'éditeur ne donne qu'une version minimale, que 1.37 dépasse. Dans les deux cas, ce n'est pas une incompatibilité constatée.

| Composant | Version épinglée | Kubernetes 1.37 | Source |
|---|---|---|---|
| Kubernetes | 1.37.3 (paquets `1.37.3-150500.1.1`), spike J1. Repli : 1.36.7 (paquets `1.36.7-150500.1.1`) | Fin de support le 28/10/2027 (1.37) et le 28/06/2027 (1.36) | https://kubernetes.io/releases/patch-releases/ |
| Version cible de l'upgrade | 1.38.x, sinon le dernier patch de 1.37. Avec le repli 1.36.7 : 1.37.x si le blocage est levé, sinon le dernier patch de 1.36 | Sortie de 1.38 prévue le 16/12/2026 | https://github.com/kubernetes/sig-release/tree/master/releases/release-1.38 |
| CRI-O | 1.37.4 (paquet `1.37.4-150500.1.1`), spike J1. Avec le repli 1.36.7 : 1.36.9 | CRI-O suit la version mineure de Kubernetes. Paquets RPM relevés le 30/11/2026 dans le dépôt isv:cri-o:stable. Il passe en 1.38 avec Kubernetes au moment de l'upgrade | https://github.com/cri-o/cri-o/releases |
| kube-vip | 1.3.2, spike J1 | Non listée (aucune matrice publiée) | https://kube-vip.io/docs/installation/static/ |
| Helm | 3.22.1 | Listée : 1.34 à 1.37 | https://helm.sh/docs/v3/topics/version_skew/ |
| Cilium | 1.20.5, spike J1 | Non listée : testé de 1.33 à 1.36. La branche 1.21, qui liste 1.37, est en préversion | https://docs.cilium.io/en/stable/network/kubernetes/compatibility/ |
| CRD Gateway API | v1.6.3 (`standard-install.yaml`) | Version attendue par Cilium 1.20 | https://github.com/kubernetes-sigs/gateway-api/releases/tag/v1.6.3 |
| Rook | 1.21.3 | Listée : 1.32 à 1.37 | https://github.com/rook/rook/blob/v1.21.3/Documentation/Getting-Started/Prerequisites/prerequisites.md |
| Ceph (image) | Tentacle 20.2.4, celle livrée par Rook 1.21.3, à valider sur la recette | Couverte par Rook | https://docs.ceph.com/en/latest/releases/ |
| Argo CD | 3.6.3 | Testé de 1.34 à 1.37 | https://argo-cd.readthedocs.io/en/stable/operator-manual/tested-kubernetes-versions/ |
| cert-manager | 1.21.3 | Non listée : 1.33 à 1.36 | https://cert-manager.io/docs/releases/ |
| kube-prometheus-stack (chart Helm, ADR-0015) | Chart 94.2.2. À ne pas confondre avec kube-prometheus (jsonnet), autre projet | Non nommée : 1.25 et plus | https://github.com/prometheus-community/helm-charts/tree/main/charts/kube-prometheus-stack |
| metrics-server | Chart 3.14.0, image fixée en 0.9.1 | Non nommée : 1.34 et plus | https://github.com/kubernetes-sigs/metrics-server |
| Velero | 1.19.0 avec le plugin AWS 1.15.0, si un chart officiel la livre avant l'installation. Sinon, le chart officiel actuel (Velero 1.18.2) avec le plugin correspondant | Velero 1.19 : testé sur Kubernetes 1.36.5 et 1.37.1. Velero 1.18 : déclaré pour Kubernetes 1.18 et plus, pas testé sur 1.37 | https://github.com/vmware-tanzu/velero |
| External Secrets | 2.15.0 | Listée | https://external-secrets.io/latest/introduction/stability-support/ |
| Vault | chart 0.35.0, image Vault 2.2.2 | Chart testé sur 1.37. La page de support de l'éditeur s'arrête à 1.36 | https://developer.hashicorp.com/vault/docs/deploy/kubernetes/helm |
| MetalLB | 0.16.2 | Non nommée : 1.13 et plus | https://metallb.io/release-notes |

À vérifier avant de figer :
* au spike J1 : l'installation de 1.37.3, CRI-O 1.37.4, kube-vip 1.3.2 et Cilium 1.20.5 avec les CRD v1.6.3 ;
* avant leur installation : cert-manager, Vault, MetalLB, metrics-server et kube-prometheus-stack sur 1.37.3, et le chart de Velero ;
* sur la recette : l'image Ceph Tentacle 20.2.4 ;
* avant la répétition du 21/01 : chaque composant sur 1.38.

Cilium et cert-manager ne listent pas encore 1.37. Le chart de Vault est testé sur 1.37, mais l'éditeur ne la supporte pas encore. C'est le risque R1 (section 15). Le repli sur 1.36.7, que les trois listent, reste possible sans réinstallation jusqu'au `kubeadm init` du 02/12. cert-manager et Vault sont testés après cette date : en cas de blocage, nous changeons la version du composant, ou nous réinstallons le cluster en 1.36.7 avec votre accord.

## 7.7 Gestion des secrets

* **Dans Git**, il n'y a que des `ExternalSecret` (des références), des policies Vault, des rôles et les fichiers ansible-vault chiffrés des secrets de bootstrap (section 7.9). Jamais de valeur en clair.
* **Dans Vault** : un moteur KV v2 avec une arborescence par composant (par exemple `koy/<composant>/<secret>`), une policy par ServiceAccount et l'auth Kubernetes.
* **Unseal** : clés Shamir, avec un seuil de 3 parts sur 5. Les parts 1 à 4 sont confiées chacune à un membre, hors ligne. La part 5 est rangée dans un coffre hors ligne (support chiffré ou enveloppe scellée), avec la copie de la clé de chiffrement etcd ; son emplacement est noté dans un document gardé hors ligne, jamais dans Git. Le PRA indique seulement que cette copie existe. Les parts ne sont jamais affichées dans un terminal enregistré. 
* **Vault pendant l'upgrade et les drains.** Un pod Vault redémarré repart scellé. Si la majorité des pods est scellée, ESO ne peut plus rafraîchir les secrets. Le runbook d'upgrade impose donc :
  * un PodDisruptionBudget sur Vault (`maxUnavailable: 1`) ;
  * un worker drainé à la fois ;
  * après chaque drain, une étape de descellement (3 parts), puis `vault status` ;
  * la vérification que tous les `ExternalSecret` sont en `SecretSynced` avant de passer au noeud suivant.
* **Clé de chiffrement etcd** : voir la section 7.9. La copie hors ligne est la source de vérité.
* **Contrôle** : gitleaks en pre-commit et en CI, plus une recherche de mots-clés à chaque recette.

## 7.8 Sauvegarde (règle 3-2-1)

| Copie | Contenu | Support | Statut |
|---|---|---|---|
| 1 | Données en production | Ceph (réplica 3) | Must |
| 2 | Velero (objets et volumes), snapshots etcd, snapshot Raft Vault | S3 hors cluster | Must (AJ-07, AJ-08, AJ-16) |
| 3 | Réplication de la copie 2 | S3 externe hors site | Non comprise, par avenant si le client fournit un S3 externe |
| Hors ligne | Parts d'unseal Vault, clé de chiffrement etcd, secrets de bootstrap | Coffre physique ou numérique hors ligne, documenté | Must |

La règle 3-2-1 n'est complète qu'avec la copie 3, non comprise. Une sauvegarde ne compte qu'une fois restaurée. Un test daté est fait pour chaque type : namespace, volume, etcd, Vault.

## 7.9 Secrets de bootstrap

Certains secrets existent avant Vault, ou doivent rester disponibles quand Vault est perdu. Ils ne peuvent donc pas passer par Vault. C'est une exception à EX-27, justifiée dans l'ADR-0024 et soumise à votre accord (Q8).

| Secret | Pourquoi il ne peut pas venir de Vault | Méthode |
|---|---|---|
| Token kubeadm et `certificate-key` | Nécessaires au `join` des noeuds, avant tout pod | Générés à la volée par Ansible au moment du join, durée de vie courte, jamais écrits dans Git |
| Clé de l'`EncryptionConfiguration` | L'API server la lit au démarrage ; une restauration d'etcd se fait alors que le Vault du cluster est indisponible | Fichier chiffré par ansible-vault, déposé par Ansible sur les CP. Source de vérité : copie hors ligne (7.8). Vault n'en garde qu'une copie de confort |
| Identifiants OpenStack (application credential) | OpenTofu crée le réseau et les VM avant que le cluster existe | Application credential du projet, rôle `member` seul, expiration après le 29/01/2027. Sous ansible-vault ou dans un fichier local hors Git ; jamais commités en clair |
| Clé de l'autorité de certification interne | Vault a besoin de son certificat TLS (AJ-10) avant d'être opérationnel | Créée une fois, gardée sous ansible-vault avec une copie hors ligne (7.8), chargée dans le cluster par le script de bootstrap avant cert-manager. Une reconstruction garde la même autorité : les postes de démo n'ont pas à réimporter son certificat, qui est public et figure dans le dépôt |
| Identifiants S3 de la VM de sauvegarde | Le S3 sert à restaurer quand le cluster et Vault sont perdus | Compte administrateur sous ansible-vault et copie hors ligne. Velero utilise en temps normal un compte dédié, lu dans Vault via ESO |
| Accès d'ArgoCD au dépôt (seulement si le dépôt devient privé) | ArgoCD doit lire Git avant qu'ESO existe | Clé de déploiement en lecture seule, saisie une fois au bootstrap selon une procédure documentée, puis reprise par ESO |
| Parts d'unseal et token root initial | Produits par `vault operator init` | Hors ligne uniquement ; token root révoqué après la configuration initiale |

Méthode retenue : **ansible-vault**, car l'outil est déjà dans la chaîne Ansible. SOPS avec age est l'alternative documentée dans l'ADR. Le mot de passe ansible-vault est lui-même conservé hors ligne, avec la part d'unseal n°5.

## 7.10 Noms, DNS et certificats

Tout reste en local : le projet n'utilise ni nom de domaine public ni certificat signé publiquement (ADR-0026, ADR-0027).

| Élément | Choix |
|---|---|
| Domaine | Zone interne `koy.internal`. Le domaine `.internal` est réservé par l'ICANN aux usages privés (résolution 2024.07.29.06) : il ne sera jamais délégué sur Internet |
| DNS des postes de démo | dnsmasq sur la VM S3, hors cluster, joint par l'IP flottante de la VM S3. Il ne répond que pour `koy.internal` et ne relaie aucune autre requête. Une entrée générique envoie tous les noms de la zone vers l'IP flottante de la Gateway ; une entrée plus précise peut viser une autre adresse, comme celle de l'API. Configuration générée par Ansible depuis les sorties d'OpenTofu, sans adresse écrite en dur (AJ-23) |
| Réglage des postes de démo | Seules les requêtes en `koy.internal` partent vers dnsmasq ; le reste du DNS du poste ne change pas (macOS : fichier `/etc/resolver/koy.internal` ; Linux : `resolvectl` ; Windows : règle NRPT). Repli : fichier `hosts` pour les noms de la démo. Procédure dans le guide (section 13) |
| DNS des VM | Les résolveurs indiqués dans le sous-réseau OpenStack (section 7.3) |
| DNS dans le cluster | CoreDNS, comme dans tout cluster kubeadm. Aucun pod n'a besoin de `koy.internal` par défaut. Si un besoin apparaît, CoreDNS répond lui-même avec l'adresse interne de la Gateway, sans passer par la VM S3 |
| Nom de l'API | Un nom en `koy.internal` pour les postes d'administration, inscrit dans `certSANs` dès `kubeadm init`. L'adresse d'une IP flottante n'est jamais inscrite dans un certificat, car elle peut changer |
| Certificats | Autorité de certification interne gérée par cert-manager (AJ-10) : un `ClusterIssuer` de type CA signe les certificats de la Gateway, de Vault et d'ArgoCD. Sa clé est un secret de bootstrap (7.9). Son certificat est à importer sur les postes de démo |

# Annexe E. Dimensionnement et matériel (section 8)

Les valeurs de dimensionnement de la production sont des hypothèses. Elles devront être confirmées avec l'inventaire AWS du client (Q5). Le matériel de production est une proposition : il n'intervient dans aucun jalon J1 à J4.

## 8.1 Hypothèses

| # | Hypothèse | Origine |
|---|---|---|
| H1 | Environ 1 000 utilisateurs uniques par mois, comme le SSP Cloud | Scénario "taille Onyxia" [Scénario] |
| H2 | Au pic, 20 % des utilisateurs connectés en même temps, soit environ 200 sessions | Aucune donnée publique : à mesurer sur EKS |
| H3 | Une session réserve 2 vCPU et 8 Go | Hypothèse prudente |
| H4 | Pas de GPU dans le socle | Le bon de commande n'en parle pas |
| H5 | La plateforme tient la charge avec un worker en panne ou en maintenance (N-1) | Haute disponibilité, upgrade |
| H6 | Matériel neuf, serveurs garantis 3 ans sur site par le constructeur | Section 8.4 |
| H7 | Prix du matériel fermes 15 jours, sauf la mémoire et les disques, révisables à la commande ferme, et le raccordement électrique, confirmé après la visite de la salle | Section 17.4 |
| H8 | Livraison du matériel environ 4 semaines après la commande ferme, plus 1 semaine d'installation | Hypothèse, à remplacer par le délai ferme des devis distributeurs |

## 8.2 Plateforme de recette (VM)

| Rôle | Nombre | vCPU | RAM | Disques | Période |
|---|---|---|---|---|---|
| Control plane | 3 (1 au J1) | 2 | 4 Go | 40 Go système | Tout le projet |
| Worker | 3 (1 au J1) | 4 | 16 Go | 40 Go système et 1 volume brut de 100 Go pour Ceph | Tout le projet |
| VM S3 de sauvegarde et DNS local (dnsmasq) | 1 | 2 | 4 Go | 200 Go | Dès S1 |
| **Sous-total cluster de recette** | **7** | **20** | **64 Go** | **environ 740 Go** | |
| eks-sim (cluster kind ou k3d) | 1 | 4 | 8 Go | 60 Go | S2 et S3, détruite après la recette |
| Cluster de test (1 CP + 1 worker, sans Ceph) | 2 | 2 + 4 | 4 + 8 Go | 2 x 40 Go | S2 et S3 : TR-16 (restauration etcd), répétition d'upgrade ; créé et détruit par OpenTofu |
| CI | 0 | | | | Runners hébergés par GitHub, aucune VM |
| **Total au pic** | **10** | **30** | **84 Go** | **environ 880 Go** | |

Ceph vise environ 4 Go de RAM par OSD (https://docs.ceph.com/en/latest/start/hardware-cpu-memory/). Les requêtes par défaut du chart Rook (3 OSD, 3 MON, 2 MGR, 2 MDS, 1 RGW) demandent à elles seules environ 11 à 12 vCPU et 26 Go, soit presque tous les 12 vCPU des 3 workers, avant Cilium, ArgoCD, Vault et la supervision. Deux voies, choisies au spike selon les quotas :
* workers à 8 vCPU et 32 Go : le pic passe alors à 42 vCPU et 132 Go ;
* requêtes réduites dans les values de recette (un seul MGR, `osd_memory_target` à 2 Go, MON, MDS et RGW réduits). Entre 2 et 4 Go par OSD, Ceph indique que cela "fonctionne en général mais peut dégrader les performances".

Le second réseau des workers, s'il est ajouté (section 7.3), ne demande ni VM ni disque de plus.

À vérifier par VARP sur le projet OpenStack de l'IUT, au spike et avant la création des VM du 01/12 : les quotas pour ce total au pic (instances, vCPU, RAM, volumes), les quotas réseau (réseaux, routeur, ports, IP flottantes, groupes de sécurité), et la possibilité d'attacher un volume brut à chaque worker pour Ceph (risque R8).

## 8.3 Production : pourquoi 6 workers et pas 3

1. **Ceph en réplica 3.** Avec 3 hôtes, la perte d'un hôte laisse les données dégradées, sans aucun endroit où les recopier. À partir de 4 hôtes, Ceph se reconstruit seul. Avec 6 hôtes, on ne réserve que 1/6 de la capacité pour absorber une perte.
2. **N-1.** Avec 5 workers restants, il reste environ 480 threads allouables, soit environ 240 sessions de 2 vCPU. Cela couvre le pic H2.
3. **Coût.** Une extension à 13 workers, pour se rapprocher de la taille du SSP Cloud, coûterait environ 430 k€ HT de plus. On démarre donc à 6 et on étend ensuite.

Le 3 + 3 du bon de commande reste la cible de la recette. Une variante de production en 3 + 3 est aussi chiffrée, avec ses limites (section 8.7).

## 8.4 Fiches des noeuds de production

| Rôle | Modèle | CPU | RAM | Disques | Réseau |
|---|---|---|---|---|---|
| Control plane x3 | HPE ProLiant DL325 Gen11 (1U) | AMD EPYC 9115, 16 coeurs | 64 Go DDR5 | 2 x 480 Go en RAID1 (système), 1 SSD SATA 960 Go à usage mixte, protégé contre les coupures, dédié à etcd | 2 x 25 GbE, iLO |
| Worker x6 | Thomas-Krenn RA1224 (2U, 24 baies dont 16 NVMe) | AMD EPYC 9555, 64 coeurs | 512 Go DDR5 (8 x 64 Go), extensible à 768 Go | 2 NVMe 960 Go (système), 4 NVMe de 7,68 To (OSD Ceph) | 4 x 25 GbE, IPMI |
| Sauvegarde x1 | Thomas-Krenn RA1212 (2U, 12 baies 3,5 pouces) | AMD EPYC 9124, 16 coeurs | 128 Go DDR5 | 8 x 24 To (environ 144 To utiles en RAID 6), 4 baies libres | 2 x 25 GbE |

Pourquoi ce choix :

* etcd est très sensible à la latence d'écriture du disque. Avec 3 membres, un RAID n'est pas nécessaire (https://etcd.io/docs/v3.5/op-guide/hardware/).
* Par worker, on réserve environ 24 threads (6 par disque NVMe) et 48 Go pour Ceph, et environ 8 threads et 24 Go pour le système. Il reste environ 96 threads et 440 Go allouables par worker.
* 512 Go au lieu de 768 Go par worker : le prix de la mémoire serveur a fortement augmenté en un an. Avec 8 barrettes sur 12 emplacements, la bande passante mémoire baisse d'environ un tiers, ce qui reste suffisant pour des sessions interactives. On ajoute 4 barrettes plus tard si besoin.
* Garantie de 3 ans sur site pour les serveurs. Pour les switchs, garantie en retour atelier : 5 ans pour les switchs 25G, 4 ans pour le switch d'administration.

Le SSD etcd est un modèle HPE SATA 960 Go "Mixed Use", prévu pour le DL325 Gen11. Les baies du DL325 n'acceptent pas les SSD NVMe au format U.2.

## 8.5 Capacité Ceph

Configuration : 6 workers avec 4 x 7,68 To chacun, soit 24 OSD.

| Indicateur | To |
|---|---|
| Brut | 184,3 |
| Utile en réplica 3 | 61,4 |
| Utile au seuil d'alerte 0,85 | 52,2 |
| **Utile sûr** (seuil 0,85 et perte d'un hôte absorbée) | **43,5** |

* **Croissance sans nouveau serveur** : environ 87 To utiles sûrs avec 8 NVMe par worker, environ 131 To avec 12. Le RA1224 a 24 baies, dont 16 NVMe : 12 disques pour Ceph et 2 pour le système y tiennent. Chaque disque de plus demande aussi du processeur et de la mémoire : avec 12 disques, la part réservée à Ceph monte à environ 72 threads et 100 Go par worker, ce qui réduit d'autant la place pour les sessions.
* **Levier à valider par écrit** : un pool S3 en erasure coding 3+2 (60 % de rendement au lieu de 33 %). Il s'écarte du réplica 3, il lui faudra donc un ADR et l'accord du client.

## 8.6 Baie, brassage, énergie et réseau

VARP fournit et installe toute l'infrastructure : baie, onduleur, distribution électrique, switchs, brassage et serveurs. Kubenstein apporte la salle, avec la fibre et la climatisation. Ses quelques serveurs actuels, pas assez puissants, ne sont pas réutilisés [Scénario]. Les points qui dépendent de votre salle (fibre, électricité, froid, sol, accès) sont repris dans un questionnaire séparé, envoyé si vous retenez le matériel (section 21). Vos réponses peuvent faire évoluer certains choix avant la commande ferme.

**Baie.** Une baie APC NetShelter SX 42U de 600 mm de large et 1 200 mm de profondeur, avec portes perforées, panneaux latéraux et roulettes.
* Profondeur : le serveur de sauvegarde mesure 905 mm. Une baie moins profonde ne laisserait pas de place pour les câbles derrière lui.
* Occupation : 31U sur 42 pour le socle, 25U pour la variante 3 + 3. Les emplacements libres sont fermés par des panneaux obturateurs.
* Poids : la baie équipée pèse environ 575 kg pour le socle, soit environ 800 kg par m² au sol, et environ 490 kg pour la variante.

| Position | Équipement |
|---|---|
| U42 | Boîtier fibre : arrivée de votre fibre |
| U41 | Panneau cuivre de 24 ports : liaisons d'administration |
| U40 | Switch d'administration FS S3900-48T6S-R |
| U39 | Guide-câbles |
| U38 | Switch FS N8560-48BC n°1 |
| U37 | Switch FS N8560-48BC n°2 |
| U36 | Guide-câbles |
| U35 à U25 | Libre, place pour 5 serveurs de 2U |
| U24 à U23 | Serveur de sauvegarde Thomas-Krenn RA1212 |
| U22 à U11 | 6 workers Thomas-Krenn RA1224 de 2U (W6 en haut, W1 en bas). En variante, W1 à W3 de U16 à U11 |
| U10 à U8 | 3 control planes HPE DL325 Gen11 (CP3 en haut, CP1 en bas) |
| U7 à U4 | Onduleur Eaton 9PX 11 kVA |
| U3 à U1 | Module de batteries de l'onduleur, avec le bypass de maintenance fixé derrière |
| Arrière, sans U | 2 PDU APC AP8853 : voie A à gauche, voie B à droite |

Les équipements lourds sont en bas pour garder la baie stable. Le serveur de sauvegarde devrait idéalement être dans une autre salle.

**Circulation de l'air.**
* L'air entre par l'avant de la baie et sort par l'arrière.
* Les switchs N8560 prennent l'air du côté de leurs ports. Leurs ports sont donc tournés vers l'avant.
* Il faut laisser 150 mm libres derrière l'onduleur, et un passage devant et derrière la baie pour ouvrir les portes et sortir les serveurs.

**Brassage.**
* **Fibre.** Votre fibre arrive dans le boîtier en haut de la baie, équipé d'une plaque de 12 ports LC duplex pour fibre monomode. Une plaque multimode peut la remplacer si votre fibre l'exige. Un cordon court relie ce boîtier à chaque switch N8560.
* **Administration.** Les ports d'administration des serveurs, des PDU, de l'onduleur et des switchs arrivent à l'arrière du panneau cuivre Cat6A. Des cordons courts les relient au switch d'administration, juste en dessous. Le port 24 du panneau reçoit le câble de votre réseau d'administration.
* **Données.** Les serveurs sont reliés aux switchs N8560 par des câbles DAC 25G de 3 m, qui passent vers l'arrière par les guide-câbles.
* **Bras de gestion de câbles.** Ils ne sont pas prévus : un serveur est débranché avant d'être sorti sur ses rails. Des bras pour les workers et le serveur de sauvegarde sont proposés en option (section 8.7).
* **Code couleur.** Câbles de données noirs avec attache verte, fibre jaune, cordons d'administration bleus, cordons d'alimentation noirs avec attache rouge pour la voie A et bleue pour la voie B.
* **Étiquetage.** Chaque câble porte une étiquette à ses deux bouts, avec son identifiant, le port local et le port distant. Exemple : "D-04 / U38-SW1-P09 / U11-W1-25G1". Le plan de brassage complet est rangé dans la porte arrière et vous est remis. Nous suivrons vos règles de nommage si vous en avez.

**Énergie.**

| | Socle 3 + 6 | Variante 3 + 3 |
|---|---|---|
| Consommation en crête | 5,2 kW (5,8 kW avec 10 % de sécurité) | 3,5 kW (3,9 kW avec 10 % de sécurité) |
| Consommation typique | 3,1 kW | 2,1 kW |
| Électricité par an | environ 8 100 € HT | environ 5 500 € HT |

* Les valeurs viennent des calculateurs Thomas-Krenn et des fiches des fabricants. La consommation des serveurs HPE est une estimation.
* La consommation réelle sera mesurée sur les PDU pendant les tests de charge de l'installation.
* Le coût annuel repose sur deux hypothèses : un PUE de 1,5 et 0,20 € HT le kWh.

**Chaleur.** La baie dégage au plus 6,1 kW, soit environ 20 800 BTU/h, pertes de l'onduleur comprises. Elle dégage environ 3,5 kW en fonctionnement typique. En variante, c'est 4,2 kW au plus.
* La climatisation de la salle doit pouvoir évacuer au moins 6,1 kW pour cette baie, en plus de ce qu'elle refroidit déjà.
* Deux unités de climatisation sont préférables à une seule.
* La climatisation n'est pas secourue par l'onduleur.

**Onduleur.** Eaton 9PX 11 kVA, soit 11 kW. Il a une carte réseau, des batteries internes, un module de batteries supplémentaire et un bypass de maintenance.
* En cas de coupure, il porte toute la baie, chargé à environ 50 % en crête.
* Les batteries internes seules tiendraient environ 10 minutes, ce qui est trop court pour un arrêt propre. Le module de batteries porte l'autonomie à environ 25 minutes en crête et 50 minutes en fonctionnement typique. Ces durées sont calculées à partir des tables d'Eaton.
* Le bypass permet de remplacer l'onduleur sans arrêter la voie A.
* Les batteries sont à remplacer tous les 3 à 5 ans.

**Arrêt automatique.**
* Un logiciel installé sur le cluster lit l'état de l'onduleur par sa carte réseau.
* Après 2 minutes sur batterie, il arrête le cluster dans l'ordre : les applications, puis Ceph mis en pause, puis les workers, le serveur de sauvegarde et enfin les control planes.
* L'arrêt prend environ 15 minutes. La séquence et sa durée seront testées par une coupure simulée à la mise en service.
* Au retour du courant, et une fois la batterie remontée à un niveau minimal, les control planes redémarrent d'abord, puis les workers.

**Alimentation A/B.** Chaque serveur et chaque switch a deux alimentations : l'une sur la PDU A, l'autre sur la PDU B.
* La PDU A est branchée sur l'onduleur.
* La PDU B est branchée sur une ligne secteur de 32 A dédiée, si possible sur un autre départ et une autre phase de votre tableau.
* En cas de coupure du courant, la voie B s'arrête et l'onduleur porte toute la baie. Son dimensionnement le prévoit.
* En cas de panne de l'onduleur ou de sa sortie, la voie B porte toute la baie.
* En fonctionnement normal, chaque PDU porte la moitié de la charge. Une seule PDU peut porter toute la baie : environ 23 A en crête, pour 32 A admis.

**Raccordement électrique.**
* **Ligne A, pour l'onduleur.** Une ligne monophasée 230 V de 63 A, dédiée, amenée près de la baie. Si la salle ne l'a pas, notre électricien la pose, sur devis séparé après la visite.
* **Ligne B, pour la PDU B.** Une ligne monophasée 230 V de 32 A, dédiée, terminée par une prise industrielle 32 A (CEI 60309). Si la salle ne l'a pas, notre électricien la pose, sur devis séparé (section 8.7).
* **Terre.** Une barrette de terre dans la salle, pour relier la baie.
* **Électricien VARP**, compris dans le devis. Il raccorde l'onduleur sur la ligne A, pose à sa sortie un coffret avec une prise 32 A pour la PDU A, et relie la baie à la terre.
* **Protections.** Le schéma de protection des lignes A et B est défini par l'électricien selon la NF C 15-100, à partir du schéma de liaison à la terre de votre installation.

**Réseau.**
* **Switchs de données.** 2 switchs FS N8560-48BC (48 ports 25 GbE et 8 ports 100 GbE) fonctionnent en paire (MLAG). Ils sont reliés entre eux par 2 câbles 100G.
* **Raccordement des serveurs.** Chaque serveur a un lien vers chaque switch, regroupés en agrégat. La perte d'un câble ou d'un switch ne coupe donc pas le service. Les workers ont deux agrégats : un pour Kubernetes et Ceph public, un pour la réplication Ceph. Les control planes et le serveur de sauvegarde n'en ont qu'un.
* **Ports utilisés.** Cela utilise 32 ports à 25 GbE. Il en reste 64.
* **Limites de l'extension.** La place dans la baie limite l'extension à 5 serveurs de 2U de plus. L'alimentation limite aussi : au-delà de 6 workers, il faut revoir les PDU et l'autonomie de l'onduleur.
* **Liaison avec votre réseau.** Chaque switch a un lien 100G vers votre réseau, par le boîtier fibre. Le devis prévoit des modules 100GBASE-LR4, pour fibre monomode. Si votre fibre ou votre équipement demande un autre type, le module est changé avant la commande ferme, d'après vos réponses au questionnaire.
  * Les modules à installer de votre côté ne sont pas compris.
  * Si votre équipement le permet, les deux liens forment un seul agrégat. Sinon, ce sont deux liens routés.
* **Administration.** 1 switch d'administration FS S3900-48T6S-R (48 ports 1 GbE) relie les ports iLO et IPMI des serveurs, les PDU, l'onduleur et la gestion des switchs. Nous recommandons de le raccorder directement à votre réseau d'administration. L'administration reste alors accessible même si les deux switchs de données sont arrêtés.
* **Garantie des switchs.** Les switchs de données FS sont garantis 5 ans, et le switch d'administration 4 ans, avec échange en atelier, sans intervention sur site. Pendant un échange, la paire continue de fonctionner sur un seul switch. Un switch de rechange est proposé en option (section 8.7).

## 8.7 Liste de matériel (prix de vente HT, relevés le 27/11/2026)

Matériel neuf. Les totaux sont ceux du devis DEV-2026-001, qui détaille les prix unitaires.

| Désignation | Qté | Total HT |
|---|---|---|
| Serveur control plane HPE ProLiant DL325 Gen11 (1U) : AMD EPYC 9115 16 coeurs, 64 Go DDR5, 2 SSD 480 Go en RAID 1, SSD 960 Go dédié à etcd, 2 ports 25GbE, garantie 3 ans sur site | 3 | 42 687 |
| Serveur worker Thomas-Krenn RA1224 (2U, 24 baies dont 16 NVMe) : AMD EPYC 9555 64 coeurs, 512 Go DDR5 extensible à 768 Go, 4 NVMe 7,68 To pour Ceph, 2 NVMe 960 Go système, 4 ports 25GbE, garantie 3 ans sur site | 3 | 174 776 |
| Serveur worker, même configuration (socle uniquement) | 3 | 174 776 |
| Serveur de sauvegarde Thomas-Krenn RA1212 (2U, 12 baies) : AMD EPYC 9124 16 coeurs, 128 Go DDR5, 8 disques 24 To (environ 144 To utiles en RAID 6), 2 ports 25GbE, garantie 3 ans sur site | 1 | 24 405 |
| Switch FS N8560-48BC : 48 ports 25G et 8 ports 100G, en paire redondante (MLAG), garantie 5 ans | 2 | 11 623 |
| Câbles DAC 25G de 3 m (serveurs et rechange) | 23 | 1 236 |
| Câbles DAC 25G de 3 m pour les workers 4 à 6 (socle uniquement) | 12 | 645 |
| Câbles DAC 100G de 1 m entre les deux switchs (lien MLAG) | 2 | 75 |
| Modules optiques 100GBASE-LR4 pour la liaison avec votre réseau (fibre monomode, type confirmé avant la commande ferme) | 2 | 948 |
| Switch d'administration FS S3900-48T6S-R, 48 ports 1G | 1 | 549 |
| Onduleur Eaton 9PX 11 kVA (11 kW) avec batteries internes, carte réseau et bypass de maintenance | 1 | 12 582 |
| Module de batteries Eaton 9PX EBM (3U) pour l'onduleur | 1 | 2 307 |
| Baie APC NetShelter SX 42U, 600 x 1 200 mm, avec portes, panneaux latéraux et roulettes | 1 | 2 899 |
| PDU mesurées APC AP8853, 32 A (voies A et B) | 2 | 2 346 |
| Brassage et accessoires de baie : boîtier fibre 1U (12 ports LC duplex), panneau cuivre Cat6A 24 ports, guide-câbles, panneaux obturateurs, cordons fibre, cuivre et d'alimentation, étiquetage | 1 | 1 250 |
| Raccordement électrique par un électricien : branchement de l'onduleur sur la ligne de 63 A, coffret de sortie avec prise 32 A pour la PDU A, mise à la terre de la baie | 1 | 1 875 |
| **Socle recommandé (3 CP + 6 workers)** | | **454 979** |
| **Variante conforme au BdC (3 CP + 3 workers)** | | **279 558** |

**Limites de la variante 3 + 3**, à lire avant de la choisir :
* Ceph ne se reconstruit pas seul après la perte d'un worker : les données restent dégradées jusqu'à la réparation du noeud.
* En N-1, il reste environ 192 threads allouables, soit environ 96 sessions, contre 200 visées (H2). L'hypothèse H5 n'est donc pas tenue.

Avec le socle, en N-1, il reste environ 480 threads et 2 200 Go allouables, soit environ 240 sessions pour un pic prévu de 200.

Les prix s'appuient sur des consultations de fournisseurs datées du 27/11/2026. La mémoire et les disques seront révisés, si besoin, sur la base des devis fournisseurs à la commande ferme. Les autres postes sont fermes jusqu'au 15/12/2026, sauf le raccordement électrique, dont le prix est confirmé après la visite de la salle.

**Sensibilité.** La mémoire et les SSD représentent environ 60 % du montant du socle et un peu plus de 50 % de celui de la variante. Le prix de la mémoire serveur a fortement augmenté en un an et celui des SSD continue de monter. Nous estimons que le socle peut varier d'environ 424 k€ à 595 k€ HT selon le marché au jour de la commande. C'est pourquoi la mémoire et les disques sont révisables jusqu'à la commande ferme, avec une sortie sans frais pour le client si la révision dépasse 10 % du total du matériel (section 17.4). Les prix du matériel sont valables 15 jours, jusqu'au 15/12/2026.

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

La mise en production sur le matériel n'est pas dans les jalons. Elle suit ce calendrier, à partir de la commande ferme :

| Étape | Durée (hypothèse H8) |
|---|---|
| Visite de la salle et retour du questionnaire (section 21), devis de l'électricien, choix des modules optiques | avant J |
| Commande ferme et encaissement de l'acompte (section 17.4) | J |
| Livraison | environ 4 semaines, davantage pendant les fêtes de fin d'année |
| Rackage, câblage, mise à jour des firmwares, tests de charge | environ 1 semaine |
| Redéploiement de Koy depuis Git (même code, provider OpenTofu et fichier de valeurs de la production), coupure simulée de l'onduleur, recette sur le matériel | à chiffrer après la visite de la salle |

Exemple : avec une commande ferme le 04/12 et l'acompte encaissé, le matériel n'arriverait au mieux que début janvier, voire plus tard à cause des fêtes, et ne serait installé qu'à la mi-janvier : trop tard pour y construire et valider le J2. C'est pourquoi tout est démontré sur VM.

# Annexe F. Plan de migration EKS (section 9)

## 9.1 D'où vient la source ?

À ce jour, aucun accès à l'environnement EKS source ne nous a été fourni. Trois options, par ordre de préférence :

| Option | Description | Coût | Position |
|---|---|---|---|
| A | Le client fournit un export : une sauvegarde Velero dans un S3, ou les manifestes, avec la liste des buckets et des secrets (noms seulement) | 0 € | Idéal, demandé le 30/11 (Q4) |
| B | "eks-sim" : un petit cluster kind ou k3d, sur sa propre VM (8.2), dont les manifestes portent toutes les dépendances AWS (StorageClass `gp3`, `ingressClassName: alb`, annotations IRSA, images ECR, `ClusterSecretStore` AWS) | Environ 3 h | Par défaut si A est impossible |
| C | Un vrai cluster EKS temporaire | Facturé à l'heure par AWS (tarif non vérifié) | Seulement si le client fournit le compte |

L'application de référence, seule application migrée dans le forfait, est une mini-pile de type Onyxia : un frontend, une API, une base PostgreSQL avec un PVC, un service Jupyter dans un namespace utilisateur, un bucket S3 et un secret applicatif.

## 9.2 Les 7 phases

| Phase | Contenu | Livrable |
|---|---|---|
| 1. Inventaire | Version et API (pluto, kubent), workloads, Helm releases, PVC et volumes réellement utilisés, Services LoadBalancer et Ingress ALB, identités IRSA, images, DNS, noms des secrets, alarmes CloudWatch, métriques de référence, add-ons EKS à exclure | `docs/migration/inventaire.md` (modèle et données de test ; l'inventaire réel du client reste sur le Drive) |
| 2. Correspondance | Une ligne par service AWS (section 9.3) | `docs/migration/correspondance.md` et ADR |
| 3. Transformation | Overlay Kustomize `onprem` : registre, ingress, StorageClass, IRSA. Validation avec kubeconform (version installée et version cible de l'upgrade) | `gitops/overlays/onprem/` |
| 4. Gel | Baisse du TTL DNS 7 jours avant la bascule, gel fonctionnel 2 jours avant | Label `gel` sur le board, issue "Fenêtre de bascule" |
| 5. Bascule | Runbook en 10 étapes (section 9.4) | `docs/migration/runbook.md` |
| 6. Retour arrière | Trois niveaux selon le moment (section 9.5) | `docs/migration/retour-arriere.md` |
| 7. Non-régression | Tests automatisés (section 9.6) | `tests/smoke.sh` ou Job ArgoCD `PostSync` |

Principe : **les objets déclaratifs passent par Git et ArgoCD, Velero ne transporte que l'état.** Concrètement :

* **Volumes** : Velero en mode sauvegarde de fichiers (kopia). Les snapshots EBS ne sont pas restaurables hors d'AWS. Sur la cible, l'emplacement de sauvegarde de la source est déclaré en lecture seule. Les StorageClass (`gp3` devient `ceph-block`) et le registre sont réécrits par des ConfigMaps Velero (https://github.com/vmware-tanzu/velero, fonctions restore-reference et restore-resource-modifiers).
* **Exclusions** : les noeuds, les events, les CRD AWS, `aws-node` et les Secrets gérés par ESO. Ces Secrets sont régénérés depuis Vault et ne doivent pas rester en base64 dans un bucket.
* **S3** : `rclone sync` en passes successives (complète 7 jours avant la bascule, delta au gel, delta final), puis `rclone check` comme preuve.
* **Bases de données** : dump logique, avec l'application à 0 réplica pendant le dump final.

## 9.3 Correspondance AWS et solution hébergée

| AWS / EKS | Équivalent Koy | Impact sur les manifestes | Resp. |
|---|---|---|---|
| Plan de contrôle EKS | kubeadm 3 CP, VIP | Aucun | Alexandre |
| VPC, sous-réseaux, passerelles | Réseau, sous-réseau et routeur OpenStack créés par OpenTofu, IP flottantes | Aucun | Alexandre |
| VPC CNI, Security Groups for Pods | Cilium, CiliumNetworkPolicy | Réécriture en NetworkPolicy | Romain |
| NLB, CLB | MetalLB | Suppression des annotations `aws-load-balancer-*` | Romain |
| ALB Ingress | Gateway API (HTTPRoute), AJ-11 | `ingressClassName: alb` et annotations réécrites | Romain |
| ACM | cert-manager et autorité de certification interne, AJ-10 | Référence du secret TLS | Romain |
| Route 53 | Zone locale `koy.internal` sur le DNS de VARP (dnsmasq hors cluster, AJ-23) | Noms d'hôte des HTTPRoute en `koy.internal` dans l'overlay `onprem` | Romain |
| EBS, EFS | Ceph RBD, CephFS | StorageClass remappée | Pierre |
| S3 | Ceph RGW | Endpoint, accès path-style, identifiants dans Vault | Pierre |
| IAM, IRSA, Pod Identity | Vault (auth Kubernetes) et ESO | Suppression de l'annotation `eks.amazonaws.com/role-arn` | Valentin, Pierre |
| aws-auth, access entries | RBAC | Nouveaux RoleBindings | Valentin |
| Secrets Manager, SSM | Vault KV v2 et ESO | Seul le `ClusterSecretStore` change | Valentin, Pierre |
| KMS | `EncryptionConfiguration` | Aucun | Alexandre |
| ECR | GHCR, copie des images par digest | Registre réécrit | Valentin |
| CloudWatch | Prometheus, Alertmanager | Alarmes réécrites en PrometheusRule | Romain |
| Cluster Autoscaler, Karpenter | Capacité fixe et HPA (metrics-server) | Suppression des annotations | Alexandre |
| AWS Backup | Velero, snapshots etcd et Vault | Aucun | Pierre |

## 9.4 Runbook de bascule

1. Go ou no-go, avec la décision tracée dans l'issue (heure et noms).
2. Snapshot etcd et sauvegarde Velero de la cible, pour avoir un point de retour propre.
3. Coupure des écritures sur la source.
4. Delta final : sauvegarde Velero, rclone, dump de la base.
5. Restauration sur la cible. ArgoCD doit être Synced et Healthy.
6. Tests de non-régression sur l'IP MetalLB, avant de toucher au DNS.
7. Bascule DNS par une PR. En recette, la PR modifie l'entrée de la zone `koy.internal` dans la configuration de dnsmasq, déployée par Ansible.
8. Surveillance renforcée pendant 1 h (dashboard "Migration").
9. Réouverture des écritures sur la cible. À partir d'ici, un retour arrière demande une synchronisation inverse (section 9.5).
10. La source reste en lecture seule pendant 7 à 14 jours, puis elle est décommissionnée.

Rôles pendant la fenêtre :
* **Pierre** : chef de bascule.
* **Valentin** : ArgoCD et secrets.
* **Romain** : DNS et supervision.
* **Alexandre** : cluster et retour arrière.

## 9.5 Retour arrière

| Moment | Déclencheur | Action | Durée cible |
|---|---|---|---|
| Avant l'étape 7 | Un test rouge | On rouvre la source et on abandonne | Moins de 10 min |
| Entre les étapes 7 et 9 | Erreurs 5xx au-dessus du seuil, données incohérentes | On remet le DNS sur l'ancien point d'entrée (TTL de 60 s) | Moins de 15 min, plus la propagation |
| Après l'étape 9 | Incident majeur | Synchronisation inverse (rclone, dump), puis retour du DNS | Selon le volume. Procédure répétée au moins une fois |

## 9.6 Critères go/no-go et non-régression

Il suffit d'un seul critère rouge pour décider un no-go. Les critères 3, 4 et 7 sont contrôlés pendant la fenêtre, avant la bascule DNS : s'ils sont rouges, on abandonne (section 9.5).

| # | Critère | Go si |
|---|---|---|
| 1 | Répétition | Au moins une répétition complète, retour arrière compris, chronométrée |
| 2 | Cible | J2 validé : 3 + 3 Ready, Ceph HEALTH_OK, ArgoCD Synced, Vault descellé |
| 3 | Sauvegardes | Sauvegarde de la cible et snapshot etcd de moins d'une heure, restauration déjà prouvée |
| 4 | Données | Delta final plus court que la fenêtre, `rclone check` sans écart |
| 5 | Secrets | 100 % des secrets inventoriés dans Vault, gitleaks vert |
| 6 | Compatibilité | kubeconform (version installée et version cible de l'upgrade) et pluto sans erreur |
| 7 | Tests | 100 % des tests de non-régression verts avant la bascule DNS |
| 8 | Humain | Runbook relu par un autre membre, client informé |

Tests de non-régression :

* **Plateforme** : Applications ArgoCD saines, pods Ready, PVC Bound, Ceph HEALTH_OK, Vault descellé, ExternalSecrets synchronisés.
* **Données** : nombre de lignes par table identique, empreintes sha256 identiques sur un échantillon de fichiers.
* **Fonctionnel** : lancement d'un Jupyter, lecture et écriture dans un bucket, lecture d'un secret, HTTPS valide depuis un poste de démo qui a importé le certificat de l'autorité interne (cert-manager et Gateway API).
* **Réseau** : noms `koy.internal` résolus depuis un poste de démo, IP MetalLB jointe par son IP flottante, NetworkPolicies (un flux autorisé et un flux refusé).
* **Performance** : latence p95 et taux d'erreur dégradés de 20 % au plus par rapport aux valeurs de référence.

# Annexe G. Organisation, déroulé et livrables (sections 10, 12.2, 13)

## 10.1 Rôles Scrum

| Rôle | Personne | Responsabilités |
|---|---|---|
| Product Owner | Valentin Malot | Priorise le backlog, accepte les stories, administre le dépôt, ferme les tâches sans code (10.5) |
| Scrum Master | Pierre Urtado | Anime les cérémonies, contrôle que le board correspond à la réalité, lève les obstacles, porte le devis |
| Équipe de développement | Alexandre, Romain, Pierre, Valentin | Réalisation, chacun sur ses lots, avec un binôme de secours sur les lots indiqués en section 11 |
| Client | Kubenstein Inc | Valide aux revues et signe le PV de recette |

## 10.2 Méthode hybride (ADR-0001)

| Période | Méthode | Pourquoi |
|---|---|---|
| S1 (30/11 au 04/12), S2 (18 au 22/01), S3 (25 au 29/01) | Scrum : sprint d'une semaine, objectif de sprint, engagement | Semaines où toute l'équipe travaille ensemble [QFQ v2] |
| Asynchrone (07/12 au 15/01) | Kanban : au plus 2 cartes "In progress" par personne, un point synchrone par semaine | Pas de créneau commun |

## 10.6 Capacité

| Période | Calcul | Heures |
|---|---|---|
| 3 sprints en présentiel | 85 h de créneaux en présentiel par personne [QFQ v2], x 4 personnes x 0,8 (facteur de focus) | environ 272 h |
| Asynchrone (07/12 au 15/01) | Pas de créneau commun : chacun avance sur ses tâches, avec un point synchrone par semaine | voir le plan ci-dessous |

**Charge**

| Charge | Heures |
|---|---|
| Exigences du bon de commande (Must) | environ 110 h |
| OpenTofu (#1) | 8 h |
| Ajouts Must (section 6.1) | environ 69 h |
| Lot migration (hors AJ-09) | environ 19 h |
| Gestion de projet, documentation, recette, démo | environ 84 h |
| **Engagement (socle)** | **environ 290 h** |
| Réserve de 15 % sur la partie technique (206 h) | environ 31 h |
| **Engagement avec réserve** | **environ 321 h** |

La réserve couvre les lots les plus risqués : Rook-Ceph et Vault (risques R5, R8 et R20).

Le devis vend 40 J/H, soit 280 h au forfait. L'écart avec la charge estimée et la réserve restent à la charge de VARP, sans surcoût pour vous.

**Ce que cela implique.** Le présentiel couvre environ 272 h. Le socle avec sa réserve demande donc au moins 49 h en période asynchrone. Le plan de la section 12.2 y place environ 70 h de Must, réparties ainsi :

| Personne | Tâches asynchrones (Must, dans l'ordre des dépendances) | Charge | Avec réserve 15 % | Par semaine (4 semaines ouvrées, hors fêtes) |
|---|---|---|---|---|
| Alexandre | OpenTofu complet et idempotence (4 h), HA 3 + 3 (8 h), snapshots etcd en binôme (3 h) | 15 h | 17 h | environ 4,5 h |
| Pierre | Rook-Ceph (10 h), Vault HA (6 h), Velero et test de restauration (6 h) | 22 h | 25 h | environ 6,5 h |
| Valentin | App-of-apps et Applications par composant (10 h), ESO (8 h) | 18 h | 21 h | environ 5,5 h |
| Romain | Déploiement MetalLB et cert-manager avec l'autorité interne (2 h), DNS local `koy.internal` (2 h), kube-prometheus-stack (11 h) | 15 h | 17 h | environ 4,5 h |
| **Total** | | **70 h** | **80 h** | |

Règles de pilotage :
* si un membre prend du retard sur sa charge, on rééquilibre d'abord avec son binôme (RACI), puis on reporte en début de S2 dans l'ordre des dépendances, et le client en est informé au RDV suivant.

## 10.7 Outils et conventions

* **Board** GitHub Projects n°2 :
  * colonnes Backlog, Ready, In progress, In review, Done ;
  * champs Priority (P0, P1, P2), Size, Estimate, dates, "Temps passé (h)".
* **Milestones** : J0 à J4, avec un objectif vérifiable chacun.
* **Labels** : par lot (cluster, réseau, stockage, secrets, gitops, observabilité, sauvegarde, migration, gestion) et par type (feature, doc, bug, spike), plus `gel` pour la bascule.
* **Hiérarchie** : une seule convention, les sous-issues GitHub (un lot parent, des tâches enfants).
* **Git** : Conventional Commits, branche `main` protégée (relecture obligatoire), tags de version.
* **Documentation** : MkDocs.
* **Communication** : ordre du jour envoyé avant chaque RDV, CR validé par mail, toute demande de changement passe par une nouvelle version du CDC.

## 12.2 Déroulé

Chaque tâche ci-dessous commence après la fin de ses dépendances (section 7.4).

| Période | Contenu |
|---|---|
| Avant le RDV (27 au 29/11) | Rédaction du CDC v0.1, module OpenTofu du 1+1 et plan d'adressage prévisionnel |
| S1, lundi 30/11 | RDV client, J0 (validation des choix de plateforme, de réseau, de DNS et de certificats), sprint planning, répartition des tâches asynchrones, spike pkgs.k8s.io, CRI-O, kube-vip, Cilium et réseau OpenStack (installation réelle de 1.37.3, CRI-O 1.37.4, kube-vip 1.3.2 et Cilium 1.20.5 avec les CRD v1.6.3 sur deux VM de test, paires d'adresses autorisées, IP flottante, quotas), terminé avant la création des VM du 01/12 |
| S1, mardi 01/12 | Plan d'adressage figé (issues #16 à #18), matrice de versions, réseau, sous-réseau, routeur et groupes de sécurité créés par OpenTofu, VM du 1+1 créées sur ce réseau selon la procédure notée dans l'issue (elles seront recréées par OpenTofu en asynchrone), conventions mergées |
| S1, mercredi 02/12 | `kubeadm init` avec VIP (procédure `super-admin.conf`), CRD Gateway API puis Cilium. CI : gitleaks, lint, contrôle de l'issue liée |
| S1, jeudi 03/12 | Join du worker, `kubeadm-config.yaml` dans Git, guide 1+1. En parallèle : VM S3 hors cluster (spike du produit), values MetalLB et cert-manager, squelette ArgoCD, gabarit d'inventaire et table de correspondance |
| S1, vendredi 04/12 | Revue J1 avec le client, rétrospective |
| Asynchrone, semaines 1 et 2 | OpenTofu complet et idempotence, puis HA 3 + 3 (Alexandre) ; app-of-apps ArgoCD (Valentin) ; MetalLB, cert-manager et l'autorité interne par ArgoCD, puis DNS local `koy.internal` sur la VM S3 (Romain) ; ADR du réseau de Ceph, puis Rook-Ceph (Pierre) |
| Asynchrone, semaines 3 et 4 | Vault HA sur Ceph (Pierre), puis ESO (Valentin) ; Velero vers la VM S3, test de restauration d'un namespace, snapshots etcd planifiés (Pierre, Alexandre en binôme) ; kube-prometheus-stack (Romain) |
| S2, lundi 18 et mardi 19/01 | Gateway API et HTTPRoute, metrics-server, sonde continue (Romain, Alexandre) ; eks-sim et overlay `onprem` (Alexandre, Valentin) ; snapshot Raft Vault (Pierre) |
| S2, mercredi 20/01 | Dashboard Koy et alertes (Romain) ; répétition de migration n°1 sur le cluster HA, retour arrière compris (Pierre) ; restauration etcd sur le cluster de test, TR-16 (Pierre, Alexandre) |
| S2, jeudi 21/01 | Reconstruction chronométrée par une personne extérieure ; répétition de l'upgrade vers la version cible sur le cluster de test, avec sa propre issue (Alexandre) |
| S2, vendredi 22/01 | Recette interne, revue J2 |
| S3, lundi 25/01 | Gel des fonctionnalités, tag `v1.0.0-rc`. Upgrade des control planes, un par un, sonde continue |
| S3, mardi 26/01 | Upgrade des workers, un à la fois : drain, descellement de Vault, contrôle `SecretSynced`. L'après-midi, après l'upgrade : répétition de migration n°2 sur le cluster mis à jour |
| S3, mercredi 27/01 | Validation J3, présentée au client, documentation de l'upgrade corrigée |
| S3, jeudi 28/01 | Finalisation de la documentation, répétition de la démo |
| S3, vendredi 29/01 | Démo J4, PV de recette, rétrospective finale |

Choix de planification :
* Rook-Ceph, Vault et Velero sont installés pendant la période asynchrone : ESO et les répétitions de migration en dépendent.
* La restauration Velero est prouvée avant le 15/01.
* La répétition d'upgrade sur le cluster de test (21/01) précède l'upgrade réelle, et la répétition de migration n°2 passe après l'upgrade.
* kube-prometheus-stack reste en fin d'asynchrone et la Gateway API en début de S2 : la capacité asynchrone ne permet pas de les avancer (10.6).

## 13. Livrables

| Livrable | Format | Emplacement | Échéance |
|---|---|---|---|
| Cahier des charges | PDF et Markdown, versionné | `docs/cahier_des_charges/` | J0 |
| Devis DEV-2026-001 | PDF et Markdown | `docs/devis/` | 30/11/2026 |
| Contrats CTR-PRE-2026-001 et CTR-MAI-2026-001 | PDF et Markdown | `docs/contrats/` | 30/11/2026 |
| Scripts kubeadm (shell au J1, Ansible au J2) | Shell, puis YAML | `infra/sh_setup/`, puis `cluster/ansible/` | J1 (1+1), finalisés J2 |
| IaC du réseau OpenStack et des VM | OpenTofu | `infra/` | Réseau en S1 (01/12), le reste en asynchrone, au plus tard J2 |
| Un values.yaml par composant Helm | YAML | `platform/*/` | J2 |
| Pipelines ArgoCD | Applications YAML | `gitops/` | J2 |
| Guide d'installation | MkDocs | `docs/installation/` | J2, finalisé J4 |
| Réglage d'un poste de démo : DNS local `koy.internal` et import du certificat de l'autorité interne (macOS, Linux, Windows) | Markdown | `docs/installation/` | J2 |
| Documentation des secrets Vault et des secrets de bootstrap | Markdown | `docs/securite/vault.md`, `docs/securite/bootstrap.md` | J2 |
| Documentation des control planes | Markdown | `docs/cluster/control-plane.md` | J2 |
| Dashboard Grafana Koy | JSON dans une ConfigMap | `platform/monitoring/dashboards/` | J2 |
| Documentation de l'upgrade (PDB Vault, descellement, contrôles) | Markdown | `docs/cluster/upgrade.md` | Répétée le 21/01, J3 |
| Upgrade réalisée | Preuves dans l'issue, mesures de la sonde | Board | J3 |
| ADR | Markdown | `docs/adr/` | Au fil de l'eau |
| Dossier de migration (inventaire, correspondance, runbook, retour arrière, rapports de répétition) | Markdown | `docs/migration/` (l'inventaire réel du client reste sur le Drive) | J3 |
| Runbooks d'exploitation (unseal, ajout d'un noeud, remplacement d'un OSD, restaurations, certificats expirés) | Markdown | `docs/runbooks/` | J4 |
| PRA, avec les résultats des tests chronométrés | Markdown | `docs/pra.md` | J3 |
| Matrice de traçabilité | Section 5 et annexe B du CDC, mise à jour avec les PR et les preuves | `docs/projet/tracabilite.md` | J4 |
| Plan de tests et PV de recette | Markdown, PDF signé | `docs/recette/` | J4 |
| CR de RDV, de sprint et d'audit du board | Markdown | `docs/meetings/` | Après chaque RDV, sprint et audit |

# Annexe H. Registre des risques (section 15)

P = probabilité, I = impact (de 1 à 3). Criticité = P x I. Le registre est revu à chaque sprint.

| # | Risque | P | I | C | Parade | Resp. |
|---|---|---|---|---|---|---|
| R1 | Kubernetes 1.37 récent : Cilium et cert-manager ne le listent pas encore, l'éditeur de Vault ne le supporte pas encore | 3 | 3 | 9 | Matrice de versions épinglées, paquets 1.37.3 présents dans pkgs.k8s.io le 30/11, installation testée dans un spike en tête du sprint 1, repli sur 1.36.7 sans réinstallation jusqu'au 02/12, puis changement de version du composant ou réinstallation avec l'accord du client, choix de version accepté par écrit par le client | Alexandre |
| R2 | Pas de source EKS réelle | 3 | 3 | 9 | Export client, sinon eks-sim | Pierre |
| R3 | Board non conforme, actions sans ticket | 2 | 3 | 6 | DoR et DoD, contrôle CI de l'issue liée, audit chaque vendredi avec script, définition des écarts (10.8) | Pierre |
| R4 | Fuite d'un secret dans Git | 2 | 3 | 6 | gitleaks en pre-commit et en CI, ESO, ansible-vault pour le bootstrap, revue de PR | Pierre |
| R5 | Bootstrap Vault, ESO et ArgoCD bloqué | 2 | 3 | 6 | Vagues de synchronisation, ordre documenté (section 7.4), secrets de bootstrap (7.9) | Valentin |
| R6 | Fausse HA (endpoint sur un seul CP) | 2 | 3 | 6 | VIP dès le J1 (AJ-01) | Alexandre |
| R7 | Conflit d'adresses (pods, services, sous-réseau OpenStack, plage d'allocation, VIP, pool MetalLB) | 2 | 3 | 6 | Plan d'adressage choisi par VARP et figé avant la création du réseau et `kubeadm init` (issues #16 à #18), VIP et pool hors de la plage d'allocation | Romain |
| R8 | Quotas ou politique du projet OpenStack de l'IUT insuffisants : VM, vCPU, RAM, volumes bruts pour Ceph, routeur, IP flottantes, paires d'adresses autorisées | 2 | 3 | 6 | Vérification au spike et avant les VM du 01/12 sur le total au pic (8.2), demande écrite aux administrateurs de l'IUT, requêtes Ceph réduites (8.2), IP flottantes et ports réservés limités au besoin réel (7.3) | Pierre |
| R9 | Perte du quorum etcd pendant l'upgrade | 1 | 3 | 3 | Snapshot etcd avant l'upgrade, un CP à la fois | Alexandre |
| R10 | Composants non prêts pour 1.38 au moment de l'upgrade (Cilium ne liste pas encore 1.37), ou 1.38 sortie en retard | 3 | 3 | 9 | 1.38 retenue seulement si aucun composant ne la déclare incompatible et si la répétition du 21/01 passe. Sinon, dernier patch de la version installée, avec l'accord du client. Répétition sur le cluster de test (issue dédiée). Rook n'y est pas installé : il est contrôlé par sa documentation | Alexandre |
| R11 | Sauvegarde jamais restaurée | 2 | 3 | 6 | Tests TR-08, TR-16 et TR-18 datés | Pierre |
| R12 | S3 hors cluster : distribution MinIO arrêtée | 2 | 2 | 4 | Spike en S1 et ADR (Garage, SeaweedFS, RGW séparé) | Pierre |
| R13 | Connaissance concentrée sur une seule personne | 3 | 2 | 6 | Binôme de secours sur les lots indiqués au RACI, revue de PR croisée | Pierre |
| R14 | Période asynchrone : heures réelles inférieures au besoin | 3 | 3 | 9 | Plan par personne (section 10.6), Kanban avec limite de travail en cours, point hebdomadaire, rééquilibrage par binôme puis report annoncé au client | Pierre |
| R15 | Limite de pull Docker Hub | 2 | 2 | 4 | Images épinglées, compte authentifié ou miroir | Valentin |
| R16 | Hausse du prix de la RAM et des NVMe | 3 | 2 | 6 | Mémoire et disques révisables à la commande ferme, sortie sans frais au-delà de 10 % du total du matériel, devis fournisseurs datés, validité de 15 jours | Pierre |
| R17 | Dépassement de charge si le client demande des ajouts | 2 | 2 | 4 | Avenant signé avant tout ajout, planifié seulement si les jalons ne bougent pas | Valentin |
| R18 | Délai d'approvisionnement du matériel (environ 4 semaines, plus les fêtes) | 3 | 2 | 6 | Jalons tenus sur VM, mise en service sur le matériel hors jalons (8.8), délai ferme exigé dans les devis fournisseurs | Pierre |
| R19 | kube-vip en pod statique avec kubeadm 1.29 ou plus : `admin.conf` sans droits pendant `kubeadm init` | 1 | 3 | 3 | Contournement documenté par kube-vip : `super-admin.conf` sur le premier CP pendant l'init, puis retour à `admin.conf`. Procédure écrite dans le playbook, vérifiée au spike J1 | Alexandre |
| R20 | Vault redémarré scellé pendant les drains de l'upgrade, ESO en échec | 3 | 2 | 6 | PDB sur Vault, un worker à la fois, descellement après chaque drain, contrôle `SecretSynced` (7.7) | Pierre |
| R21 | Perte de la clé de chiffrement etcd ou d'un secret de bootstrap, dont la clé de l'autorité interne (une autorité régénérée ferait refuser les certificats sur tous les postes) | 1 | 3 | 3 | Copie hors ligne comme source de vérité, documentée dans le PRA (7.9) | Pierre |
| R22 | OpenStack de l'IUT, seule plateforme de recette : panne ou maintenance pendant un jalon, sans plateforme de secours | 2 | 3 | 6 | Risque accepté. Infrastructure recréée depuis Git par OpenTofu et Ansible (TR-10), preuves (captures, enregistrements) gardées à chaque jalon, client prévenu dès qu'une panne menace un jalon | Pierre |
| R23 | Trafic de la VIP ou des IP MetalLB bloqué par OpenStack : sécurité des ports (la documentation de MetalLB demande de la désactiver), ou IP flottante sur un port non attaché non prise en charge | 2 | 3 | 6 | Ports réservés et paires d'adresses autorisées (VIP seule, plage /28 du pool, adresse de la Gateway seule), testés au spike avant `kubeadm init`, avec une IP flottante. Repli : Gateway de Cilium sur le réseau de l'hôte et IP flottante sur le port d'un worker, sans bascule automatique. Dernier recours, par ADR : sécurité des ports désactivée sur les seuls ports du cluster | Romain |
| R24 | Sortie Internet filtrée par le réseau de l'IUT (DNS public, registres d'images, pkgs.k8s.io), et tous les noeuds derrière une seule adresse (aggrave R15) | 2 | 3 | 6 | Test depuis une VM au spike, résolveurs de l'IUT dans le sous-réseau, images épinglées, compte Docker Hub authentifié | Alexandre |
| R25 | IP flottantes injoignables depuis la salle de démo ou depuis le poste du client | 2 | 3 | 6 | Test depuis la salle avant la revue J1. Repli : démonstration depuis un poste qui joint le réseau externe d'OpenStack | Romain |
| R26 | Poste de démo qui ne résout pas `koy.internal` ou refuse les certificats : réglage DNS absent, certificat de l'autorité non importé, pas de droits d'administration | 2 | 2 | 4 | Procédure d'une page par système (section 13), poste préparé et testé la veille de chaque revue, repli par fichier `hosts` | Romain |
| R27 | Adresse d'une IP flottante changée après une destruction : DNS local et accès cassés | 2 | 2 | 4 | IP flottantes en ressources OpenTofu séparées, protégées contre la destruction, configuration de dnsmasq générée depuis les sorties d'OpenTofu | Alexandre |
| R28 | MTU incohérente, par exemple forcée à 1500 sur le réseau OpenStack : connexions TLS ou téléchargements d'images qui se figent | 2 | 2 | 4 | MTU jamais forcée, contrôle au J1 (`ip link`, `cilium status`, ping sans fragmentation entre deux pods) | Romain |
| R29 | VM S3 en panne : plus de DNS `koy.internal` pour les postes, ni de cible de sauvegarde | 1 | 2 | 2 | dnsmasq sans état, réinstallé par Ansible, VM recréée par OpenTofu, alerte "sauvegarde en échec" (AJ-12), repli par fichier `hosts` | Pierre |
| R30 | Application credential OpenStack divulguée ou expirée pendant la période asynchrone | 1 | 2 | 2 | Rôle `member` seul, expiration après le 29/01/2027, secret sous ansible-vault, gitleaks | Alexandre |
| R31 | Matériel : alimentation de la salle insuffisante (pas de ligne de 63 A, abonnement trop faible, délai de l'électricien) | 2 | 2 | 4 | Questionnaire sur la salle, lignes manquantes posées par l'électricien de VARP, sur devis séparé avant la commande ferme, onduleur de 8 kVA en repli | Pierre |
| R32 | Matériel : climatisation insuffisante ou en panne | 2 | 3 | 6 | 6,1 kW demandés, deux unités conseillées, alerte sur la température d'entrée d'air | Pierre |
| R33 | Matériel : coupure plus longue que l'autonomie, ou arrêt automatique jamais testé | 2 | 3 | 6 | Module de batteries, coupure simulée à la mise en service, niveau de batterie minimal avant le redémarrage | Pierre |
| R34 | Matériel : panne de la carte réseau de données d'un serveur (une seule carte par serveur) | 1 | 2 | 2 | Ceph en 3 copies sur 3 hôtes différents, 3 control planes, garantie sur site | Pierre |
| R35 | Matériel : switch FS en panne, échangé en atelier sans intervention sur site | 1 | 2 | 2 | Paire MLAG, switch de rechange en option (8.7) | Pierre |
| R36 | Matériel : fibre ou équipement du client incompatibles (type, connecteur, débit, agrégat) | 2 | 2 | 4 | Questionnaire sur la salle, modules choisis d'après les réponses avant la commande ferme, repli en 25 ou 10 GbE | Pierre |

# Annexe I. Glossaire (section 18)

| Terme | Définition |
|---|---|
| ADR | Architecture Decision Record : une décision technique écrite, avec son contexte et ses conséquences |
| ansible-vault | Outil d'Ansible qui chiffre des fichiers de secrets pour pouvoir les garder dans le dépôt |
| App-of-apps | Une Application ArgoCD qui déploie toutes les autres |
| ArgoCD | Outil GitOps qui applique au cluster ce qui est décrit dans Git |
| Autorité de certification (CA) | Signe les certificats. Ici, une autorité interne gérée par cert-manager, dont le certificat est importé sur les postes de démo |
| BTU/h | Unité de puissance de chauffe ou de froid utilisée pour la climatisation. 1 kW vaut environ 3 412 BTU/h |
| Bypass de maintenance | Dérivation qui alimente la voie A directement par le secteur, le temps d'intervenir sur l'onduleur |
| CNI | Plugin réseau des pods (ici Cilium) |
| Control plane (CP) | Noeud qui fait tourner l'API Kubernetes, etcd et les contrôleurs |
| CoreDNS | Serveur DNS interne du cluster Kubernetes |
| CRD | Type de ressource ajouté à Kubernetes par un composant |
| DAC | Câble cuivre court, avec ses connecteurs intégrés, pour relier un serveur à un switch |
| dnsmasq | Petit serveur DNS. Ici, il tourne sur la VM S3 et sert la zone `koy.internal` |
| DoD, DoR | Definition of Done, Definition of Ready |
| EBM | Module de batteries supplémentaire de l'onduleur, qui allonge son autonomie |
| etcd | Base clé-valeur qui contient tout l'état du cluster |
| ESO | External Secrets Operator : copie les secrets de Vault dans le cluster |
| Gateway API | Standard Kubernetes pour exposer des applications HTTP, successeur d'Ingress |
| GitOps | Git est la seule source de vérité, et le cluster s'y aligne automatiquement |
| Helm | Gestionnaire de paquets Kubernetes (charts et values) |
| IaC | Infrastructure as Code |
| IP flottante | Adresse du réseau externe d'OpenStack, associée à une adresse interne pour la rendre joignable depuis le réseau de l'IUT |
| IRSA | IAM Roles for Service Accounts, mécanisme d'identité propre à AWS |
| kubeadm | Outil officiel d'installation d'un cluster Kubernetes |
| MetalLB | Fournit des IP de type LoadBalancer hors cloud |
| MLAG | Deux switchs qui fonctionnent comme un seul, pour qu'un serveur puisse se relier aux deux avec un seul agrégat |
| MoSCoW | Priorisation Must, Should, Could, Won't |
| MTU | Taille maximale d'une trame sur un réseau, en général 1500 octets. Les trames de 9000 octets accélèrent les gros transferts |
| Neutron | Service réseau d'OpenStack : réseaux, sous-réseaux, routeurs, ports, IP flottantes, groupes de sécurité |
| OpenStack | Plateforme de cloud privé de l'IUT, qui héberge les VM du projet |
| Operator | Contrôleur qui automatise l'exploitation d'une application (installation, mise à jour, réparation) |
| OSD | Démon Ceph qui gère un disque |
| Paires d'adresses autorisées | Réglage d'un port OpenStack qui laisse passer d'autres adresses que la sienne, comme la VIP ou les IP de MetalLB |
| PDB | PodDisruptionBudget : limite le nombre de pods d'une application arrêtés en même temps lors d'un drain |
| PDU | Bandeau de prises de la baie. Les modèles prévus mesurent la consommation, consultable par le réseau |
| PRA | Plan de reprise d'activité |
| PUE | Rapport entre l'énergie consommée par la salle et celle des équipements informatiques. 1,5 veut dire 50 % de plus pour la climatisation et les pertes |
| RBD, CephFS, RGW | Stockage Ceph en bloc, en fichiers, et en objet (S3) |
| RPO, RTO | Perte de données maximale acceptée, durée de remise en service maximale |
| Secrets de bootstrap | Secrets nécessaires avant que Vault existe, ou après sa perte (section 7.9) |
| Sécurité des ports | Protection d'OpenStack qui bloque le trafic d'une VM dont l'adresse n'est pas celle que le réseau lui a donnée |
| Sync wave | Ordre de déploiement dans ArgoCD |
| Unseal | Déverrouillage de Vault après un démarrage |
| Velero | Outil de sauvegarde et de restauration des ressources et volumes Kubernetes |
| VIP | Adresse IP virtuelle portée par un des control planes et reprise automatiquement par un autre en cas de panne |
| VLAN | Réseau virtuel : plusieurs réseaux séparés sur les mêmes switchs |
| VRRP | Protocole qui partage une adresse de passerelle entre deux équipements : si l'un tombe, l'autre la reprend |
| Spike | Essai technique court, fait avant une tâche pour lever un doute |

# Annexe J. Sources et points non vérifiés (section 20)

* [BdC] Bon de commande "00-Bon de Commande.pdf" (relu le 27/11/2026).
* [Scénario] Hypothèses de contexte communiquées oralement : client de la taille d'Onyxia, serveurs achetés neufs et installés chez lui, salle qui a déjà la fibre et la climatisation, quelques serveurs actuels pas assez puissants. Elles ne figurent pas dans le bon de commande ; nous vous demandons de les confirmer par écrit (Q2).
* [QFQ v2] Répartition des rôles et planning de l'équipe VARP, version du 27/11/2026.
* [Repo] Dépôt et issues : https://github.com/frver0x/RT3-SAE5D03-KUBERNETES (consultés le 27/11/2026). Board : https://github.com/users/frver0x/projects/2.
* [Ancien] Retour d'expérience sur une précédente installation.
* INSEE M2025/05 : https://www.insee.fr/fr/statistiques/8614378.
* Dépôts de paquets Kubernetes : https://pkgs.k8s.io/core:/stable:/v1.37/rpm/ (contenu relevé le 30/11/2026).
* Versions et compatibilités : URLs citées dans le tableau de la section 7.6.
* Cycle des versions de Kubernetes (section 16) : https://kubernetes.io/releases/.
* Réseau OpenStack (sous-réseaux, ports, paires d'adresses autorisées, IP flottantes) : https://docs.openstack.org/api-ref/network/v2/. MetalLB sur OpenStack : https://metallb.io/installation/clouds/. Domaine `.internal` : résolution 2024.07.29.06 de l'ICANN (29/07/2024).
* Prix du matériel : consultations de fournisseurs du 27/11/2026, confirmées à la commande ferme.
* Matériel (dimensions, poids, consommation, autonomie, ports) : fiches techniques et guides des fabricants (Thomas-Krenn, HPE, FS, Eaton, APC) et calculateurs de consommation de Thomas-Krenn, consultés le 27/11/2026.

**Non vérifié à la date de cette version :**
* l'installation réelle des paquets 1.37.3 (seule leur présence dans le dépôt est vérifiée) ;
* la compatibilité des composants avec 1.38, qui n'est pas encore sortie ;
* le fonctionnement sur 1.37.3 de Cilium 1.20.5, de cert-manager 1.21.3, de Vault 2.2.2, de MetalLB 0.16.2, de metrics-server 0.9.1, de kube-prometheus-stack et de kube-vip 1.3.2 (spike J1 pour les composants du cluster 1+1) ;
* l'image Ceph Tentacle 20.2.4 sur la recette ;
* la compatibilité de Velero avec Garage et SeaweedFS, la sortie d'un chart officiel en 1.19, et le fonctionnement de son plugin AWS avec le S3 retenu ;
* les quotas et la politique du projet OpenStack de l'IUT pour le total au pic de la section 8.2 (routeur, IP flottantes, paires d'adresses autorisées) ;
* le passage du trafic de la VIP et de MetalLB avec la sécurité des ports d'OpenStack active (la documentation de MetalLB demande de la désactiver), et une IP flottante sur un port non attaché ;
* la façon de donner à la Gateway une IP fixe du pool de MetalLB ;
* la joignabilité des IP flottantes depuis la salle de démo ;
* les tarifs AWS ;
* l'autonomie réelle de l'onduleur et la durée de l'arrêt propre, calculées à partir des tables d'Eaton, à mesurer par une coupure simulée à la mise en service ;
* la consommation des control planes HPE (estimée) et le poids des serveurs Thomas-Krenn (non publié) ;
* la répartition des prises des PDU entre leurs deux groupes de 16 A, et le port IPMI dédié des workers, à contrôler à la réception ;
* le fonctionnement en paire (MLAG) des switchs FS sans licence, à confirmer par écrit par FS, et la compatibilité des câbles DAC avec les cartes réseau des control planes HPE ;
* le montant du raccordement électrique et de la ligne B, sans devis d'électricien à ce jour ;
* le délai de livraison du matériel ;
* les heures réellement disponibles de l'équipe pendant la période asynchrone.
