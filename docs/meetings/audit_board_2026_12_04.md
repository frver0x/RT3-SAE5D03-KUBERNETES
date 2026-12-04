# Audit du board du 04/12/2026

* Produit par `tools/board_audit/audit_board.py` le 04/12/2026 11:31 (heure de Paris), en lecture seule : rien n'a été modifié sur GitHub.
* Dépôt : `frver0x/RT3-SAE5D03-KUBERNETES`. Board : GitHub Projects n°2 de `frver0x`.
* Mode : sprint, seuil d'inactivité de 48 h.
* Les écarts sont ceux de la section 10.8 du cahier des charges. Pierre3474 corrige les siens et signale les autres à leur responsable.
* Commande : `python3 tools/board_audit/audit_board.py --mode sprint --out docs/meetings/audit_board_2026_12_04.md`

## Ce qui a été analysé

| Élément | Nombre | Détail |
|---|---|---|
| Issues du dépôt | 45 | 29 ouvertes, 16 fermées |
| Cartes du board | 73 | Backlog : 7, In progress : 7, In review : 4, Done : 55 ; 26 issues, 47 PR, 0 brouillons |
| Cartes "In progress" contrôlées (règle 1) | 7 | 0 non contrôlable(s) |
| Pull requests | 49 | 1 ouvertes, 44 fusionnées, 4 fermées sans fusion |
| Commits examinés | 147 | branches : copilot/deploy-monitoring-system, docs/adr-0028-accepte, docs/adr-0028, docs/avenant-adr-0026, docs/client, docs/client-v0.2, docs/devis_v1_2, feat/ceph-csi-drivers, feat/ceph-dossier-tests, feat/rook-ceph-cluster, feat/rook-operator, fix/gitignore, fix/playbooks-variables, frver0x-patch-1, git/update, hotfix/fix-00, infra/Cilium, infra/MetalLB, infra/ansible, infra/ansible-metallb-argocd, infra/autorite-hors-repo, infra/ceph-ansible, infra/gateway-cert-manager, infra/opentofu-1plus1, infra/opentofu-plan-adressage, infra/reseau-ceph, infra/schemas-reseau-previsionnels, infra/shell_scripts, infra/taille-disques, infra/tofu, infra/vm-dns, infra/vm-s3, infra/worker-flavor, main ; plus les commits des PR |

## Synthèse des écarts

| Règle | Écarts | À corriger par Pierre3474 | À signaler aux autres |
|---|---|---|---|
| 1. Carte "In progress" sans activité au-delà du seuil (48 h) | 4 | 1 | 3 |
| 2. Issue ouverte absente du board | 12 | 0 | 12 |
| 3. PR qui ne référence aucune issue | 31 | 1 | 30 |
| 4. Issue créée après le premier commit qui la concerne | 0 | 0 | 0 |
| 5. Issue fermée sans PR (hors tâche sans code) | 6 | 0 | 6 |
| **Total** | **53** | **2** | **51** |

## Écarts à corriger par Pierre3474

Ce sont les écarts où Pierre3474 figure dans la colonne "À corriger par".

### Règle 1 : Carte "In progress" sans activité au-delà du seuil

Correction attendue : le responsable commente l'issue (avancement ou blocage) ou remet la carte dans la bonne colonne.

| N° | Titre | Responsable | Preuve (dates) | À corriger par |
|---|---|---|---|---|
| #36 | Mettre en place la gestion commerciale (Dolibarr) | Pierre3474 | dernière activité : commentaire de Pierre3474 le 30/11/2026 10:16 ; dernier changement de colonne : 27/11/2026 11:41 ; sans activité depuis 4 j 1 h (seuil 2 j) | Pierre3474 |

### Règle 3 : PR qui ne référence aucune issue

Correction attendue : l'auteur ajoute "Refs #n" ou "Closes #n" dans la description de la PR. S'il n'existait aucune issue, l'écart est consigné dans le CR d'audit.

| N° | Titre | Responsable | Preuve (dates) | À corriger par |
|---|---|---|---|---|
| PR #15 | Conventions du projet : rôles, méthode, modèles d'issue et de PR, CODEOWNERS, ADR | Pierre3474, auteur de la PR | ouverte le 27/11/2026 09:46 par Pierre3474, fermée sans fusion le 27/11/2026 09:48 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | Pierre3474 |

## Écarts des autres membres, à signaler

