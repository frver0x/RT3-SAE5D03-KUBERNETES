# Cluster Kubernetes + Cilium – SAE5D03 Kubenstein

Installation reproductible du cluster de validation (cp1 + worker1) : prérequis, init avec VIP, join, Cilium.

## Versions

| Élément | Version |
|---|---|
| Kubernetes | 1.37.3 |
| CRI-O | 1.37 |
| kube-vip | v1.3.2 |
| Cilium | 1.20.5 |
| Gateway API (CRD) | v1.6.3 |

## Plan d'adressage

| Élément | Valeur |
|---|---|
| VIP de l'API | 192.168.50.10:6443 |
| cp1 / worker1 | 192.168.50.11 / 192.168.50.21 |
| Pods | 172.20.0.0/16 |
| Services | 172.21.0.0/16 |

## Contenu

| Fichier | Rôle |
|---|---|
| `ansible/k8s-cluster.yml` | Prérequis des nœuds, init (VIP, sans kube-proxy), join, installation de Cilium |
| `ansible/inventory.ini` | Inventaire (groupes `control_plane` et `workers`) |
| `scripts/0-reset.sh` | Remet un nœud à zéro (sans supprimer `/etc/cni/net.d`) |
| `scripts/verif-cluster.sh` | Vérifie le cluster et Cilium (`--test` : test de connectivité) |
| `apps/cilium/values.yaml` | Values Cilium du projet (référence pour ArgoCD) |

## Utilisation

Depuis le poste d'administration, dans le dossier `ansible/` :

```bash
# 1. Dépendances (une seule fois)
sudo dnf install -y ansible-core
ansible-galaxy collection install ansible.posix community.general

# 2. Connexion aux nœuds
ansible -i inventory.ini k8s_cluster -m ping

# 3. Remise à zéro (seulement si un cluster existe déjà)
ansible -i inventory.ini k8s_cluster -b -m script -a ../scripts/0-reset.sh

# 4. Installation complète
ansible-playbook -i inventory.ini k8s-cluster.yml
```

Puis sur cp1 :

```bash
./verif-cluster.sh --test
```

Résultat attendu : toutes les vérifications à ✔ et « Tout est bon. ».

## Points d'attention

- Ne jamais supprimer `/etc/cni/net.d`, seulement le vider : sinon CRI-O ne voit plus la conf de Cilium.
- La commande de join et la clé de certificats ne sont jamais écrites dans le dépôt.
- En HA : `operator.replicas: 2` dans les values de Cilium.
