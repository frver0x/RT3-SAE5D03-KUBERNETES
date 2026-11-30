# ORDRE DU JOUR DU RDV CLIENT J0

|  |  |
| --- | --- |
| **Objet** | RDV de cadrage J0 du projet Koy : présentation et validation du cahier des charges v0.1 |
| **Date et heure** | Lundi 30/11/2026, 14 h 00 |
| **Lieu** | B202 |
| **Durée** | 1 h 30 |
| **Participants VARP** | Pierre Urtado, Scrum Master, anime le RDV<br>Valentin Malot, Product Owner<br>Alexandre, équipe de développement (infrastructure, cluster)<br>Romain, équipe de développement (réseau, observabilité) |
| **Participants Kubenstein** | Cyril Lopez, directeur technique |

### 1. Objectifs du RDV

Ces objectifs reprennent le critère de validation du jalon J0 (cahier des charges, section 12.1) :

* **Présenter le cahier des charges v0.1 et le faire valider.** Une fois validé, il est figé par le tag Git cdc-v0.1.
* **Obtenir vos réponses aux questions de la section 21**, en priorité celles dont dépend le sprint 1.
* **Vérifier avec vous que le board du projet est conforme** à l'avancement réel.

Nous présentons aussi le devis DEV-2026-001 et les deux contrats, pour recueillir vos remarques.

### 2. Déroulé proposé

| # | Sujet | Présenté par | Durée |
| --- | --- | --- | --- |
| 1 | Ouverture : tour de table, objectifs, ordre du jour | Pierre Urtado (SM) | 5 min |
| 2 | Cahier des charges v0.1 : contexte, périmètre, exigences EX-01 à EX-40, priorités (MoSCoW) | Valentin Malot (PO) | 15 min |
| 3 | Architecture du cluster : VM sur l'OpenStack de l'IUT, kubeadm 3 + 3, etcd intégré, adresse virtuelle de l'API, versions et upgrade de Kubernetes | Alexandre | 5 min |
| 4 | Architecture réseau : réseau OpenStack fourni par VARP, plan d'adressage, Cilium, MetalLB, Gateway API, DNS local et autorité de certification interne | Romain | 5 min |
| 5 | Devis DEV-2026-001, contrats de prestation et de maintenance | Pierre Urtado (SM) | 10 min |
| 6 | Organisation Scrum, contrôle du board, planning des jalons J1 à J4 | Pierre Urtado (SM) | 10 min |
| 7 | Questions au client (partie 3) | Valentin Malot (PO) et l'équipe | 25 min |
| 8 | Décisions : validation du cahier des charges v0.1, changements demandés | Valentin Malot (PO) | 10 min |
| 9 | Suite et prochain RDV | Pierre Urtado (SM) | 5 min |

### 3. Questions à trancher

Le sprint 1, la validation du cahier des charges et le choix du matériel dépendent de ces questions. Q2 et Q3 vous demandent de valider nos choix de plateforme, de réseau, de DNS et de certificats. La liste complète (Q1 à Q17) est dans la section 21 du cahier des charges.

