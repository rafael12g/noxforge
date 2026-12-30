# Model atlas · Catalogue des IA

**Planning inventory, not a compatibility certificate.** Search locally with `python noxforge.py catalog vision`. Use `models` with the chosen engine for actual IDs. Nothing is downloaded or bundled. Each name denotes a family or candidate, not an install command. The inventory is open-ended.

**FR** — T = texte à essayer avec un serveur compatible. V = vision à tester avec un moteur compatible. R = recherche documentaire prévue. S = moteur spécialisé à intégrer. E = piste expérimentale. Aucun modèle réel n’a encore été validé dans la CI. Les familles peuvent inclure plusieurs variantes et licences.

## Offline catalog · Catalogue intégré

Choose an activity in **Library → Model guide**. 59 single-file Q4_K_M or UD-Q4_K_M candidates are bundled as metadata only. The list excludes matching filenames (including the Hub digest prefix), then checks estimated disk and memory budgets. Renaming files can hide a match. Size estimates are rounded. **Check on Hugging Face** requests metadata for the chosen repository. Review the exact file, publisher and license before approving any transfer.

Dans **Library**, choisis ton usage. Le catalogue fonctionne hors ligne avec 59 références Q4_K_M ou UD-Q4_K_M. Les poids restent à télécharger. Le classement repose sur des tailles arrondies et la mémoire estimée. Un nom identique peut masquer une autre version. **Vérifier en ligne** consulte le dépôt sans télécharger le modèle. Vérifie la licence et la source avant de confirmer.

**All models** shows every size, including files over budget. Search by family. Projector memory is excluded. Check runtime support. [Qwen4 35B](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/main) uses a separate directory layout outside this single-file workflow.

**Tout le catalogue** affiche aussi les modèles trop lourds. Filtre par famille et ajoute tes choix au **Travel Pack**. Indique les Go libres du SSD cible. Le calcul additionne les tailles arrondies une seule fois par dépôt, sans moteur ni marge. Le plan temporaire disparaît au rechargement. Aucun fichier copié ou téléchargé.

## 01 / Chat, code and reasoning

T means the text protocol exists. A server must actually load an instruction-tuned checkpoint with a suitable chat template. Size bands are selection targets, not memory guarantees.

| Group | Candidates | First experiment |
|---|---|---|
| T · Tiny / léger | SmolLM2, SmolLM3, LFM2, TinyLlama, Qwen2.5 0.5B | CPU baseline, short French replies |
| T · Laptop | Qwen3 4B, Qwen3 8B, Gemma 3 4B, Llama 3.2 3B, Phi-4-mini | Compare 2K and 4K contexts manually |
| T · General | Mistral 7B Instruct, Mistral Nemo, Ministral, Gemma 3 12B, Llama 3.1 8B | Summarize the same French document |
| T · 27–32B central assistant | Qwen3.5-27B, Gemma 3 27B, Qwen3 32B, Mistral Small 3.1 24B (alternative) | Text first, measure memory before vision |
| T · Coding | Qwen2.5-Coder, Qwen3-Coder 30B-A3B, Devstral, DeepSeek-Coder-V2, StarCoder2 Instruct, Codestral | Review a small diff without executing it |
| T · Reasoning | DeepSeek-R1 Distill, QwQ-32B, Phi-4-reasoning, gpt-oss-20b | Check answers against fixed reference problems |
| T · Math | Qwen2.5-Math, DeepSeekMath, Mathstral | Compare exact answers and explanation length |
| T · Large server | gpt-oss-120b, DeepSeek-V3, DeepSeek-R1, Kimi K2, GLM-4.5, Mixtral | Verify weights fit the host before loading |
| T · Community fine-tunes | Dolphin, OpenHermes, Nous Hermes, community abliterated variants | Record parent, revision, license and evaluation differences |
| S · Translation | NLLB-200, MarianMT, MADLAD-400 | Parallel French and English reference set |

## 02 / Documents, search and vision

| Group | Candidates | Needed before integration |
|---|---|---|
| V · Vision chat | Qwen3.5-27B, Qwen2.5-VL, Qwen3-VL, Gemma 3 27B, LLaVA, MiniCPM-V, Pixtral | Image payloads, size limits, visual encoder and test chart |
| V · Video understanding | Qwen2.5-VL, Video-LLaVA, InternVL | Frame selection and timestamp citations |
| R · OCR / PDF | PaddleOCR, Tesseract, GOT-OCR, Docling | Page references, scans and layout fixtures |
| R · Embeddings | BGE-M3, multilingual-e5, Nomic Embed, Qwen3-Embedding | Local index with model revision and dimension |
| R · Reranking | BGE-reranker-v2-m3, Qwen3-Reranker | Evaluate top-five retrieval on a bilingual corpus |
| S · Object detection | YOLO, RT-DETR, Grounding DINO | Labels and bounding boxes |
| S · Segmentation / depth | SAM 2, Depth Anything V2 | Mask and depth-map export |

## 03 / Creative tools and specialist workloads

