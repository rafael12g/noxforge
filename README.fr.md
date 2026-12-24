# NoxForge

**[Télécharger NoxForge 0.2.2 pour Windows, Linux et macOS](https://github.com/rafael12g/noxforge/releases/download/v0.2.2/noxforge-0.2.2.zip)** · [English](README.md) · [Feuille de route](ROADMAP.md#français)

Compare les performances de ton IA et discute avec tes modèles dans une interface locale. La première vue montre un test CPU réel sur une machine GitHub.

![Interface NoxForge, comparaison de deux passages sur CPU](media/dashboard.png)

**Démarrage** — Extrais tout le ZIP avec Python 3.10+ installé. Sous Windows, double-clique sur **Start.cmd**. Sous Linux et macOS, lance `python3 gui.py`. Garde le terminal ouvert. L’interface en anglais s’ouvre dans le navigateur. Aucun modèle requis pour explorer les données. Ctrl+C arrête le serveur.

Depuis **Models**, sélectionne un serveur local déjà lancé puis un modèle pour discuter. **New benchmark** lance 24 requêtes Ollama. Utilise **Export** pour récupérer les deux fichiers avant d’actualiser. Le chat reste en mémoire pendant la session.

**Nouveau en 0.2.2** — Ouvre **System** ou lance `py noxforge.py doctor` pour identifier ton matériel sans serveur. **Save locally** écrit une copie non chiffrée dans SQLite, pièces jointes comprises. Ouvre **Saved** pour la reprendre ou la supprimer. Seules les copies enregistrées survivent au rechargement.

**Chat en direct** — Entrée envoie le message, Maj+Entrée insère une ligne. Stop interrompt l’affichage et garde ton brouillon. Tu peux reprendre, exporter ou supprimer les conversations de cet onglet. Le JSON exporté inclut les pièces jointes en texte clair. Un rechargement efface la session.

<p align="center">
<a href="https://github.com/rafael12g/noxforge/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/rafael12g/noxforge?style=flat-square&amp;color=9dffe2"></a>
<a href="https://github.com/rafael12g/noxforge/forks"><img alt="Forks" src="https://img.shields.io/github/forks/rafael12g/noxforge?style=flat-square&amp;color=b6adff"></a>
<a href="https://github.com/rafael12g/noxforge"><img alt="Star NoxForge" src="https://img.shields.io/badge/%E2%98%85-Star%20NoxForge-9dffe2?style=for-the-badge"></a>
</p>


<p align="center"><b><a href="README.md">English</a> · <a href="ROADMAP.md#français">Feuille de route</a> · <a href="MODELS.md">Catalogue</a> · <a href="SUPPORT.md">Compatibilité</a> · <a href="CONTRIBUTING.md">Contribuer</a></b></p>

## Ton IA répond-elle plus vite avec quatre ou huit threads ?

NoxForge te permet de tester plusieurs réglages sur ton PC et de vérifier si le même réglage reste en tête quand tu inverses l’ordre des essais. Tu peux aussi discuter avec un modèle local et lui joindre un fichier texte.

**Préversion web et terminal** · Gratuit · Sans compte · Sans envoi automatique de résultats

**[Télécharger la préversion](https://github.com/rafael12g/noxforge/releases/tag/v0.2.2)** · [GIF](media/demo.gif)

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
| Aujourd’hui | Chat, comparaison de mesures et catalogue consultable avec `py noxforge.py catalog vision` |
| Prochaine étape | Vérifier les quatre profils sur de vraies machines et importer les mesures de llama-bench |
| Ensuite | Optimiser les réglages CPU/GPU, ajouter une interface graphique, les PDF et les images |
| À terme | Bibliothèque sur SSD, recherche documentaire hors ligne, profils communautaires et outils multimédias |

Le [catalogue](MODELS.md) répertorie les pistes dans 30 catégories. La commande `models` affiche les identifiants disponibles sur le serveur. Aucune IA n’est livrée dans le dépôt.

[Feuille de route et critères de validation](ROADMAP.md#français) · [Protocole](BENCHMARKS.md) · [Contributions en français acceptées](CONTRIBUTING.md) · [Sécurité](SECURITY.md) · [Licence Apache 2.0](LICENSE)

## Contributeurs

Si le projet t’aide, clique sur **Star** en haut du dépôt.

<a href="https://github.com/rafael12g"><img src="https://github.com/rafael12g.png?size=80" width="56" alt="rafael12g"></a>
<a href="https://github.com/zakehowell"><img src="https://github.com/zakehowell.png?size=80" width="56" alt="zakehowell"></a>

[GitHub contributors](https://github.com/rafael12g/noxforge/graphs/contributors)
