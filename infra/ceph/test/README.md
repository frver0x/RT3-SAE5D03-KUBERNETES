# Tests de la configuration Ceph

Ils vérifient nos valeurs Helm sans cluster. Il faut `helm` et Python 3.

Depuis la racine du dépôt, une seule fois :

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r infra/ceph/test/requirements.txt
```

Puis à chaque fois :

```
source .venv/bin/activate
pytest infra/ceph/test
```

Le chart `rook-ceph-cluster` v1.21.3 est téléchargé depuis charts.rook.io. Sans réseau, donner un chart déjà téléchargé : `ROOK_CHARTS=<dossier> pytest infra/ceph/test`.

Le dossier `.venv` reste sur la machine : il est dans le `.gitignore`.