| Group | Candidates | Needed before integration |
|---|---|---|
| S · Image generation | FLUX.1 Schnell, SDXL, Stable Diffusion 3.5, Qwen-Image | Separate image worker, seed and output directory |
| S · Image editing | Qwen-Image-Edit, ControlNet, InstructPix2Pix | Local input selection and previews |
| S · Restoration | Real-ESRGAN, GFPGAN, RIFE | Frame pipeline and storage limits |
| S · Video generation | Wan 2.2, LTX-Video, HunyuanVideo, CogVideoX | Queue, cancellation and scratch-space checks |
| S · Speech recognition | Whisper large-v3-turbo, faster-whisper, whisper.cpp | Timestamped transcription and language choice |
| S · Voice | Kokoro, Piper, F5-TTS | Voice rights, playback and WAV export |
| S · Audio cleanup | Demucs, DeepFilterNet | Per-track outputs and sample-rate tests |
| S · Music | ACE-Step, MusicGen | Separate audio adapter and licensing review |
| S · 3D | TRELLIS, Hunyuan3D, TripoSR | Mesh export and resource limits |
| E · Forecasting | Chronos, TimesFM, Moirai | Time-ordered evaluation and baseline |
| E · Tables / anomalies | TabPFN, Isolation Forest | CSV schema and held-out examples |
| E · Robotics | LeRobot, SmolVLA | Simulation-only evaluation |
| E · Scientific literature | SciBERT, SPECTER2 | Article retrieval and citations |

## How a candidate becomes verified

1. Link the original model card, exact revision, license and quantized artifact. Document any separate projector. Check redistribution independently.
2. Record engine build, backend, OS, CPU, GPU, RAM, VRAM and context. Report file bytes separately from peak memory.
3. Reproduce a relevant task locally and share a redacted report. A successful text reply does not verify vision, speed or benchmark controls.
4. Link evidence in a pull request. Keep failures visible. Only mark the exact tested combination verified.

Earlier informal labels such as DeepSeek 4.1 Flash, Mistral 5 Nano, GLM-5.3 Flash, Qwen4 and Kimi K3.1 Pro need an exact upstream identifier and artifact before inclusion in a download plan. No SSD total is guaranteed.

Discovery links: [Qwen](https://huggingface.co/Qwen) · [Gemma](https://huggingface.co/google) · [DeepSeek](https://huggingface.co/deepseek-ai) · [Mistral](https://huggingface.co/mistralai) · [GGML](https://github.com/ggml-org) · [Model search](https://huggingface.co/models)

## Atlas · Multi-file repositories

**Library → Atlas** searches a 2026-12-30 snapshot of public [Hugging Face model listings](https://huggingface.co/models) by pipeline tag and repository ID. The 1,007 distinct IDs across 26 tasks include conversions, variants and specialist components. Listings can move, become gated or disappear. They are discovery links, not endorsements, benchmarks or 1,007 independent architectures. Review each model card and license.

**Inspect files** contacts the chosen repository. Review the revision, paths and total before confirming. Downloads preserve subdirectories in `Models/Bundles/owner/repository/revision/`. Retry the same revision to resume and recheck existing files. A new revision uses a separate directory. A data-only bundle can include multiple variants. It excludes scripts, pickle weights and unsupported paths. It may lack files required by external engines. The SSD launcher uses llama.cpp with optional vision support. Do not start a projector or diffusion model as a chat model.

- [Qwen3 235B Q4_K_M](https://huggingface.co/unsloth/Qwen3-235B-A22B-Instruct-2507-GGUF/tree/main/Q4_K_M) has three parts. Standard five-digit GGUF sets are grouped by directory and full prefix. Missing parts exclude a set. AutoFit sums sizes. Launch checks each header and any digests recorded in this session, then passes the first part to llama-server. A single manual hash cannot validate a set.
- [Solar Open2 250B](https://huggingface.co/upstage/Solar-Open2-250B) uses Safetensors. Use the publisher's supported external runtime. Parameter count alone does not determine RAM, VRAM or disk requirements.

**Français** — Dans Atlas, filtre par tâche ou nom, puis vérifie en ligne les fichiers disponibles. Contrôle la licence et le poids total avant transfert. Les poids LFS sont contrôlés par SHA-256 et les petits fichiers Git par identifiant de contenu. Un dépôt peut inclure plusieurs variantes. Un ensemble de données ne garantit pas une installation complète. Les moteurs audio et diffusion restent externes. La vision demande un modèle compatible. Pour les lots fractionnés, garde les noms et dossiers d’origine. Un fichier renommé, un index incomplet ou des composants incompatibles peuvent empêcher le chargement.


## Versions · DeepSeek, Mistral, GLM, Kimi

Atlas combines family, task and search filters. **Original publishers** restricts results to [DeepSeek](https://huggingface.co/deepseek-ai), [Mistral](https://huggingface.co/mistralai), [Z.ai](https://huggingface.co/zai-org) and [Moonshot](https://huggingface.co/moonshotai). Other matches use repository names and may be third-party conversions or derivatives. Large reference checkpoints can exceed 250B. Check the exact file list and runtime before downloading.

Dans Atlas, sélectionne une famille puis saisis une version ou un usage. **GGUF de la famille** affiche les variantes du guide, toutes tailles confondues. Décoche **Tout le catalogue** pour revenir aux propositions selon l’usage, la mémoire et le disque. La sélection GGUF peut viser une autre génération du même éditeur. Une référence audio ou vision ne rend pas le chat multimodal.


## Vision · One image per turn

For llama.cpp, place the matching GGUF projector (filename starting with mmproj or projector) in Models/, rescan and choose the main model first. Select its projector under Vision, then launch. Check the pairing yourself. AutoFit excludes the projector and image tokens. Compatible local v1 or Ollama servers can also be started separately.

Dans le chat, ouvre **Vision → Joindre une image**, ajoute une question et envoie. JPEG, PNG ou WebP de 8 Mio maximum. Le navigateur réencode une copie en JPEG, côté long de 1 024 pixels maximum. Le moteur local reçoit l’image pour ce tour uniquement et peut avoir ses propres journaux. Les sauvegardes et exports NoxForge gardent la question et la réponse, sans les pixels. Pour une nouvelle analyse, joins à nouveau l’image. Une réponse peut contenir des informations privées visibles sur la photo.