Pierre3474 ne les corrige pas : il les signale à la personne de la colonne "À corriger par".

### Règle 1 : Carte "In progress" sans activité au-delà du seuil

Correction attendue : le responsable commente l'issue (avancement ou blocage) ou remet la carte dans la bonne colonne.

| N° | Titre | Responsable | Preuve (dates) | À corriger par |
|---|---|---|---|---|
| #37 | Plan d'adressage du projet | Pillar-Nebula | dernière activité : PR #45 fusionnée le 30/11/2026 10:23 ; dernier changement de colonne : 27/11/2026 11:43 ; sans activité depuis 4 j 1 h (seuil 2 j) | Pillar-Nebula |
| #1 | Créer l'infrastructure sur OpenStack | NNNoak | dernière activité : commentaire de NNNoak le 01/12/2026 08:46 ; dernier changement de colonne : 27/11/2026 17:40 ; sans activité depuis 3 j 2 h (seuil 2 j) | NNNoak |
| #20 | Gateway API via Cilium | Pillar-Nebula | dernière activité : aucune ; dernier changement de colonne : 30/11/2026 15:04 ; sans activité depuis 3 j 20 h (seuil 2 j) | Pillar-Nebula |

### Règle 2 : Issue ouverte absente du board

Correction attendue : le responsable ajoute l'issue au board n°2 et remplit ses champs (Priority, Size, Estimate, jalon), ou la ferme en "duplicate" si elle fait doublon. Une sous-issue compte aussi : elle doit être sur le board, même si son parent y est.

| N° | Titre | Responsable | Preuve (dates) | À corriger par |
|---|---|---|---|---|
| #7 | Construction du cluster complet | Pillar-Nebula, auteur de l'issue, aucun responsable assigné | ouverte, créée le 27/11/2026 09:23 par Pillar-Nebula ; retirée d'un board le 27/11/2026 09:26 par frver0x | Pillar-Nebula |
| #13 | Déployer un système de monitoring (Prometheus, Grafana) pour le cluster | frver0x, Pillar-Nebula | ouverte, créée le 27/11/2026 09:43 par frver0x ; retirée d'un board le 27/11/2026 09:47 par frver0x | frver0x, Pillar-Nebula |
| #16 | Plan d'adressage : réseau des nœuds | Pillar-Nebula | ouverte, créée le 27/11/2026 09:50 par Pillar-Nebula ; retirée d'un board le 27/11/2026 11:43 par Pillar-Nebula | Pillar-Nebula |
| #17 | Plan d'adressage : podSubnet | Pillar-Nebula | ouverte, créée le 27/11/2026 09:50 par Pillar-Nebula ; retirée d'un board le 27/11/2026 11:43 par Pillar-Nebula | Pillar-Nebula |
| #18 | Plan d'adressage : pool MetalLB hors plage DHCP | Pillar-Nebula | ouverte, créée le 27/11/2026 09:51 par Pillar-Nebula ; retirée d'un board le 27/11/2026 11:43 par Pillar-Nebula | Pillar-Nebula |
| #21 | kube-prometheus-stack avec stockage sur Ceph. | Pillar-Nebula | ouverte, créée le 27/11/2026 09:59 par Pillar-Nebula ; retirée d'un board le 27/11/2026 10:02 par frver0x | Pillar-Nebula |
| #24 | Déployer Loki pour le stockage | Pillar-Nebula | ouverte, créée le 27/11/2026 10:02 par frver0x ; retirée d'un board le 27/11/2026 10:07 par Pillar-Nebula ; sous-issue de #23 (sur le board) | Pillar-Nebula |
| #25 | Déployer Prometheus sur le cluster | Pillar-Nebula | ouverte, créée le 27/11/2026 10:03 par frver0x ; retirée d'un board le 27/11/2026 10:07 par Pillar-Nebula ; sous-issue de #23 (sur le board) | Pillar-Nebula |
| #26 | Déployer Grafana dans le cluster | Pillar-Nebula | ouverte, créée le 27/11/2026 10:04 par frver0x ; retirée d'un board le 27/11/2026 10:07 par Pillar-Nebula ; sous-issue de #23 (sur le board) | Pillar-Nebula |
| #28 | Gestion perso des alertes | Pillar-Nebula | ouverte, créée le 27/11/2026 10:04 par Pillar-Nebula ; retirée d'un board le 27/11/2026 10:05 par frver0x | Pillar-Nebula |
| #29 | Déployer un système d'alertes | Pillar-Nebula | ouverte, créée le 27/11/2026 10:05 par frver0x ; retirée d'un board le 27/11/2026 10:06 par frver0x | Pillar-Nebula |
| #30 | Gestion des alertes | Pillar-Nebula | ouverte, créée le 27/11/2026 10:07 par Pillar-Nebula ; retirée d'un board le 27/11/2026 10:07 par Pillar-Nebula ; sous-issue de #23 (sur le board) | Pillar-Nebula |

