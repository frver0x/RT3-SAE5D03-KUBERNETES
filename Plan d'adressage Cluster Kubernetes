## Plan d'adressage | Cluster Kubernetes

*Plan prévisionnel, en attente de validation par l'équipe.*

### Plages réseau

| Réseau | Plage | Rôle |
|---|---|---|
| Nœuds | `192.168.50.0/24` | Machines du cluster |
| Pods | `172.20.0.0/16` | Conteneurs (un /24 par nœud) |
| Services | `172.21.0.0/16` | Adresses stables des applications (ClusterIP) |

### Découpage du réseau des nœuds (`192.168.50.0/24`)

| Plage | Usage |
|---|---|
| `.1` | Passerelle (vRouter) |
| `.2` → `.9` | Réservé |
| `.10` | VIP de l'API server |
| `.11` → `.19` | Control planes (`.11` à `.13` utilisés) |
| `.21` → `.49` | Workers (`.21` à `.23` utilisés) |
| `.50` → `.99` | Réservé |
| `.100` → `.199` | Pool DHCP Neutron |
| `.200` → `.223` | Réservé |
| `.224` → `.239` | Pool MetalLB (`192.168.50.224/28`) |
| `.240` → `.254` | Réservé |

### Machines

| Nœud | Rôle | IP | Pods |
|---|---|---|---|
| cp1 | Control plane | `192.168.50.11` | `172.20.0.0/24` |
| cp2 | Control plane | `192.168.50.12` | `172.20.1.0/24` |
| cp3 | Control plane | `192.168.50.13` | `172.20.2.0/24` |
| worker1 | Worker | `192.168.50.21` | `172.20.3.0/24` |
| worker2 | Worker | `192.168.50.22` | `172.20.4.0/24` |
| worker3 | Worker | `192.168.50.23` | `172.20.5.0/24` |

*Les blocs de pods sont attribués automatiquement, dans l'ordre où les nœuds rejoignent le cluster.*

### Adresses virtuelles particulières

| Adresse | Élément | Géré par |
|---|---|---|
| `192.168.50.1` | Passerelle | vRouter |
| `192.168.50.10` | VIP de l'API (port 6443) | kube-vip |
| `192.168.50.225` | Gateway (ArgoCD, Grafana, applis) | MetalLB |
| `192.168.50.226` → `.239` | Libres pour d'autres LoadBalancer | MetalLB |
| `172.21.0.1` | Service `kubernetes` (API interne) | Kubernetes |
| `172.21.0.10` | CoreDNS | Kubernetes |
