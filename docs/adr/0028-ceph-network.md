# ADR-0028 : réseau de Ceph

Statut : accepté le 01/12/2026
Date : 30/11/2026
Auteur : Pierre Urtado
Accord : Alexandre (PR #69)

## Contexte

Ceph, installé avec Rook, fournit les volumes des pods, dont celui de PostgreSQL. Les données ont 3 copies, sur 3 workers différents. En recette, chaque worker a un disque brut pour Ceph.

Le réglage réseau de Rook ne peut plus changer après le premier déploiement. Il faut donc le choisir avant.

En production, le cahier des charges prévoit le VLAN 20 pour Kubernetes et le trafic public de Ceph, et le VLAN 30, non routé, pour la réplication.

## Options

1. Réseau des pods : rien à créer, mais ne teste pas le réseau de la production.
2. Réseau de l'hôte sans séparation : simple, mais la réplication et les applications partagent le même réseau.
3. Réseau de l'hôte avec réplication séparée : proche de la production, mais demande un second réseau sur les workers.

## Décision

Option 3. Les adresses et les réglages Rook viennent de Romain (30/11/2026). Alexandre a donné son accord le 01/12/2026.

* Rook : `network.provider: host`, réseaux choisis par plage d'adresses (`addressRanges`)
* Réseau public : 192.168.50.0/24
* Réseau de réplication : `ceph-cluster-net`, 192.168.52.0/24, sans passerelle, non relié au routeur
* Workers : .21, .22 et .23 sur une seconde interface

Sur OpenStack, il n'y a pas de VLAN à configurer dans les VM : le réseau Neutron dédié est isolé des autres, ce qui équivaut au VLAN 30 prévu en production.

Le réseau et la seconde carte des workers sont créés par OpenTofu (PR #68). Au 01/12/2026, ils sont en place sur worker-1.

## Conséquences

* Le groupe de sécurité laisse passer tout le trafic IPv4 entre les VM du cluster, sur les deux réseaux.
* Les démons Ceph écoutent directement sur les workers : les NetworkPolicies classiques ne les protègent pas.
* La recette ne teste pas les trames de 9000 octets prévues en production. Le MTU attendu est de 1442.
* `infra/ceph/rook-ceph-cluster/values.yaml` suit cette décision (PR #69).

## À vérifier avant le déploiement

* L'adresse 192.168.52.x sur chaque worker : `ip -4 a`. La carte est `ens8` sur worker-1.
* Le MTU : `openstack network show ceph-cluster-net -c mtu`.
