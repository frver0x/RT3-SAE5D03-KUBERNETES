### Adressage Ceph (ADR-0028)

#### Réseaux

| Réseau | Plage | Passerelle |
|---|---|---|
| Public (applications) | `192.168.50.0/24` | `192.168.50.1` |
| Réplication (`ceph-cluster-net`) | `192.168.52.0/24` | x |

#### Adresses des workers

| Worker | Réseau public | Réseau de réplication |
|---|---|---|
| worker-1 | `192.168.50.21` | `192.168.52.21` |
| worker-2 | `192.168.50.22` | `192.168.52.22` |
| worker-3 | `192.168.50.23` | `192.168.52.23` |

#### Paramètres

| Paramètre | Valeur |
|---|---|
| Mode réseau de Rook | `provider: host` : les démons utilisent les IP des workers, pas celles des pods |
| MTU | `1442` sur les deux réseaux (encapsulation OpenStack), pas de jumbo frames |
| Isolation | Réseau Neutron dédié, isolé au niveau 2 (équivalent d'un VLAN séparé) |
| Ports Ceph entre workers | `3300`, `6789`, `6800-7300` (TCP) |
| Création des adresses | OpenTofu |

#### Configuration Rook (`CephCluster`)

```yaml
network:
  provider: host
  addressRanges:
    public:
      - "192.168.50.0/24"
    cluster:
      - "192.168.52.0/24"
```
