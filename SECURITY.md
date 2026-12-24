# Security policy

The current main branch is an experimental preview. Report sensitive issues privately through GitHub private vulnerability reporting if available. Otherwise open an issue titled “Private contact requested” without technical details and wait for a private channel.

Use a trusted local runtime. The CLI uses a fixed loopback connection without HTTP redirects and rejects known remote model markers. This cannot enforce the runtime's network policy. For offline use, disconnect the network after installing your model and verify the full workflow. Treat model responses as untrusted text. Never execute suggested commands blindly.

No automatic report upload or chat storage is implemented in the client. Terminal history, runtime logs and exported reports can persist. Do not share secrets.

## Local v1 profiles

Only use loopback ports owned by a trusted server. The v1 adapter filters cloud-labelled model IDs but cannot detect aliases, proxies or remote inference. Ollama metadata checks apply only to the native profile. Model discovery sends no file. Starting chat submits the selected document with the first question and resends history on later turns.

## Browser preview

The GUI binds to a random IPv4 loopback port and checks the session token, Origin and Host for API calls. Keep the printed URL private. Do not expose the port through a proxy. Use only a trusted browser and local server. Close the terminal server with Ctrl+C after use. Exported JSON contains system and model details. Review it before sharing.

Chat exports include attachments and messages in plain text. Delete removes a conversation from the active tab only. It cannot remove downloads or server logs. Stop cancels the browser request. Backend computation can continue until the server detects disconnection.

## Saved snapshots

The GUI writes only when you choose Save locally or delete a saved copy. The SQLite database at `~/.noxforge/chats.sqlite3` stores the title, timestamp, model, engine, messages and attached text **without encryption**. Anyone with access to that account or its backups may read them. Closing a tab does not erase snapshots. Deleting a snapshot does not purge open copies, downloads, engine logs or backups. Do not rely on deletion for forensic erasure.

## SSD mode

With --portable the snapshot database is Workspace/chats.sqlite3 beside gui.py instead of the home directory. Only use trusted drives and machines. The inventory export contains relative filenames and volume capacity. It never grants permission to run a file. Never load unknown checkpoints solely because they appear in the list.
