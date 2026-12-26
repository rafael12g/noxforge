# Take NoxForge to another computer

[Guide français](#français) · [Hardware checks](SUPPORT.md) · [Security notes](SECURITY.md)

## Set up once

1. Extract the ZIP to a writable folder on a trusted SSD. The host needs Python 3.10+ and a browser. Keep the whole release together.
2. Run **Start-SSD.cmd** on Windows or `python3 gui.py --portable` from that folder on macOS and Linux. The launcher creates Models and Workspace beside gui.py. Keep the terminal open.
3. Put your own files in Models. First-level folders Chat, Code, Vision, Audio, Image, Video and Embeddings organize the storage chart. Other names work and appear under Other. Nested paths stay relative.
4. Choose **Rescan**, filter by file format or filename, and check total bytes. **Try demo** shows fictional data. Return with **My files**.
5. For external chat, start your trusted engine separately, load the appropriate model in it and choose **Models** in NoxForge. The inventory never loads a weight or executes its code.

| Mode | Files listed | Save locally destination |
|---|---|---|
| Start-SSD.cmd or --portable | Models beside gui.py | Workspace/chats.sqlite3 beside gui.py |
| Start.cmd or plain gui.py | Same folder | ~/.noxforge/chats.sqlite3 |

No automatic migration between databases. Save locally writes unencrypted messages and attached text only after confirmation. The browser may still store downloads and history on the host. A server may keep logs. The data folder is portable even though engines, drivers and Python are host prerequisites.

## Move or upgrade

Stop the terminal server with Ctrl+C and stop engines using the drive before ejecting it. Copy the complete folder or reconnect the drive. Launch in the same mode. No drive letter is recorded in the inventory. For upgrades extract the new release separately, back up Models and Workspace, then move those two folders into the new installation with all servers stopped. Never overwrite an existing chat database.

## What counts

GGUF, SafeTensors, ONNX, GGML, TFLite, PT, PTH and CKPT extensions are recognized case-insensitively. Each physical directory entry counts separately, including shards and hard links. Quantization is a filename hint. Files are not validated or deduplicated. Logical size may differ from space used on disk. Links and reparse points are skipped. A skipped item can also mean missing permissions.

To inspect another folder without moving it, use `python noxforge.py inventory "D:/My Models"`. This prints JSON with relative names. Never post an unreviewed inventory, private filenames or chats.

## Français

Extrais l’archive sur un SSD de confiance. Lance **Start-SSD.cmd** ou `python3 gui.py --portable`. Place les poids dans **Models** à côté de gui.py, par exemple dans Models/Chat ou Models/Code. Clique sur **Rescan**. Le bouton **Try demo** permet de tester les filtres sans télécharger d’IA.

**Save locally** conserve les conversations choisies en clair dans Workspace/chats.sqlite3. Le lancement classique garde ses propres sauvegardes sur le PC. Aucune copie automatique entre les deux. Arrête le serveur et les moteurs avant d’éjecter le SSD. Après reconnexion, relance en mode portable. Pour une mise à jour, sauvegarde Models et Workspace puis déplace ces dossiers dans la nouvelle installation arrêtée.

L’inventaire indique les fichiers présents. Il ne vérifie ni la compatibilité ni la sécurité des poids. Pour discuter, charge ton modèle dans un moteur local compatible, puis sélectionne-le dans **Models**. Pour démarrer un GGUF avec llama.cpp, suis le [guide Windows](README.fr.md#lancer-un-modèle-depuis-le-ssd).

## GGUF

From the extracted folder, pass your own trusted binary at startup. The browser cannot supply an executable. Recheck the path on each host. Keep downloaded runtimes and their libraries in a trusted directory.

```powershell
py -3 gui.py --portable --llama-server "C:\IA\llama.cpp\llama-server.exe"
```

On Linux or macOS use `python3 gui.py --portable --llama-server "/path/to/llama-server"`. The ordinary Start-SSD.cmd launcher still works for inventory, downloading and external engines.

- **Get Qwen2.5 0.5B** requests public [publisher metadata](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF) from Hugging Face. Confirm the revision, Apache-2.0 license, exact byte count and target before transferring. The single starter is [Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/blob/main/qwen2.5-0.5b-instruct-q4_k_m.gguf). No token, account, model upload or network request at app startup is needed for this feature.
- Retry the same button to resume from Models/Chat on a trusted writable drive. A server ignoring Range restarts the partial transfer. A verified SHA-256 is required before publication. Leave other programs and other NoxForge instances out of that directory during the transfer. If verification fails, move the .part file out of Models manually before retrying. Do not load it.
- **Launch & chat** runs a single trusted standalone GGUF on 127.0.0.1 port 8080 with 2048 tokens of context. It checks a fresh server alias before opening chat. The GGUF header check alone cannot certify user-supplied weights. Hardware offload uses runtime defaults. Multi-file models and external projectors are unsupported. No remote or shared-host use. Other local processes may access this server.
- **Library → Stop SSD server** stops only the child started by this session. Closing the tab leaves the server running. Use Ctrl+C in the terminal before ejecting the SSD. A saved chat references an ephemeral server alias, so start a fresh chat after restarting the runtime.
- The [Linux CPU browser test](https://github.com/rafael12g/noxforge/actions/runs/51801755194) interrupts the download, renames the application folder, resumes with HTTP 206 and verifies chat and shutdown. It uses a temporary folder, without physical USB media.

En cas de coupure, reclique sur **Get Qwen2.5 0.5B**. Le fichier partiel reste dans Models/Chat. En cas d’erreur SHA-256, déplace le fichier .part hors du dossier avant de recommencer. Utilise uniquement un SSD et des poids de confiance. Fermer l’onglet ne suffit pas pour arrêter le serveur. Utilise **Stop SSD server**, puis Ctrl+C avant de débrancher le disque. Après redémarrage du moteur, ouvre une nouvelle conversation.