| N° | Question | Ce qui en dépend |
| --- | --- | --- |
| Q1 | "v1.3" veut-il dire Kubernetes 1.30 ? Cette version et la 1.31 ne reçoivent plus de correctifs de sécurité. Acceptez-vous par écrit, au même prix, l'installation de 1.37.3, puis l'upgrade en 1.38 en janvier si les composants suivent, sinon au dernier patch de 1.37 ? Si le spike montre un blocage, acceptez-vous l'installation de 1.36.7, puis l'upgrade en 1.37 si le blocage est levé, sinon au dernier patch de 1.36 ? | Cluster 1+1 du sprint 1, risque R1 |
| Q2 | Validez-vous la livraison des jalons J1 à J4 sur VM, sur l'OpenStack de l'IUT seul, sans plateforme de secours, et le matériel comme proposition chiffrée ? Pour le matériel : chez vous, dans une salle qui a déjà la fibre et la climatisation ? | VM du cluster 1+1, mardi 01/12, risque R22 |
| Q3 | Validez-vous que VARP fournit et choisit tout le réseau du projet sur l'OpenStack de l'IUT (réseau, routeur, plages de l'adresse virtuelle et de MetalLB, résolveurs DNS des VM, IP flottantes) ? Validez-vous des noms en local, dans la zone koy.internal servie par notre DNS, et des certificats émis par une autorité interne, sans certificat signé publiquement ? Vos postes de démo pourront-ils utiliser ce DNS et importer le certificat de l'autorité ? | Réseau et plan d'adressage, mardi 01/12 ; postes de démo, risque R26 |
| Q4 | Pouvez-vous fournir un export de la source EKS ? Sinon, validez-vous notre cluster "eks-sim" comme source ? | Migration (EX-01), risque R2 |
| Q8 | HashiCorp Vault vous convient-il ? Acceptez-vous les secrets de bootstrap sous ansible-vault ? Voulez-vous détenir une part d'unseal ? | Lot secrets (EX-27) |
| Q12 | La méthode hybride (Scrum en sprint, Kanban en asynchrone) vous convient-elle ? Voulez-vous un accès au board ? La définition d'un écart (section 10.8) vous convient-elle ? | Contrôle du board, critère du J0 |
| Q13 | Le dépôt GitHub du projet est public et vous est remis avec les livrables. Il contient aussi le cahier des charges, le devis et les contrats, donc les prix. Cela vous convient-il ? | Accès au dépôt (EX-28) |
| Q14 | Validez-vous les ajouts hors bon de commande inclus dans le socle (OpenTofu, Ansible, kube-vip, External Secrets, cert-manager, Gateway API, metrics-server, alertes minimales, DNS local) ? | Périmètre du socle |
| Q15 | Retenez-vous le matériel (3 + 6 ou 3 + 3) et sa mise en production ? Prenez-vous l'abonnement de maintenance, et dans quelle formule ? | Devis et contrats, offre matériel valable jusqu'au 15/12/2026 |
| Q16 | Quel format de rendu et quels critères d'acceptation attendez-vous ? Pour la démonstration finale du 29/01/2027 : quels horaire, durée et déroulé ? | Démonstration finale (J4) |

Les réponses sont reprises dans le compte rendu. Une question non tranchée le 30/11 y figure avec sa date de réponse.

### 4. Documents transmis avant le RDV

* Cahier des charges Koy v0.1 du 30/11/2026 et ses annexes A à J
* Devis DEV-2026-001 : prestation au forfait, abonnement de maintenance au choix, matériel en option
* Contrat de prestation CTR-PRE-2026-001
* Contrat de maintenance CTR-MAI-2026-001

### 5. Suite

* **Sprint planning du sprint 1** (1 h), juste après le RDV : l'équipe VARP fixe l'objectif du sprint à partir de vos réponses.
* **Compte rendu** envoyé par mail pour validation. Si des changements sont demandés, le cahier des charges passe en v0.2. Votre mail de validation vaut signature du cahier des charges (section 19).
* **Questionnaire sur la salle d'hébergement**, envoyé seulement si vous retenez le matériel de production (cahier des charges, section 21) : fibre et réseau, électricité, froid, bâtiment et livraison, emplacement du serveur de sauvegarde, règles de nommage. Vos réponses fixent les derniers choix avant la commande ferme : modules optiques, plages d'adresses de production, raccordement électrique.
* **Prochain RDV : revue J1**, le vendredi 04/12/2026, heure et salle à fixer ensemble. Démonstration du cluster 1+1 : 1 control plane et 1 worker Ready, Cilium opérationnel, adresse virtuelle de l'API en place, configuration dans Git.

Contact avant le RDV : Pierre Urtado, Scrum Master.
