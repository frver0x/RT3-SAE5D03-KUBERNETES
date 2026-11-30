# ADR-0028 : réseau de Ceph

Statut : proposé
Date : 30/11/2026
Auteur : Pierre Urtado

## Contexte

Ceph, installé avec Rook, fournit les volumes des pods, dont celui de PostgreSQL. Les données ont 3 copies, sur 3 workers différents. En recette, chaque worker a un disque brut pour Ceph.

Le réglage réseau de Rook ne peut plus changer après le premier déploiement. Il faut donc le choisir avant.

En production, le cahier des charges prévoit le VLAN 20 pour Kubernetes et le trafic public de Ceph, et le VLAN 30, non routé, pour la réplication.

## Options

1. Réseau des pods : rien à créer, mais ne teste pas le réseau de la production.
2. Réseau de l'hôte sans séparation : simple, mais la réplication et les applications partagent le même réseau.
3. Réseau de l'hôte avec réplication séparée : proche de la production, mais demande un second réseau sur les workers.

## Décision

Option 3. Les adresses et les réglages Rook viennent de Romain (30/11/2026). Il reste l'accord d'Alexandre pour la seconde carte des workers.

* Rook : `network.provider: host`
* Réseau public : 192.168.50.0/24
* Réseau de réplication : `ceph-cluster-net`, 192.168.52.0/24, sans passerelle, non relié au routeur
* Workers : .21, .22 et .23 sur une seconde interface

Sur OpenStack, il n'y a pas de VLAN à configurer dans les VM : le réseau Neutron dédié est isolé des autres, ce qui équivaut au VLAN 30 prévu en production.

Au 30/11/2026, ce réseau n'est pas encore créé et les workers n'ont qu'une interface. Il doit l'être avant le premier déploiement de Ceph.

## Conséquences

* OpenTofu doit créer le réseau et la seconde carte des 3 workers, sans passerelle par défaut sur cette carte.
* Le groupe de sécurité doit autoriser les ports de Ceph entre les workers sur les deux réseaux.
* Les démons Ceph écoutent directement sur les workers : les NetworkPolicies classiques ne les protègent pas.
* La recette ne teste pas les trames de 9000 octets prévues en production. Le MTU attendu est de 1442.
* `platform/storage/rook-ceph-cluster/values.yaml` doit suivre cette décision.

## À confirmer

* Le nom de l'interface (probablement `ens4`).
* Le MTU : `openstack network show ceph-cluster-net -c mtu`.
* La date d'ajout de la seconde carte, avec Alexandre.
