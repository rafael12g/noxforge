# Take NoxForge to another computer

[Guide français](#français) · [Hardware checks](SUPPORT.md) · [Security notes](SECURITY.md)

## Set up once

1. Extract the ZIP to a writable folder on a trusted SSD. The host needs Python 3.10+ and a browser. Keep the whole release together.
2. Run **Start-SSD.cmd** on Windows or `python3 gui.py --portable` from that folder on macOS and Linux. The launcher creates Models and Workspace beside gui.py. Keep the terminal open.
3. Put your own files in Models. First-level folders Chat, Code, Vision, Audio, Image, Video and Embeddings organize the storage chart. Other names work and appear under Other. Nested paths stay relative.
4. Choose **Rescan**, filter by file format or filename, and check total bytes. **Try demo** shows fictional data. Return with **My files**.
5. For chat, start your trusted engine separately, load the appropriate model in it and choose **Models** in NoxForge. The inventory never loads a weight or executes its code.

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

L’inventaire indique les fichiers présents. Il ne vérifie ni la compatibilité ni la sécurité des poids. Pour discuter, charge ton modèle dans un moteur local compatible, puis sélectionne-le dans **Models**. Le téléchargement intégré et le lancement automatique restent à développer.
