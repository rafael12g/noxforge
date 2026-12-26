# NoxForge · Ta bibliothèque IA sur SSD

**Même taille, trois différences.** Deux SSD affichent 39,2 Go chacun. Pourtant, il manque un modèle, un autre a changé de taille et un troisième a été ajouté.

**[Essayer en ligne sans installation](https://rafael12g.github.io/noxforge/?lang=fr)** · **[Télécharger NoxForge](https://github.com/rafael12g/noxforge/archive/refs/heads/main.zip)** · Version de développement · [Guide SSD](PORTABLE.md#français) · [English](README.md) · [Feuille de route](ROADMAP.md#français)

[![Démo fictive · comparer les deux SSD](media/drive-check.svg)](https://rafael12g.github.io/noxforge/?lang=fr)

Inventorie huit formats dont GGUF, Safetensors et ONNX sur ton SSD externe. Compare les chemins et les tailles hors ligne, puis lance un GGUF avec llama.cpp. [Démo hors ligne](docs/index.html) dans le ZIP.

![Bibliothèque NoxForge avec fichiers et tailles de démonstration](media/library.png)

### Essayer sans GPU ni modèle

1. Extrais le ZIP sur ton SSD. Prévois Python 3.10+ et un navigateur sur le PC.
2. Sous Windows, ouvre **Start-SSD.cmd**. Sous Linux ou macOS, lance `python3 gui.py --portable`.
3. Clique sur **Try demo → Simulate drive move**. Repère le fichier absent, celui qui a changé de taille et le nouveau fichier. Les six modèles de départ sont fictifs.

**Library** affiche les fichiers. **Models** liste les modèles servis par un moteur local déjà lancé. Utilise **Launch & chat** pour un GGUF de confiance en un seul fichier. **Save locally** conserve une copie en clair dans Workspace. Le lancement classique garde tes sauvegardes sur le PC.

### Lancer un modèle depuis le SSD

Sous Windows, ouvre PowerShell dans le dossier extrait et adapte le chemin du serveur [llama.cpp](https://github.com/ggml-org/llama.cpp/releases).

```powershell
py -3 gui.py --portable --llama-server "C:\IA\llama.cpp\llama-server.exe"
```

Dans **Library**, clique sur **Get Qwen2.5 0.5B** et confirme le téléchargement de 491 Mo, ou choisis un GGUF déjà présent dans Models. Clique sur **Launch & chat**. Pour changer de modèle, retourne dans **Library → Stop SSD server**. [Reprise, limites et autres systèmes](PORTABLE.md#gguf) · [Test réel sur CPU](https://github.com/rafael12g/noxforge/actions/runs/51801755194)

### Vérifier ta copie

1. Place tes modèles dans `Models/`, clique sur **Rescan**, puis **↓ Inventory**. Garde le JSON privé, il contient les noms relatifs.
2. Sur le PC de destination, ouvre NoxForge, clique sur **Rescan → Compare inventory** et sélectionne le JSON de départ.
3. Vérifie les écarts avant de supprimer l’original. Les filtres sont ignorés. Un renommage apparaît comme une suppression et un ajout. Une taille identique ne garantit pas un contenu identique.

**[Partager ton test dans la discussion #11](https://github.com/rafael12g/noxforge/issues/11)** · Indique ton OS, le type de disque et les compteurs. Garde les chemins et le JSON pour toi. Une étoile sur GitHub aide les autres utilisateurs à découvrir le projet.

<p align="center">
<a href="https://github.com/rafael12g/noxforge/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/rafael12g/noxforge?style=flat-square&amp;color=9dffe2"></a>
<a href="https://github.com/rafael12g/noxforge/forks"><img alt="Forks" src="https://img.shields.io/github/forks/rafael12g/noxforge?style=flat-square&amp;color=b6adff"></a>
<a href="https://github.com/rafael12g/noxforge"><img alt="Star NoxForge" src="https://img.shields.io/badge/%E2%98%85-Star%20NoxForge-9dffe2?style=for-the-badge"></a>
</p>


<p align="center"><b><a href="README.md">English</a> · <a href="ROADMAP.md#français">Feuille de route</a> · <a href="MODELS.md">Catalogue</a> · <a href="SUPPORT.md">Compatibilité</a> · <a href="CONTRIBUTING.md">Contribuer</a></b></p>

## Test facultatif en ligne de commande · quatre ou huit threads ?

NoxForge te permet de tester plusieurs réglages sur ton PC et de vérifier si le même réglage reste en tête quand tu inverses l’ordre des essais. Tu peux aussi discuter avec un modèle local et lui joindre un fichier texte.

**Préversion web et terminal** · Gratuit · Sans compte · Sans envoi automatique de résultats

**[Ancienne version 0.2.3 sans Drive check](https://github.com/rafael12g/noxforge/releases/tag/v0.2.3)** · [GIF](media/demo.gif)

### Lancer la simulation de performances

Installe Git et Python 3.10 ou plus récent. Sous Windows, ouvre PowerShell et lance les commandes suivantes. Sous Linux ou macOS, remplace `py` par `python3`.

```powershell
git clone https://github.com/rafael12g/noxforge.git
cd noxforge
py noxforge.py demo
```

![NoxForge CLI · demo](media/demo.gif)

**Exemple fictif** · Trois mesures par réglage et par passage. Les vitesses sont des médianes en tokens générés par seconde.

| Threads demandés | Aller | Retour | Variation |
|---:|---:|---:|---:|
| 2 | 10,00 | 9,00 | −10,0 % |
| 4 | 16,00 | 15,00 | −6,2 % |
| 8 | 13,00 | 12,00 | −7,7 % |

Ici, tous les réglages ralentissent au retour. Quatre threads restent devant. Si le premier change ou si ses mesures touchent ou recouvrent celles d’un concurrent sur un passage, le résultat est **indécis**. Ce test ne permet pas à lui seul d’identifier la cause du ralentissement.

## Mesurer ton propre PC

**[Mesure réelle sur CPU](results/README.md)** · Qwen2.5 0,5B Q4_K_M sur une VM AMD EPYC a atteint 57,57 et 57,82 tokens/s avec deux threads demandés. Les deux rapports sont disponibles.

Lance Ollama avec un modèle texte installé. Repère son nom exact avec `py noxforge.py models`, puis remplace `MODEL_ID`. Adapte les nombres de threads au processeur. Garde le même mode d’alimentation, le même modèle et la même répartition CPU/GPU.

```powershell
py noxforge.py bench MODEL_ID --threads 2 4 8 --runs 5 --out aller.json
py noxforge.py bench MODEL_ID --threads 8 4 2 --runs 5 --out retour.json
py noxforge.py compare aller.json retour.json
```

Un seul fichier suffit pour obtenir un tableau avec `py noxforge.py summary aller.json`. Les fichiers existants sont protégés contre l’écrasement. Utilise de nouveaux noms pour répéter les tests. Le serveur peut ignorer le nombre de threads demandé. NoxForge ne modifie aucun réglage permanent.

**Exemple fictif.** À l’aller, on mesure 13, 16 et 17 jetons/s avec 4 threads, contre 12, 13 et 14 avec 8 threads. La médiane est meilleure avec 4 threads (16 contre 13), mais le plus lent des trois essais (13) reste en dessous du meilleur essai à 8 threads (14). Les plages se chevauchent. Même si les 4 threads gagnent nettement au retour, `compare` affiche **Inconclusive**.

Refais l’aller et le retour en inversant l’ordre des configurations. Garde le même modèle, la même version du moteur, la même consigne, les mêmes paramètres et le même nombre d’essais. Conserve le même mode d’alimentation et ferme les applications en arrière-plan.

**[Participe au premier essai communautaire](https://github.com/rafael12g/noxforge/issues/2)** en publiant le tableau relu et les paramètres utiles. Un résultat indécis nous intéresse aussi. Garde les rapports JSON bruts sur ta machine.

## Discuter et joindre un document

```powershell
py noxforge.py models --engine llama.cpp
py noxforge.py chat MODEL_ID --engine llama.cpp --file README.fr.md
```

Remplace `llama.cpp` par `lmstudio`, `vllm` ou `ollama` selon le serveur déjà lancé. Seul Ollama dispose du benchmark. Les tests automatiques utilisent des serveurs simulés. [Ports, prérequis et dépannage](SUPPORT.md)

Tu peux retirer `--file README.fr.md` pour discuter sans pièce jointe. Tape `/quit` pour quitter. Limite actuelle de 16 Kio en texte UTF-8. Le serveur reçoit le document puis l’historique à chaque tour. Vérifie sa politique réseau et ses journaux avant tout usage confidentiel.

## Ce qui arrive ensuite

| Priorité | Objectif |
|---|---|
| Aujourd’hui | Bibliothèque portable, chat, comparaison de mesures et catalogue consultable avec `py noxforge.py catalog vision` |
| Prochaine étape | Élargir le catalogue vérifié et détecter la mémoire disponible |
| Ensuite | Optimiser les réglages CPU/GPU, prendre en charge les PDF et les images |
| À terme | Recherche documentaire hors ligne, profils communautaires et outils multimédias |

Le [catalogue](MODELS.md) répertorie les pistes dans 30 catégories. La commande `models` affiche les identifiants disponibles sur le serveur. Aucune IA n’est livrée dans le dépôt.

[Feuille de route et critères de validation](ROADMAP.md#français) · [Protocole](BENCHMARKS.md) · [Contributions en français acceptées](CONTRIBUTING.md) · [Sécurité](SECURITY.md) · [Licence Apache 2.0](LICENSE)

## Contributeurs

Si le projet t’aide, clique sur **Star** en haut du dépôt.

<a href="https://github.com/rafael12g"><img src="https://github.com/rafael12g.png?size=80" width="56" alt="rafael12g"></a>
<a href="https://github.com/zakehowell"><img src="https://github.com/zakehowell.png?size=80" width="56" alt="zakehowell"></a>

[GitHub contributors](https://github.com/rafael12g/noxforge/graphs/contributors)
