# Security policy

The current main branch is an experimental preview. Report sensitive issues privately through GitHub private vulnerability reporting if available. Otherwise open an issue titled “Private contact requested” without technical details and wait for a private channel.

Use a trusted local runtime. The CLI uses a fixed loopback connection without HTTP redirects and rejects known remote model markers. This cannot enforce the runtime's network policy. For offline use, disconnect the network after installing your model and verify the full workflow. Treat model responses as untrusted text. Never execute suggested commands blindly.

No automatic report upload or chat storage is implemented in the client. Terminal history, runtime logs and exported reports can persist. Do not share secrets.

## Local v1 profiles

Only use loopback ports owned by a trusted server. The v1 adapter filters cloud-labelled model IDs but cannot detect aliases, proxies or remote inference. Ollama metadata checks apply only to the native profile. Model discovery sends no file. Starting chat submits the selected document with the first question and resends history on later turns.

## Browser preview

The GUI binds to a random IPv4 loopback port and checks the session token, Origin and Host for API calls. Keep the printed URL private. Do not expose the port through a proxy. Use only a trusted browser and local server. Close the terminal server with Ctrl+C after use. Exported JSON contains system and model details. Review it before sharing.

Chat exports include attached text and messages in plain text. Image bytes are sent to the selected engine for one turn and excluded from snapshots and exports. Replies can contain sensitive details. Delete removes a conversation from the active tab only. It cannot remove downloads or server logs. Stop cancels the browser request. Backend computation can continue until the server detects disconnection.

## Saved snapshots

Save locally defaults to a password-protected copy. Plaintext is optional and faster. The browser encrypts the title, engine, model, turns and attached text using Web Crypto AES-256-GCM (128-bit tag, fresh 12-byte IV) and PBKDF2-HMAC-SHA256 (600,000 iterations, fresh 16-byte salt) for each v1 snapshot. The database at ~/.noxforge/chats.sqlite3 retains timestamps, IDs, approximate lengths and generic labels. Passwords are not sent to the API. Protect the running browser, application, clipboard and engine separately. There is no password recovery or automatic migration of older data. JSON exports remain plaintext. Closing a tab does not erase snapshots. Deleting a snapshot does not purge open copies, downloads, engine logs or backups. Do not rely on deletion for forensic erasure.

## SSD mode

With --portable the snapshot database is Workspace/chats.sqlite3 beside gui.py instead of the home directory. Only use trusted drives and machines. The inventory export contains relative filenames and volume capacity. It never grants permission to run a file. Never load unknown checkpoints solely because they appear in the list.

## Runtime downloads

On Windows x64, Prepare runtime can contact GitHub for a fixed list of llama.cpp archives after confirmation. The server accepts a package name only, verifies pinned SHA-256 digests and extracts into a new session directory on a trusted writable drive. Verification checks archive identity, not driver compatibility. Protect the entire application folder from untrusted writers. Launching the local server remains a separate decision.

## Public model search

Model Hub sends search terms, repository IDs and selected download requests to Hugging Face. No authentication tokens are required. Results are third-party content. Review each publisher and model card. The app checks the selected revision, path, byte count and SHA-256 against public metadata, then checks the transfer digest and GGUF magic before publishing a file. This is not a safety review. Partial downloads remain under Models. Use a trusted writable drive and only one writer at a time.

## Local session and storage boundaries

Keep the printed session link private. The browser sends the session token in a header.
The local API requires the exact origin and host, a single session header, JSON content
and a fixed body length up to 512,000 bytes. Each UI response authorizes its bootstrap
script with a fresh nonce. This assumes a trusted copy of the application and its UI.

Benchmark JSON and non-streaming CLI responses are limited to 16 MiB. Streaming chat
accepts up to 1 MiB per line and 16 MiB per response. Split larger reports at the source.

NoxForge checks the selected llama-server executable against its in-memory SHA-256
fingerprint before starting it. After an intentional update, verify the distribution
and restart NoxForge. This check covers the executable within one session only.
It cannot authenticate the original selection, libraries, drivers or model files.

Snapshot checks cover the immediate directory, database, journal, WAL and SHM files.
New database files request owner-only permissions on POSIX. Existing permissions
are unchanged. Use OS access controls and an encrypted volume for private content.
Only protected snapshot payloads are encrypted. The database container remains readable. File checks assume exclusive control of the
folder during operations. Avoid shared writable folders and untrusted removable media.


Downloaded model hashes are remembered only for this process and selected path. Before launch NoxForge rereads the full GGUF when a session hash or a user-supplied SHA-256 is available. Other local files have no automatic integrity guarantee. A matching digest does not establish publisher trust or model safety.

Travel Pack plans contain relative paths and sizes in plaintext. Keep them private. Only use plans and separate directories you control. The copier rechecks its source inventory, refuses linked entries and verifies new copies against the source. It cannot authenticate the publisher or protect against concurrent changes by another process.