### Règle 3 : PR qui ne référence aucune issue

Correction attendue : l'auteur ajoute "Refs #n" ou "Closes #n" dans la description de la PR. S'il n'existait aucune issue, l'écart est consigné dans le CR d'audit.

| N° | Titre | Responsable | Preuve (dates) | À corriger par |
|---|---|---|---|---|
| PR #42 | infra: module OpenTofu du cluster 1+1 sur OpenStack | NNNoak, auteur de la PR | ouverte le 27/11/2026 17:44 par NNNoak, fusionnée le 27/11/2026 17:48 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | NNNoak |
| PR #43 | Ajout de la topologie réseau prévisionnelle | Pillar-Nebula, auteur de la PR | ouverte le 27/11/2026 17:52 par Pillar-Nebula, fermée sans fusion le 27/11/2026 17:54 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | Pillar-Nebula |
| PR #44 | Ajout de la topologie réseau prévisionnelle | frver0x, auteur de la PR | ouverte le 27/11/2026 17:55 par frver0x, fusionnée le 27/11/2026 17:56 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #47 | Résolution de bugs importants. | frver0x, auteur de la PR | ouverte le 30/11/2026 10:17 par frver0x, fusionnée le 30/11/2026 10:22 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #48 | Test Préliminaire local de Cilium | Pillar-Nebula, auteur de la PR | ouverte le 30/11/2026 10:28 par Pillar-Nebula, fusionnée le 30/11/2026 10:35 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | Pillar-Nebula |
| PR #49 | infra: alignement sur le plan d'adressage de Romain et accès admin en /16 | NNNoak, auteur de la PR | ouverte le 30/11/2026 11:00 par NNNoak, fusionnée le 30/11/2026 11:01 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | NNNoak |
| PR #50 | Infra/cilium | frver0x, auteur de la PR | ouverte le 30/11/2026 11:01 par frver0x, fusionnée le 30/11/2026 11:02 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #52 | Infra/cilium | frver0x, auteur de la PR | ouverte le 30/11/2026 11:20 par frver0x, fusionnée le 30/11/2026 11:20 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #54 | Add kubectl configuration, CRI-O runtime, and routing script | frver0x, auteur de la PR | ouverte le 30/11/2026 11:59 par frver0x, fusionnée le 30/11/2026 12:00 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #58 | Ajout du playbook Ansible pour l'installation des pauqets pour le clu… | frver0x, auteur de la PR | ouverte le 30/11/2026 16:13 par frver0x, fusionnée le 30/11/2026 16:13 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #59 | Modification de OpenTofu pour Ansible | frver0x, auteur de la PR | ouverte le 30/11/2026 16:16 par frver0x, fusionnée le 30/11/2026 16:16 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #60 | Correction du providers.tf | frver0x, auteur de la PR | ouverte le 30/11/2026 16:21 par frver0x, fusionnée le 30/11/2026 16:21 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #62 | Patch d'un bug concernant les clés SSH et le fichier variables.tf | frver0x, auteur de la PR | ouverte le 30/11/2026 16:32 par frver0x, fusionnée le 30/11/2026 16:32 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #64 | Infra/cilium | Pillar-Nebula, auteur de la PR | ouverte le 30/11/2026 17:01 par Pillar-Nebula, fusionnée le 30/11/2026 17:09 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | Pillar-Nebula |
| PR #67 | fix: playbooks en un seul document YAML, nom de la clé générée, kube_… | NNNoak, auteur de la PR | ouverte le 30/11/2026 17:30 par NNNoak, fusionnée le 30/11/2026 17:31 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | NNNoak |
| PR #68 | infra: réseau de réplication Ceph ceph-cluster-net (ADR-0028) | NNNoak, auteur de la PR | ouverte le 30/11/2026 17:44 par NNNoak, fusionnée le 30/11/2026 17:46 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | NNNoak |
| PR #73 | Ensemble de document pour l'ajout de Cilium | Pillar-Nebula, auteur de la PR | ouverte le 02/12/2026 08:15 par Pillar-Nebula, fusionnée le 02/12/2026 08:23 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | Pillar-Nebula |
| PR #74 | Infra/ansible | frver0x, auteur de la PR | ouverte le 02/12/2026 08:22 par frver0x, fusionnée le 02/12/2026 08:24 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #75 | infra: VM S3 pour les sauvegardes (module OpenTofu séparé) | NNNoak, auteur de la PR | ouverte le 02/12/2026 08:40 par NNNoak, fusionnée le 02/12/2026 08:49 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | NNNoak |
| PR #76 | Update README.md | frver0x, auteur de la PR | ouverte le 02/12/2026 08:57 par frver0x, fusionnée le 02/12/2026 08:58 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #78 | Upload des conf MetalLB appliquées sur l'infra | Pillar-Nebula, auteur de la PR | ouverte le 02/12/2026 09:48 par Pillar-Nebula, fusionnée le 02/12/2026 14:48 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | Pillar-Nebula |
| PR #80 | Modification du variables.tf pour être conforme au CDC | frver0x, auteur de la PR | ouverte le 02/12/2026 10:01 par frver0x, fusionnée le 02/12/2026 10:04 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #82 | infra: disques Ceph à 100 Go et disque S3 à 200 Go (CDC 8.2) | NNNoak, auteur de la PR | ouverte le 02/12/2026 10:35 par NNNoak, fusionnée le 02/12/2026 11:18 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | NNNoak |
| PR #83 | infra: workers sur le gabarit k8s.worker (4 vCPU, 16 Go, CDC 8.2) | NNNoak, auteur de la PR | ouverte le 02/12/2026 10:54 par NNNoak, fusionnée le 02/12/2026 11:18 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | NNNoak |
| PR #85 | Infra/ansible metallb argocd | frver0x, auteur de la PR | ouverte le 02/12/2026 15:58 par frver0x, fusionnée le 02/12/2026 16:01 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #86 | Infra/tofu | frver0x, auteur de la PR | ouverte le 02/12/2026 17:16 par frver0x, fusionnée le 03/12/2026 08:12 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #88 | Ajout du plan d'adressage Ceph | Pillar-Nebula, auteur de la PR | ouverte le 04/12/2026 08:58 par Pillar-Nebula, fusionnée le 04/12/2026 08:59 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | Pillar-Nebula |
| PR #90 | Infra/tofu | frver0x, auteur de la PR | ouverte le 04/12/2026 10:29 par frver0x, fusionnée le 04/12/2026 10:30 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | frver0x |
| PR #91 | Ansible GatewayAPI/Cert | Pillar-Nebula, auteur de la PR | ouverte le 04/12/2026 10:37 par Pillar-Nebula, fusionnée le 04/12/2026 10:42 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | Pillar-Nebula |
| PR #94 | Fix(ansible): autorité koy-ca lue hors du dépôt (~/.koy-ca) | Pillar-Nebula, auteur de la PR | ouverte le 04/12/2026 11:29 par Pillar-Nebula, fusionnée le 04/12/2026 11:30 ; aucun #n vers une issue dans le titre ou la description, aucune issue liée | Pillar-Nebula |

