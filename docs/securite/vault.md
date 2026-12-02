# Vault : initialisation et descellement

Vault 2.2.2, 3 pods en HA (stockage Raft), namespace `vault`. Configuration dans `infra/vault/`.

Un pod Vault qui démarre est **scellé** : il ne sert aucun secret tant qu'on ne lui a pas donné 3 parts sur 5.

## Règles sur les parts

* 5 parts, seuil de 3. Les parts 1 à 4 sont confiées chacune à un membre, la 5e va dans un coffre hors ligne.
* Aucune part et aucun token dans Git, un message, un ticket ou un terminal enregistré.
* Une part se saisit toujours à l'invite, jamais en argument de la commande.

## Initialisation (une seule fois)

Dans un terminal non enregistré, sans rediriger la sortie vers un fichier du dépôt :

```bash
kubectl -n vault exec -it vault-0 -- vault operator init -key-shares=5 -key-threshold=3
```

La commande affiche les 5 parts et le token root **une seule fois**. Les distribuer, puis desceller `vault-0`, puis `vault-1` et `vault-2`.

## Descellement d'un pod

1. Vérifier que le pod est `Running` et `0/1` :

   ```bash
   kubectl -n vault get pods
   ```

2. Lancer 3 fois la commande suivante, avec une part différente à chaque fois (remplacer `vault-0` par le pod voulu) :

   ```bash
   kubectl -n vault exec -it vault-0 -- vault operator unseal
   ```

3. Contrôler : `Sealed false`, puis le pod passe à `1/1` après quelques secondes.

   ```bash
   kubectl -n vault exec vault-0 -- vault status
   ```

Une part déjà saisie n'est pas comptée une seconde fois.

## Avant de redémarrer un pod ou de drainer un noeud

Les 3 pods doivent être `1/1` et les 3 membres doivent être **votants** (`Voter true`) :

```bash
kubectl -n vault exec -it vault-0 -- vault login -no-print
kubectl -n vault exec vault-0 -- vault operator raft list-peers
kubectl -n vault exec vault-0 -- sh -c 'rm -f ~/.vault-token'
```

Juste après un descellement, un pod n'est pas encore votant (quelques secondes). Si le leader est supprimé à ce moment, Vault reste sans leader jusqu'à ce que ce pod soit descellé.

Ne toucher qu'à **un seul pod à la fois** : avec 2 pods scellés sur 3, Vault ne répond plus.

## Drain d'un noeud (upgrade)

Il y a un pod Vault par noeud. Le pod évincé ne peut pas aller ailleurs et reste `Pending`.

1. Faire les contrôles de la section précédente.
2. Drainer le noeud, faire la maintenance, puis `kubectl uncordon <noeud>`.
3. Desceller le pod revenu.
4. Refaire les contrôles avant de passer au noeud suivant.

## Après un changement de certificat

cert-manager renouvelle le Secret `vault-tls`, mais Vault ne relit pas seul ses fichiers. À traiter avant la première échéance.

## Reste à documenter

* Arborescence des secrets (`koy/<composant>/<secret>`), policies, rôles et auth Kubernetes.
* Ajout et rotation d'un secret.
* Token d'administration pour les contrôles, puis révocation du token root.
* Rechargement du certificat.
* Snapshot Raft et restauration.
* Secrets de bootstrap (CDC 7.9).
