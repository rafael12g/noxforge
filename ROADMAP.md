# Roadmap

[Français](#français) · [Current CLI](README.md) · [Compatibility](SUPPORT.md) · [Model atlas](MODELS.md) · [Technical design](DESIGN.md)

## English

**The first question we want to answer reliably is “What works on my machine?”** A thread count that wins on one laptop can lose on another. Our first shared dataset should preserve enough context for someone else to repeat each experiment.

### Current preview

The 0.2.0 browser preview brings forward model selection, chat and benchmark charts. Version 0.2.1 adds streaming, Stop and session chat management. Version 0.2.2 adds manual SQLite snapshots and an offline hardware inventory.

- [x] Local text chat, one optional UTF-8 file and model selection through four server presets.
- [x] Single-pass Ollama benchmark with raw counters and Markdown summary, including [community contribution #3](https://github.com/rafael12g/noxforge/pull/3).
- [x] Offline demo and two-pass comparison. Reject inconsistent counters and flag overlapping results.
- [x] Searchable planning catalog. No weight downloads or verified model ranking.
- [ ] Document independent runs on physical machines.

### Next milestone · 0.2.x / Reproducibility

| Work item | Evidence required to close it |
|---|---|
| [First hardware experiment](https://github.com/rafael12g/noxforge/issues/2) | Publish two repeatable reports from different machines, including a CPU-only run. Preserve negative results. |
| Server validation | One versioned report per preset. List IDs, hold a two-turn conversation with an attachment, record errors and confirm offline behavior. |
| llama-bench import | Parse a versioned upstream fixture offline. Keep prompt processing and generation in separate columns. Reject unsupported formats. |
| Report review | Show which fields are safe to share, list unknown settings and flag mismatches before recommending a rerun. |
| Release readiness | Complete a clean-checkout quick start on Windows, Linux and macOS. Link evidence, limitations and changes in a tagged release. |

### Beyond 0.2

These are proposed milestones in dependency order. Numbers are planning labels. No delivery dates are committed.

| Target | User outcome | Acceptance test |
|---|---|---|
| 0.3 · Tuning | Compare CPU, GPU and mixed offload. Inspect memory, cold load, first token, prompt and generation separately. | Reproduce the same sweep on two hosts. Display measured and requested settings separately, retain failures and restore prior settings. |
| 0.4 · Desktop | Pick a model, stream or cancel a reply, switch chats and optionally keep local history. | Complete a two-turn chat without Internet. Cancel, resume, export and erase history. Explain unavailable controls. |
| 0.5 · Documents | Ask about a screenshot, scanned PDF or diagram. Evaluate a 27–32B reference and a smaller alternative. | Locate a detail visible only in an image, cite the right page and reject oversized inputs before loading. |
| 0.6 · Portable library | Carry weights, citations and a searchable index on an external SSD. | Move the drive to a second supported host. Resolve paths, check storage, reopen a cited passage offline and re-evaluate hardware settings. |
| 0.7 · Shared profiles | Import, inspect, redact and voluntarily contribute benchmark reports. | Reject invalid data. Show exactly what would be sent, exclude chats and require explicit submission. |
| 0.8 · Specialist tools | Transcribe speech, then add image, voice, restoration, video and 3D workers. | Each worker has a license record, resource limits, a local test fixture, predictable outputs and cancellation. |
| 1.0 · Stable core | Keep manual selection and offer optional speed, quality and automatic modes. | Explain model and engine choice, respect memory limits, allow override, migrate settings and pass offline regression tests. |

### Research, no committed milestone

Distributed inference on trusted machines, multi-agent workflows, isolated extensions, lightweight training and specialist scientific tools need separate designs. Before a prototype can become a default, document permissions, cancellation, failure recovery and a measured benefit over a single-host baseline.

## Français

**Priorité actuelle** — savoir si un réglage reste intéressant une fois l’ordre des essais inversé, puis permettre à une autre personne de reproduire le résultat. Les numéros ci-dessous indiquent une direction. Ils ne correspondent pas à des versions déjà publiées.

### Disponible

La préversion web 0.2.0 inclut les graphiques, le choix du modèle et le chat. La version 0.2.1 ajoute les réponses progressives, Stop et la gestion des conversations de la session. La version 0.2.2 ajoute la sauvegarde manuelle SQLite et le diagnostic matériel hors ligne.

- [x] Chat texte avec pièce jointe facultative, choix du modèle et quatre profils de connexion.
- [x] Catalogue consultable sans serveur. Les modèles et leurs poids restent à installer séparément.
- [x] Mesure des threads sous Ollama, export JSON, tableau Markdown et comparaison aller-retour.
- [x] Démonstration avec des données fictives, accessible sans modèle ni carte graphique.
- [ ] Validation indépendante sur du matériel physique.

### 0.2.x · Prochaine étape

1. Obtenir [deux rapports reproductibles](https://github.com/rafael12g/noxforge/issues/2) sur des machines différentes, dont une en CPU seul. Conserver les essais peu concluants.
2. Tester Ollama, llama.cpp, LM Studio et vLLM avec leurs versions exactes. Lister les modèles, joindre un fichier, poursuivre le dialogue et vérifier le comportement hors ligne.
3. Lire un export réel et versionné de llama-bench. Distinguer vitesse de traitement du prompt et génération. Refuser les formats inconnus.
4. Signaler les métadonnées manquantes avant partage et guider la reproduction d’une mesure.
5. Avant de publier une version, vérifier le démarrage depuis un dossier neuf sur les trois systèmes et joindre les limites connues.

### 0.3–0.5 · Performance et interface

- **0.3** — mesurer séparément le chargement à froid, le premier token, le prompt et la génération. Tester les couches GPU, le batch, Flash Attention, le cache KV et plusieurs contextes. Ne présenter que les compteurs disponibles. Restaurer les réglages après le test.
- **0.4** — sélectionner un modèle, arrêter une génération et reprendre la conversation. Rendre l’historique local facultatif, exportable et effaçable.
- **0.5** — tester Qwen3.5-27B ou Gemma 3 27B avec une alternative légère. Retrouver un détail visible uniquement sur une image et citer la page exacte d’un PDF scanné, sans connexion.

### 0.6–1.0 · Bibliothèque, communauté et outils

- **0.6** — changer de PC ou de lettre de lecteur sans perdre les modèles. Rechercher un passage hors ligne dans Wikipédia FR/EN, les RFC et la documentation technique. Vérifier les tailles, les licences et les empreintes des fichiers.
- **0.7** — séparer les profils par machine. Prévisualiser, anonymiser et partager volontairement les mesures. Refuser les rapports invalides avant import.
- **0.8** — commencer par la transcription, puis intégrer image, voix, restauration, vidéo et 3D. Annuler un traitement et retrouver ses sorties sans quitter le chat.
- **1.0** — conserver le choix manuel. Les modes rapide, qualité et automatique devront expliquer le choix du modèle et du moteur, respecter la mémoire disponible et permettre de changer d’avis sans perdre la conversation.

### Recherche sans échéance

Le calcul distribué, les agents coopératifs, les extensions isolées et l’entraînement léger restent à étudier. Une expérimentation devra préciser les permissions, la reprise après erreur et le bénéfice mesuré sur une tâche réelle.

## Decisions / Décisions

[Open an issue](https://github.com/rafael12g/noxforge/issues/new/choose) in English or French with one problem and an observable success condition. Reproducible failures, privacy and cross-platform usability come first. Implementation requires code, tests and docs. Hardware claims also require a linked real-world report.