### Règle 5 : Issue fermée sans PR (hors tâche sans code)

Correction attendue : avec du code, rouvrir l'issue et la faire fermer par une PR "Closes #n" ; sans code, appliquer la règle "tâche sans code" (label, fermeture par le Product Owner, lien vers la preuve).

| N° | Titre | Responsable | Preuve (dates) | À corriger par |
|---|---|---|---|---|
| #4 | Créer le board Kanban | frver0x | fermée le 30/11/2026 08:46 par frver0x ; aucune PR fusionnée liée ; pas de label sans-code | frver0x |
| #5 | Déplolyer le cluster Kubernetes avec Kubeadm | NNNoak | fermée le 02/12/2026 16:18 par frver0x ; aucune PR fusionnée liée ; pas de label sans-code | NNNoak |
| #11 | Cilium en Helm | Pillar-Nebula | fermée le 02/12/2026 16:20 par frver0x ; aucune PR fusionnée liée ; pas de label sans-code | Pillar-Nebula |
| #38 | Adressage ip du cluster k8s | Pillar-Nebula | fermée le 30/11/2026 10:01 par Pillar-Nebula ; aucune PR fusionnée liée ; pas de label sans-code | Pillar-Nebula |
| #40 | Adressage partie CEPH | Pillar-Nebula | fermée le 04/12/2026 08:53 par Pillar-Nebula ; aucune PR fusionnée liée ; pas de label sans-code | Pillar-Nebula |
| #41 | Créer l'infrastructure 1 worker 1 cp | NNNoak, auteur de l'issue, aucun responsable assigné | fermée le 30/11/2026 08:46 par frver0x ; aucune PR fusionnée liée ; pas de label sans-code | NNNoak |

