**Étape 1 – Copier les scripts**
- **Où :** ton PC
- **Quoi :**
```bash
scp 0-reset.sh 1-init-cp.sh 2-cilium.sh cloud-user@<floating-ip-cp1>:~
```

**Étape 2 – Reset de cp1**
- **Où :** cp1
- **Quoi :**
```bash
chmod +x ~/*.sh
sudo ./0-reset.sh
```

**Étape 3 – Reset de worker1**
- **Où :** worker1 (vérifie avec `hostname`)
- **Quoi :** depuis cp1, copie le script, puis connecte-toi et lance-le :
```bash
scp 0-reset.sh cloud-user@192.168.50.21:~
ssh cloud-user@192.168.50.21
chmod +x 0-reset.sh && sudo ./0-reset.sh
exit
```

**Étape 4 – Init du cluster**
- **Où :** cp1
- **Quoi :**
```bash
sudo ./1-init-cp.sh
```
Copie la commande `kubeadm join ...` affichée à la fin.

**Étape 5 – Join du worker**
- **Où :** worker1
- **Quoi :**
```bash
sudo kubeadm join 192.168.50.10:6443 --token ... --discovery-token-ca-cert-hash sha256:...
```
(la commande copiée à l'étape 4)

**Étape 6 – Installer Cilium**
- **Où :** cp1 (sans sudo)
- **Quoi :**
```bash
./2-cilium.sh
```

**Étape 7 – Vérifier**
- **Où :** cp1
- **Quoi :**
```bash
cilium status
kubectl get nodes
```
Les 2 nœuds doivent être `Ready`, et tout doit être `OK` dans `cilium status`.
