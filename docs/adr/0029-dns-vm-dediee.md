# ADR-0029 : VM dédiée au DNS local

Statut : accepté le 03/12/2026
Date : 02/12/2026
Auteur : Pierre Urtado
Accord : Alexandre (PR #81)
Modifie : ADR-0026 (annexes v0.2, section 7.10)

## Contexte

L'ADR-0026 sert la zone `koy.internal` avec dnsmasq sur la VM S3, hors du cluster. La VM S3 porte donc deux rôles : la cible des sauvegardes et le DNS des postes de démo.

Une panne de la VM S3 coupe les deux à la fois (risque R29). Pendant une démo, les postes ne trouvent plus aucun nom en `koy.internal`, même si le cluster va bien.

## Options

1. Garder dnsmasq sur la VM S3 : aucune VM en plus, mais la panne de la VM S3 coupe aussi le DNS.
2. Une VM dédiée au DNS : la panne de l'une ne touche pas l'autre, mais il faut une VM et une IP flottante de plus.

Servir le DNS depuis le cluster reste écarté, pour la même raison que dans l'ADR-0026 : le DNS ne doit pas dépendre du cluster qu'il sert.

## Décision

Option 2, décidée en équipe le 02/12/2026, après l'échange avec le professeur. Le reste de l'ADR-0026 ne change pas : même zone, même entrée générique vers la Gateway, CoreDNS reste le DNS du cluster.

* VM `dns-vm`, gabarit m1.medium, adresse 192.168.60.20, une IP flottante.
* Créée par OpenTofu dans `infra/opentofu-s3`, avec la VM S3 : même state, même réseau 192.168.60.0/24. Un destroy du cluster (`infra/opentofu`) ne la touche pas. Un destroy de `infra/opentofu-s3` supprime les deux VM.
* Groupe de sécurité `dns-secgroup` : ping, 22 en TCP, 53 en TCP et en UDP, depuis 10.202.0.0/16.
* La VM S3 n'ouvre pas le port 53 : seulement 22, 9000 et 9001.
* Les sorties OpenTofu `dns_ip_privee` et `dns_ip_flottante` servent à la configuration par Ansible.
* dnsmasq sera installé sur `dns-vm` par Ansible (AJ-23, Pierre, #72).

## Conséquences

* La recette passe à 8 VM, 22 vCPU et 68 Go. Au pic, avec le cluster de test, à 10 VM, 28 vCPU et 88 Go : le worker de test est lui aussi en k8s.worker. Gabarits de la PR #83 : m1.medium à 2 vCPU et 4 Go, k8s.worker à 4 vCPU et 16 Go.
* Le quota du projet est de 50 vCPU, 146,5 Go et 12 instances (relevé dans Horizon le 03/12/2026). La limite est le nombre d'instances : au pic, 10 VM sur 12.
* Une IP flottante de plus, pour `dns-vm`. Le quota en permet 50, et 12 sont allouées (même relevé).
* R29 ne couvre plus que la perte de la cible des sauvegardes.
* Nouveau risque R37 : `dns-vm` en panne, plus de noms en `koy.internal` pour les postes de démo. Parade : dnsmasq sans état, réinstallé par Ansible, VM recréée par OpenTofu, repli par fichier `hosts`. Responsable : Pierre.
* Les annexes v0.2 et le cahier des charges v0.2 sont à corriger aux endroits qui placent dnsmasq sur la VM S3.

## À vérifier avant le déploiement

* Aucune IP flottante n'est protégée contre la destruction (pas de `prevent_destroy`), alors que R27 l'annonce.
* Après l'apply, depuis un poste de démo : un nom en `koy.internal` répond avec l'IP de la Gateway, un nom hors de la zone ne répond pas.
* Le port 53 de la VM S3 ne répond pas : `dig @<IP de la VM S3> koy.internal +time=2 +tries=1` doit finir en timeout.