### À signaler, par personne

* NNNoak : règle 1 : #1 ; règle 3 : PR #42, PR #49, PR #67, PR #68, PR #75, PR #82, PR #83 ; règle 5 : #5, #41.
* Pillar-Nebula : règle 1 : #37, #20 ; règle 2 : #7, #13, #16, #17, #18, #21, #24, #25, #26, #28, #29, #30 ; règle 3 : PR #43, PR #48, PR #64, PR #73, PR #78, PR #88, PR #91, PR #94 ; règle 5 : #11, #38, #40.
* frver0x : règle 2 : #13 ; règle 3 : PR #44, PR #47, PR #50, PR #52, PR #54, PR #58, PR #59, PR #60, PR #62, PR #74, PR #76, PR #80, PR #85, PR #86, PR #90 ; règle 5 : #4.

## Règle 1 : détail des cartes "In progress"

Le délai part de la plus récente des deux dates : dernière activité ou dernier changement de colonne. La dernière colonne indique quand la carte deviendra un écart si rien ne bouge.

| N° | Titre | Responsable | Dernière activité | Dernier changement de colonne | Sans activité depuis | Devient un écart le |
|---|---|---|---|---|---|---|
| #36 | Mettre en place la gestion commerciale (Dolibarr) | Pierre3474 | commentaire de Pierre3474 le 30/11/2026 10:16 | 27/11/2026 11:41 | 4 j 1 h | 02/12/2026 10:16 (écart) |
| #37 | Plan d'adressage du projet | Pillar-Nebula | PR #45 fusionnée le 30/11/2026 10:23 | 27/11/2026 11:43 | 4 j 1 h | 02/12/2026 10:23 (écart) |
| #20 | Gateway API via Cilium | Pillar-Nebula | aucune | 30/11/2026 15:04 | 3 j 20 h | 02/12/2026 15:04 (écart) |
| #1 | Créer l'infrastructure sur OpenStack | NNNoak | commentaire de NNNoak le 01/12/2026 08:46 | 27/11/2026 17:40 | 3 j 2 h | 03/12/2026 08:46 (écart) |
| #2 | Mettre en place la chaîne CI/CD | frver0x | PR #70 fusionnée le 01/12/2026 09:52 | 02/12/2026 16:19 | 1 j 19 h | 04/12/2026 16:19 |
| #3 | Déployer une solution de gestion de secrets | Pierre3474 | commit 6159093 référencé le 02/12/2026 17:26 | 02/12/2026 16:19 | 1 j 18 h | 04/12/2026 17:26 |
| #9 | Déployer le stockage Ceph | Pierre3474 | PR #89 fusionnée le 04/12/2026 11:00 | 30/11/2026 17:31 | 31 min | 06/12/2026 11:00 |

## Pour information (non comptés comme écarts)

### Issues fermées en "not planned" ou "duplicate"

Elles sont hors règle 5 : elles n'ont pas été réalisées. À vérifier à la main qu'aucun travail n'a été fait dessus.

| N° | Titre | Fermée le | Par | Raison | Dernier commentaire |
|---|---|---|---|---|---|
| #8 | Réseau, TLS et observabilité | 27/11/2026 09:34 | Pierre3474 | not planned | aucun |
| #10 | OpenTofu : VM sur OpenStack, 2e disque brut sur chaque worker pour Ceph | 27/11/2026 09:33 | Pierre3474 | duplicate | aucun |
| #31 | Rook-Ceph en Helm + StorageClass par défaut | 27/11/2026 10:21 | Pierre3474 | not planned | Regroupée dans #9 (une case de la carte). |
| #32 | Ceph RGW : bucket S3 pour Velero | 27/11/2026 10:22 | Pierre3474 | not planned | Regroupée dans #9 (une case de la carte). |
| #33 | VM MinIO hors cluster + Velero (2 emplacements, rétention) | 27/11/2026 10:23 | Pierre3474 | not planned | Regroupée dans #6 (une case de la carte). |
| #34 | Snapshots etcd planifiés, copiés sur les deux S3 | 27/11/2026 10:23 | Pierre3474 | not planned | Regroupée dans #6 (une case de la carte). |
| #35 | Test de restauration (namespace + etcd) et doc PRA | 27/11/2026 10:23 | Pierre3474 | not planned | Regroupée dans #6 (une case de la carte). |

