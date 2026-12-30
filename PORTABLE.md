# Take NoxForge to another computer

[Guide français](#français) · [Hardware checks](SUPPORT.md) · [Security notes](SECURITY.md)

## Set up once

1. Extract the ZIP to a writable folder on a trusted SSD. You need a browser. The Windows x64 preview includes Python. The source ZIP requires Python 3.10+. Keep the whole release together.
2. Run **Start-SSD.cmd** on Windows or `python3 gui.py --portable` from that folder on macOS and Linux. The launcher creates Models and Workspace beside gui.py. Keep the terminal open.
3. Put your own files in Models. First-level folders Chat, Code, Vision, Audio, Image, Video and Embeddings organize the storage chart. Other names work and appear under Other. Nested paths stay relative.
4. Choose **Rescan**, filter by file format or filename, and check total bytes. **Try demo** shows fictional data. Return with **My files**.
5. For external chat, start your trusted engine separately, load the appropriate model in it and choose **Models** in NoxForge. The inventory never loads a weight or executes its code.

| Mode | Files listed | Save locally destination |
|---|---|---|
| Start-SSD.cmd or --portable | Models beside gui.py | Workspace/chats.sqlite3 beside gui.py |
| Start.cmd or plain gui.py | Same folder | ~/.noxforge/chats.sqlite3 |

No automatic migration between databases. On main, Save locally defaults to passphrase encryption. Plaintext is optional. Old plaintext copies and JSON exports stay readable. The browser may still store downloads and history on the host. A server may keep logs. The data folder is portable even though engines, drivers are host prerequisites for inference.

## Move or upgrade

Stop the terminal server with Ctrl+C and stop engines using the drive before ejecting it. Copy the complete folder or reconnect the drive. Launch in the same mode. No drive letter is recorded in the inventory. For upgrades extract the new release separately, back up Models and Workspace, then move those two folders into the new installation with all servers stopped. Never overwrite an existing chat database.

## What counts

GGUF, SafeTensors, ONNX, GGML, TFLite, PT, PTH and CKPT extensions are recognized case-insensitively. Each physical directory entry counts separately, including shards and hard links. Quantization is a filename hint. Files are not validated or deduplicated. Logical size may differ from space used on disk. Links and reparse points are skipped. A skipped item can also mean missing permissions.

To inspect another folder without moving it, use `python noxforge.py inventory "D:/My Models"`. This prints JSON with relative names. Never post an unreviewed inventory, private filenames or chats.

## Français

La préversion Windows x64 inclut Python. Pour les sources, installe Python 3.10+ sur le PC. Extrais l’archive sur un SSD de confiance. Lance **Start-SSD.cmd** ou `python3 gui.py --portable`. Place les poids dans **Models** à côté de gui.py, par exemple dans Models/Chat ou Models/Code. Clique sur **Rescan**. Le bouton **Try demo** permet de tester les filtres sans télécharger d’IA.

Sur main, **Save locally** propose par défaut une copie chiffrée dans Workspace/chats.sqlite3. Les copies en clair existantes et exports JSON restent lisibles. Le lancement classique garde ses propres sauvegardes sur le PC. Aucune copie automatique entre les deux. Arrête le serveur et les moteurs avant d’éjecter le SSD. Après reconnexion, relance en mode portable. Pour une mise à jour, sauvegarde Models et Workspace puis déplace ces dossiers dans la nouvelle installation arrêtée.

L’inventaire indique les fichiers présents. Il ne vérifie ni la compatibilité ni la sécurité des poids. Pour discuter, charge ton modèle dans un moteur local compatible, puis sélectionne-le dans **Models**. Pour démarrer un GGUF avec llama.cpp, suis le [guide Windows](README.fr.md#lancer-un-modèle-depuis-le-ssd).

## GGUF

On Windows x64, see [Runtime Manager](#runtime-manager). For manual setup, pass your own trusted binary at startup. The browser cannot supply an executable. Recheck the path on each host. Keep downloaded runtimes and their libraries in a trusted directory.

```powershell
py -3 gui.py --portable --llama-server "C:\IA\llama.cpp\llama-server.exe"
```

On Linux or macOS use `python3 gui.py --portable --llama-server "/path/to/llama-server"`. The ordinary Start-SSD.cmd launcher still works for inventory, downloading and external engines.

- **Get Qwen2.5 0.5B** requests public [publisher metadata](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF) from Hugging Face. Confirm the revision, Apache-2.0 license, exact byte count and target before transferring. The single starter is [Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/blob/main/qwen2.5-0.5b-instruct-q4_k_m.gguf). No token, account, model upload or network request at app startup is needed for this feature.
- Retry the same button to resume from Models/Chat on a trusted writable drive. A server ignoring Range restarts the partial transfer. A verified SHA-256 is required before publication. Leave other programs and other NoxForge instances out of that directory during the transfer. If verification fails, move the .part file out of Models manually before retrying. Do not load it.
- **Launch & chat** runs a trusted GGUF or a complete numbered GGUF set on 127.0.0.1 port 8080 with 2048 tokens of context. It checks a fresh server alias before opening chat. The GGUF header check alone cannot certify user-supplied weights. Hardware offload uses runtime defaults unless you set GPU layers. Choose a compatible mmproj under Vision after selecting the main model. See [Atlas](MODELS.md) for split files and image privacy. No remote or shared-host use. Other local processes may access this server.
- **Library → Stop SSD server** stops only the child started by this session. Closing the tab leaves the server running. Use Ctrl+C in the terminal before ejecting the SSD. A saved chat references an ephemeral server alias, so start a fresh chat after restarting the runtime.
- The [Linux CPU browser test](https://github.com/rafael12g/noxforge/actions/runs/51801755194) interrupts the download, renames the application folder, resumes with HTTP 206 and verifies chat and shutdown. It uses a temporary folder, without physical USB media.

En cas de coupure, reclique sur **Get Qwen2.5 0.5B**. Le fichier partiel reste dans Models/Chat. En cas d’erreur SHA-256, déplace le fichier .part hors du dossier avant de recommencer. Utilise uniquement un SSD et des poids de confiance. Fermer l’onglet ne suffit pas pour arrêter le serveur. Utilise **Stop SSD server**, puis Ctrl+C avant de débrancher le disque. Après redémarrage du moteur, ouvre une nouvelle conversation.

## Windows x64 preview / Préversion Windows x64

[GitHub Actions · main](https://github.com/rafael12g/noxforge/actions/workflows/windows-portable.yml?query=branch%3Amain) → latest successful run / dernière exécution réussie → **Artifacts** → **NoxForge-Windows-x64**.

Extract both archives into a new folder. Keep runtime/ beside Start-SSD.cmd. No model or engine is included. For chat, open Command Prompt in the extracted folder and use the command below with your trusted server path. Stop the app before moving the folder. Keep Models/ and Workspace/ when upgrading.

Décompresse les deux archives dans un nouveau dossier. Garde runtime/ à côté de Start-SSD.cmd. Aucun modèle ou moteur n’est inclus. Pour le chat, ouvre l’invite de commandes dans ce dossier et adapte le chemin du serveur de confiance ci-dessous. Arrête l’application avant de déplacer le dossier. Conserve Models/ et Workspace/ lors des mises à jour.

```bat
Start-SSD.cmd --llama-server "D:\Engines\llama-server.exe"
```

## Runtime Manager

### Windows x64

**Library → Run from SSD → Prepare runtime**. Choose CPU for the first check, Vulkan with a compatible driver (including Intel Arc), or CUDA 12.4 for compatible NVIDIA hardware. Confirm to fetch the [b13678 archives](https://github.com/ggml-org/llama.cpp/attestations/86098722) from GitHub. CUDA includes a separate runtime ZIP. No administrator access or global installation is needed. Stop any running SSD server before switching.

**Hors ligne / Offline** · Keep Engines/b13678 with Models and Workspace. After moving the drive, prepare the cached build again. NoxForge verifies the SHA-256 and extracts a fresh session copy. Keep enough space for both. Downloads restart after interruption. If a ZIP fails verification, move it outside the cache before retrying.

Choisis CPU pour un premier essai, Vulkan avec un pilote compatible (dont Intel Arc), ou CUDA 12.4 avec une carte NVIDIA compatible. Confirme pour télécharger depuis GitHub. CUDA inclut une deuxième archive. Aucune installation globale. Arrête le serveur avant de changer de moteur.

Conserve Engines/b13678 avec Models et Workspace. Après déplacement, clique de nouveau sur **Prepare runtime** pour réutiliser le cache hors ligne. NoxForge vérifie chaque empreinte SHA-256 avant d’extraire une copie temporaire. Prévois de la place pour les deux. Un téléchargement interrompu repart de zéro. Si la vérification échoue, déplace le ZIP concerné hors du cache avant de réessayer.

### Manual setup / Configuration manuelle

[Official llama.cpp builds / Versions officielles](https://github.com/ggml-org/llama.cpp/releases)

Extract each trusted build with its libraries into a separate folder. Pass one or more paths at startup. Example for the portable Windows ZIP, from Command Prompt in the app folder:

Décompresse chaque version de confiance avec ses bibliothèques dans son propre dossier. Exemple pour le ZIP Windows portable, depuis l’invite de commandes ouverte dans le dossier de l’application :

```bat
Start-SSD.cmd --llama-server "Engines\Vulkan\llama-server.exe" --llama-server "Engines\CPU\llama-server.exe"
```

Choose the build in Library. Leave GPU layers blank for runtime defaults, set 0 to disable layer offload or enter a positive integer for the maximum layers to offload. Stop the server before switching. Check the terminal for actual placement. No build is downloaded automatically.

Choisis la version dans Library. Laisse GPU layers vide pour garder les réglages du moteur, indique 0 pour désactiver le déchargement des couches ou un entier positif pour plafonner leur nombre. Arrête le serveur avant de changer de version. Vérifie la répartition réelle dans le terminal. Les versions personnalisées restent disponibles avec --llama-server.

AutoFit reserves the larger of 1 GiB and 20% of the largest adapter’s dedicated capacity. This is a scenario only. Layer sizes, cache placement, other programs and driver support affect actual usage.

AutoFit réserve le plus grand de ces deux montants sur la carte qui a le plus de mémoire dédiée, 1 Gio ou 20 % de sa capacité. La taille des couches, le cache, les applications ouvertes et les pilotes influencent le résultat réel.

## Two-PC check / Test sur deux PC

Windows x64 preview 1 · Copy two_pc.py and Check-SSD.cmd next to Start-SSD.cmd. Use a trusted folder. On each PC start NoxForge, try the same local GGUF under Models, then close the app and run Check-SSD.cmd. With Python 3.10+ use `python3 two_pc.py`. Select the file and report whether chat replied. The first run saves a private digest and answer in Workspace/two-pc-private.json. Move the entire folder to PC B. Only share the final line. Rename the private file to start a new pair.

Windows x64 préversion 1 · Place two_pc.py et Check-SSD.cmd à côté de Start-SSD.cmd sur un SSD de confiance. Sur chaque PC, lance NoxForge, teste le même GGUF du dossier Models en local puis ferme l’application. Lance Check-SSD.cmd, choisis le numéro du fichier et attends la lecture complète. Réponds o (oui), n (non) ou s (non testé). Après le premier passage, éjecte proprement le SSD et branche-le sur le deuxième PC. Garde tout le dossier ensemble. Pour recommencer, renomme Workspace/two-pc-private.json. Partage uniquement la dernière ligne, jamais la liste de fichiers.

One full read per run. A match checks selected bytes only. Chat results and the use of distinct computers are self-reported. No model is run by this script. / Une lecture complète par passage. Seul le contenu du fichier sélectionné est comparé. Le chat et le changement de PC sont déclaratifs. Le script ne lance aucun modèle.

## Travel Pack

**Source build · Python 3.10+** · Start from the [main ZIP](https://github.com/rafael12g/noxforge/archive/refs/heads/main.zip). The earlier Windows release lacks this tool. Run from the extracted source directory, with your files under Models/. Use trusted, separate folders and stop other writers.

1. In **Library**, rescan, tick local files and open **Travel Pack → Export plan** above the file table. Filters retain selections. Rescan clears them. Keep the plan private. It contains paths and sizes.
2. Place the plan alongside travel_pack.py. Create the destination Models folder on the other drive. Replace the sample path below. The first command previews the operation and checks existing files without writing.
3. Review the space and count before using **--apply**. Keep the originals and rescan the destination. Rerun to skip identical files. Existing conflicts stop the transfer. Each completed file stays in place if a later copy fails.

**Français** · Extrais les sources de main avec Python 3.10 ou plus récent. Place tes modèles sous Models/ ou ajoute `--source "chemin/Models"` aux deux commandes. Ferme les moteurs et évite les écritures concurrentes.

1. Dans **Library**, clique sur **Rescan**, coche les fichiers locaux puis **Travel Pack → Export plan** au-dessus du tableau. Garde le JSON privé et place-le à côté de travel_pack.py. Le simulateur du catalogue reste indépendant.
2. Prépare le dossier Models du SSD cible. Adapte le chemin et lance la première ligne depuis les sources. Vérifie le volume annoncé avant la deuxième ligne.

Windows PowerShell

```powershell
py -3 travel_pack.py travel-pack.json "E:\NoxForge\Models"
py -3 travel_pack.py travel-pack.json "E:\NoxForge\Models" --apply
```

Linux

```sh
python3 travel_pack.py travel-pack.json "/media/user/SSD/NoxForge/Models"
python3 travel_pack.py travel-pack.json "/media/user/SSD/NoxForge/Models" --apply
```

Each new file is read back and checked with SHA-256 before publication. Select every numbered part and any projector separately. Only indexed model files are copied. This excludes chats, engines, tokenizer JSON and other unindexed dependencies. The check compares bytes to the current source, not a publisher signature.

Chaque copie est relue et comparée à la source par SHA-256. Aucun remplacement. En cas d’arrêt, les fichiers terminés restent sur le SSD. Relance la commande pour ignorer les copies identiques. Sélectionne toutes les parties numérotées et le projecteur éventuel. Les configurations JSON, moteurs, conversations et autres dépendances hors inventaire restent à part. Relance **Rescan** sur la cible et teste le modèle avant toute suppression des originaux.
