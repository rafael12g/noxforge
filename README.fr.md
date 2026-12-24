# NoxForge · Ta bibliothèque IA sur SSD

Retrouve tes modèles après un changement de PC ou de lettre de lecteur. Explore les fichiers, vérifie la place disponible et conserve les conversations choisies sur le même disque.

**[Télécharger la v0.2.3](https://github.com/rafael12g/noxforge/releases/download/v0.2.3/noxforge-0.2.3.zip)** · [Guide SSD](PORTABLE.md#français) · [English](README.md) · [Feuille de route](ROADMAP.md#français)

![Bibliothèque NoxForge avec fichiers et tailles de démonstration](media/library.png)

### Essayer sans GPU ni modèle

1. Extrais le ZIP sur ton SSD. Prévois Python 3.10+ et un navigateur sur le PC.
2. Sous Windows, ouvre **Start-SSD.cmd**. Sous Linux ou macOS, lance `python3 gui.py --portable`.
3. Clique sur **Try demo** pour voir les données fictives de la capture. Pour tes fichiers, place les poids dans **Models** à côté de gui.py puis clique sur **Rescan**.

**Library** affiche les fichiers. **Models** liste les modèles servis par un moteur local déjà lancé. NoxForge ne charge pas encore directement les poids du SSD. **Save locally** conserve une copie en clair dans Workspace. Le lancement classique garde tes sauvegardes sur le PC.

**[Test communautaire](https://github.com/rafael12g/noxforge/issues/new?template=portable.md)** — Crée un fichier vide Models/Chat/test.gguf, arrête NoxForge, renomme le dossier de l’application et relance-le. Le fichier apparaît-il toujours ? Les retours en français sont bienvenus.

<p align="center">
<a href="https://github.com/rafael12g/noxforge/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/rafael12g/noxforge?style=flat-square&amp;color=9dffe2"></a>
<a href="https://github.com/rafael12g/noxforge/forks"><img alt="Forks" src="https://img.shields.io/github/forks/rafael12g/noxforge?style=flat-square&amp;color=b6adff"></a>
<a href="https://github.com/rafael12g/noxforge"><img alt="Star NoxForge" src="https://img.shields.io/badge/%E2%98%85-Star%20NoxForge-9dffe2?style=for-the-badge"></a>
</p>


<p align="center"><b><a href="README.md">English</a> · <a href="ROADMAP.md#français">Feuille de route</a> · <a href="MODELS.md">Catalogue</a> · <a href="SUPPORT.md">Compatibilité</a> · <a href="CONTRIBUTING.md">Contribuer</a></b></p>

## Ton IA répond-elle plus vite avec quatre ou huit threads ?

NoxForge te permet de tester plusieurs réglages sur ton PC et de vérifier si le même réglage reste en tête quand tu inverses l’ordre des essais. Tu peux aussi discuter avec un modèle local et lui joindre un fichier texte.

**Préversion web et terminal** · Gratuit · Sans compte · Sans envoi automatique de résultats

**[Télécharger la préversion](https://github.com/rafael12g/noxforge/releases/tag/v0.2.3)** · [GIF](media/demo.gif)

## Essayer sans IA ni GPU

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
| Prochaine étape | Vérifier les quatre profils sur de vraies machines et importer les mesures de llama-bench |
| Ensuite | Optimiser les réglages CPU/GPU, ajouter une interface graphique, les PDF et les images |
| À terme | Recherche documentaire hors ligne, profils communautaires et outils multimédias |

Le [catalogue](MODELS.md) répertorie les pistes dans 30 catégories. La commande `models` affiche les identifiants disponibles sur le serveur. Aucune IA n’est livrée dans le dépôt.

[Feuille de route et critères de validation](ROADMAP.md#français) · [Protocole](BENCHMARKS.md) · [Contributions en français acceptées](CONTRIBUTING.md) · [Sécurité](SECURITY.md) · [Licence Apache 2.0](LICENSE)

## Contributeurs

Si le projet t’aide, clique sur **Star** en haut du dépôt.

<a href="https://github.com/rafael12g"><img src="https://github.com/rafael12g.png?size=80" width="56" alt="rafael12g"></a>
<a href="https://github.com/zakehowell"><img src="https://github.com/zakehowell.png?size=80" width="56" alt="zakehowell"></a>

[GitHub contributors](https://github.com/rafael12g/noxforge/graphs/contributors)