### Exceptions "tâche sans code" acceptées

Aucune.

### Cartes non contrôlées par la règle 1

Aucune.

## Règle "tâche sans code"

La section 10.5 du cahier des charges prévoit une exception pour les tâches sans code (devis, CR, RDV, audit, cahier des charges). Le script la reconnaît ainsi. Une issue fermée sans PR fusionnée n'est pas un écart si les trois conditions sont réunies :

1. elle porte le label `sans-code` ;
2. elle a été fermée par le Product Owner, frver0x ;
3. un de ses commentaires contient un lien vers la preuve (document Drive, CR).

S'il manque une condition, c'est un écart et la preuve dit laquelle. Les issues fermées en "not planned" ou "duplicate" ne sont pas des tâches terminées : elles sortent de la règle 5 et sont listées plus haut.

Le label, le contrôle de la personne qui ferme et la sortie des issues "not planned" ou "duplicate" sont des choix de l'équipe : le cahier des charges ne les précise pas. Ils sont à valider en équipe, puis à présenter au client avec la question Q12 (section 21).

## Limites des contrôles

Une PR est "liée" à une issue si GitHub la relie à l'issue (mot-clé de fermeture ou panneau Development), si son titre ou sa description cite #n, ou si elle mentionne l'issue (référence croisée). Seules les PR du même dépôt comptent.

| Règle | Ce que le script vérifie | Ce qu'il ne voit pas |
|---|---|---|
| 1. Carte "In progress" sans activité au-delà du seuil | Activité prise en compte : commentaires sur l'issue (hors robots), commits dont le message cite #n, commits référencés dans l'issue, PR liées (ouverture, fermeture, commits, commentaires, relectures). Le délai part de la plus récente de ces dates ou du dernier changement de colonne de la carte, à défaut de la création de l'issue. | Le travail non poussé, les échanges hors GitHub. L'événement de changement de colonne ne dit ni quel board ni quelle colonne : le dernier est supposé être l'entrée en "In progress". Le mode (sprint ou asynchrone) est choisi à la main. Les brouillons du board ne sont pas contrôlés. |
| 2. Issue ouverte absente du board | Compare les issues ouvertes du dépôt avec les cartes du board n°2. Indique aussi si l'issue est une sous-issue, et si son parent est sur le board. | Les issues d'un autre dépôt. Le fait qu'une carte soit dans la bonne colonne. |
| 3. PR qui ne référence aucune issue | Cherche un #n qui désigne une issue (pas une PR) dans le titre et la description de la PR, et les issues liées par GitHub (mot-clé de fermeture ou panneau Development). | Les messages de commit ne sont pas lus : c'est la description de la PR qui compte, comme pour le contrôle de la CI (AJ-20). Une référence écrite sous la forme d'un lien complet vers un autre dépôt n'est pas reconnue. |
| 4. Issue créée après le premier commit qui la concerne | Commits qui concernent #n : message qui cite #n, commits d'une PR liée, commits référencés dans l'issue. Compare la date d'auteur du plus ancien avec la date de création de l'issue. | Un commit qui ne cite aucune issue et n'appartient à aucune PR liée. Les commits jamais poussés. La date d'auteur vient de l'horloge du poste. Une PR qui cite une issue en passant rattache tous ses commits à cette issue. |
| 5. Issue fermée sans PR (hors tâche sans code) | Une issue fermée est conforme si une PR liée a été fusionnée, ou si elle remplit les trois conditions de la tâche sans code. Les issues fermées en "not planned" ou "duplicate" sont listées à part. | Une PR d'un autre dépôt. Le fait que le lien de preuve ouvre bien le bon document. Une fermeture en "not planned" utilisée pour cacher un travail fait : la liste à part sert à le vérifier à la main. |
