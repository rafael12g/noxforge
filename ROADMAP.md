# NoxForge roadmap · One drive, multiple hosts

[Français](#français) · [Portable setup](PORTABLE.md) · [Model candidates](MODELS.md) · [Experiments](BENCHMARKS.md)

## English

The library comes first. Hardware checks and benchmarks help choose how to run each file. A successful scan proves that a file is present. Engine support and inference quality require separate evidence.

| Stage | User outcome | Acceptance test |
|---|---|---|
| 0.2.3 · Available | Search eight file formats, inspect storage and save optional chats beside the application | Moving the folder preserves relative inventory and a saved test conversation |
| 0.2.4 · Starter in preview | Import a model from a trusted source with an explicit destination and byte count | Check space, revision, license and digest. Resume interrupted transfers. Keep incomplete files out of the library and never replace existing weights silently |
| 0.2.5 · Hardware | See RAM, VRAM and backend options on each host | Distinguish shared memory from dedicated memory. Unknown values stay unknown. Keep profiles separate per host |
| 0.3 · Extend single-file launch | Select a GGUF, inspect the proposed runtime and start an approved local engine | Handle spaces and changed drive letters. Pass arguments without a shell. Confirm model identity, handle missing shards and stop only processes started by NoxForge |
| 0.4 · Everyday use | Connect the library to chat, profiles and packaged desktop launchers | Start from a clean supported PC, switch models and restore the previous settings after failure |
| 0.5 · Multimodal | Ask questions about screenshots and PDFs | Identify a detail in a real image and cite the correct page with a smaller fallback model |
| 0.6 · Knowledge | Search selected Wikipedia editions, RFCs and technical manuals offline | After moving the drive, reopen the exact cited passage without network access |
| 0.7–0.8 · Community and tools | Share reviewed hardware profiles and use specialist audio, image, video and 3D adapters | No automatic uploads. Validate imports and test cancellation, licensing and disk limits for each adapter |
| 1.0 · Stable library | Choose manual, speed, quality or automatic routing | Explain each choice, honor user overrides, test offline upgrades and recover from missing engines |

Planning targets carry no deadline. Distributed inference, multi-agent cooperation and isolated extensions remain research topics. Contributions to benchmark reproducibility, llama-bench import and engine verification remain welcome.

## Français

**Priorité au SSD.** Les tests de performance servent à décider comment lancer une IA sur le PC branché au disque. Les versions suivantes sont des objectifs, sans date garantie.

- **0.2.3 disponible** — inventaire par chemins relatifs, filtres, espace disque et conversations sauvegardées au choix sur le SSD. Cette version utilise un moteur externe.
- **0.2.4** — premier modèle Qwen en préversion. Étendre le catalogue et télécharger avec contrôle de la licence, de la taille et de l’empreinte. Reprendre après interruption sans écraser un fichier existant.
- **0.2.5** — identifier les moteurs et la mémoire disponible par machine. Distinguer VRAM dédiée et mémoire partagée.
- **0.3** — sélectionner un GGUF, vérifier ses dépendances et lancer un moteur autorisé. Tester les chemins avec espaces, les changements de lecteur et les fichiers manquants.
- **0.4** — relier bibliothèque, profils et chat, puis simplifier le lancement sur un PC neuf.
- **0.5–0.6** — analyser images et PDF, indexer les sources choisies et retrouver un passage cité sans Internet après déplacement du disque.
- **0.7–0.8** — partager volontairement des profils matériels et intégrer les outils audio, image, vidéo et 3D avec annulation et contrôle de l’espace libre.
- **1.0** — permettre un choix manuel ou automatique explicable et des mises à jour hors ligne avec récupération en cas d’erreur.

[Tester un déplacement](https://github.com/rafael12g/noxforge/issues/new?template=portable.md) · [Proposer une amélioration](CONTRIBUTING.md)
