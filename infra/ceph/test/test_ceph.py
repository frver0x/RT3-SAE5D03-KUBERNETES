"""Tests de la configuration Ceph (CDC 7.8, ADR-0028), sans cluster.

Helm produit les objets Kubernetes à partir de nos valeurs, puis les tests les lisent.
Lancer depuis la racine du dépôt : pytest infra/ceph/test
Sans réseau : ROOK_CHARTS=<dossier contenant le chart rook-ceph-cluster> pytest infra/ceph/test
"""
import os
import pathlib
import re
import shutil
import subprocess

import pytest
import yaml

# Racine du dépôt : ce fichier est dans infra/ceph/test/.
DEPOT = pathlib.Path(__file__).resolve().parents[3]
INFRA = DEPOT / "infra"
VERSION_ROOK = "v1.21.3"
IMAGE_CEPH = "quay.io/ceph/ceph:v20.2.4"  # annexe, section des versions


def lire(chemin):
    return yaml.safe_load(chemin.read_text())


# Fabrique une seule fois les objets que Helm installerait, pour tous les tests.
@pytest.fixture(scope="module")
def objets():
    if not shutil.which("helm"):
        pytest.skip("helm absent")
    # Chart déjà téléchargé si ROOK_CHARTS est donné, sinon pris sur le dépôt de Rook.
    local = os.environ.get("ROOK_CHARTS")
    chart = [f"{local}/rook-ceph-cluster"] if local else [
        "rook-ceph-cluster", "--repo", "https://charts.rook.io/release", "--version", VERSION_ROOK]
    r = subprocess.run(
        ["helm", "template", "rook-ceph-cluster", *chart, "-n", "rook-ceph",
         "-f", INFRA / "ceph/rook-ceph-cluster/values.yaml"],
        capture_output=True, text=True, check=True)
    docs = [d for d in yaml.safe_load_all(r.stdout) if d]
    # objets("CephCluster") rend la liste des objets de ce type.
    return lambda kind: [d for d in docs if d["kind"] == kind]


# Tous les pools : disques (RBD), dossiers partagés (CephFS) et S3 (RGW).
def pools(objets):
    for p in objets("CephBlockPool"):
        yield p["metadata"]["name"], p["spec"]
    for f in objets("CephFilesystem"):
        yield f"{f['metadata']['name']} metadata", f["spec"]["metadataPool"]
        for d in f["spec"]["dataPools"]:
            yield f"{f['metadata']['name']} {d['name']}", d
    for o in objets("CephObjectStore"):
        yield f"{o['metadata']['name']} metadata", o["spec"]["metadataPool"]
        yield f"{o['metadata']['name']} data", o["spec"]["dataPool"]


# CDC 7.8 : un worker perdu ne fait perdre aucune donnée.
def test_trois_copies_sur_trois_workers_partout(objets):
    ps = dict(pools(objets))
    assert len(ps) == 5, ps.keys()
    for nom, p in ps.items():
        assert p.get("replicated", {}).get("size") == 3, nom
        assert "erasureCoded" not in p, nom
        # Sans valeur, Rook prend host (DefaultFailureDomain).
        assert p.get("failureDomain", "host") == "host", nom


# Sinon Rook prend tous les disques vides du worker, pas seulement celui de Ceph.
def test_seul_le_disque_ceph_est_pris(objets):
    (c,) = objets("CephCluster")
    s = c["spec"]["storage"]
    assert s["useAllDevices"] is False
    assert s["deviceFilter"] == "^vdb$"


# 3 mon pour garder la majorité si un noeud tombe.
def test_trois_mon_sur_trois_noeuds(objets):
    (c,) = objets("CephCluster")
    assert c["spec"]["mon"] == {"count": 3, "allowMultiplePerNode": False}


def test_version_de_ceph(objets):
    (c,) = objets("CephCluster")
    assert c["spec"]["cephVersion"]["image"] == IMAGE_CEPH


# Deux StorageClass par défaut : Kubernetes prend la plus récente, pas forcément la bonne.
def test_une_seule_storageclass_par_defaut(objets):
    defaut = [s["metadata"]["name"] for s in objets("StorageClass")
              if s["metadata"].get("annotations", {}).get("storageclass.kubernetes.io/is-default-class") == "true"]
    assert defaut == ["ceph-block"]


def test_reseau_identique_a_opentofu(objets):
    """ADR-0028 : les plages de Rook doivent être celles créées par OpenTofu."""
    tf = (INFRA / "opentofu/variables.tf").read_text()

    # Lit la valeur par défaut d'une variable de variables.tf.
    def defaut(nom):
        return re.search(rf'variable "{nom}"\s*{{[^}}]*default\s*=\s*"([^"]+)"', tf).group(1)

    (c,) = objets("CephCluster")
    n = c["spec"]["network"]
    assert n["provider"] == "host"
    assert n["addressRanges"]["public"] == [defaut("nodes_cidr")]
    assert n["addressRanges"]["cluster"] == [defaut("ceph_cluster_cidr")]


# Sinon le S3 de Ceph ouvre le port 80 directement sur un worker.
def test_s3_hors_du_reseau_des_workers(objets):
    (o,) = objets("CephObjectStore")
    assert o["spec"]["gateway"]["hostNetwork"] is False


def test_noms_des_pilotes_csi_identiques(objets):
    """Une StorageClass dont le pilote n'existe pas ne donne aucun volume."""
    pilotes = {d["name"] for d in lire(INFRA / "ceph/ceph-csi-drivers/values.yaml")["drivers"].values() if "name" in d}
    utilises = {s["provisioner"] for s in objets("StorageClass") if s["provisioner"].endswith(".csi.ceph.com")}
    assert utilises == pilotes
