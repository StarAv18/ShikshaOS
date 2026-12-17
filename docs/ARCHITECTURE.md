# Learning studio architecture

The browser loads static files. studio.js routes hash navigation, draws native SVG plots and binds forms. core.js contains the trilingual cards, sparse term weights, phrase dictionary and quiz templates. The directed prerequisite graph is acyclic by construction. Scores rank complete cards. The app does not generate citations or send questions to a model.

Voice requests use local recognition only. The application asks for a single utterance, lets the learner edit the transcript and requires explicit search. Synthesis filters to local voices. Stop invalidates earlier callbacks. Unsupported devices retain text access.

progress.js reads records-v1 as ordered triples of topic index, correctness and timestamp. It replays them in order to compute per-topic estimates and due dates. The explanation key stores a language preference. The lab reads a separate practice pair. No usernames or raw questions are saved in these entries. The teacher fixture reads neither record set. This is separation of demo inputs, not a multi-user security boundary.

The service worker is enabled on dedicated localhost origins only. It fetches an allowlist of static files without credentials and rejects private or non-cacheable responses. Bump the cache version for any asset change. The private hosting endpoint remains online-only.

The Tk desktop experiment has no browser bridge. An independent loopback launcher injects an ephemeral session value into its own local page only. It serves an allowlist from dist and accepts a single question with no provider parameter. Its only model path is local. Browser note excerpts never enter this request automatically. Network destinations are fixed. See companion/README.md for release blockers.

The local launcher adds an example picker from the same Python templates used by the tests. POST /solve checks the session, host, origin, content type and input size before calling the bounded formula parser directly. It never queues inference. POST /ask keeps its own one-request limit. Neither endpoint exists on the private static site. The portable build takes tracked web assets, excludes the service worker and adds the local picker.

Tk uses a cancellation handle for each submitted question. Once connected, the handle can shut down the socket and suppress late results. The dormant personal path requires a confirmed quote plus a locked reservation and records reported token counts on settlement. Missing usage freezes the process budget. Cross-device accounting and provider-enforced limits remain external prerequisites.

Revision queue replays ordered attempts into a map keyed by topic and question seed. A miss inserts one pending question and a correct retry removes it. Lesson order places prerequisite topics first. Retry regenerates the item in the selected language. History restore validates the complete file locally before confirming replacement. No backup is sent to a server.

Optional desktop speech uses a fixed English grammar from PocketSphinx. A short local PCM capture or bounded WAV is decoded to a topic, then mapped to a static editable formula template. Audio and recognition output are excluded from history and exports. The user must separately submit the edited text. No provider receives the audio.

Static lesson retrieval uses reciprocal rank fusion of two ordered lists, literal keywords with curated phrases and sparse TF-IDF cosine matches. The first lesson and its direct prerequisite cards are retained before remaining matches, deduplicated to four cards. DFS validates graph references and rejects cycles. A lesson result is an extractive quotation from the chosen language and a shared example. Build checks pin the UTF-8 JSON of each passage including metadata with SHA-256 in docs/lesson-hashes.json. These checks cover project-authored lessons only. User notes and optional model drafts are separate.

The loopback companion reads and validates a bounded body before reserving the model slot. An active request owns one cancellation handle. When its client socket closes, the monitor interrupts the provider connection. The slot is released in a finally block. This cannot guarantee cancellation of engine work already dispatched. The local static allowlist excludes stray files. Native desktop packaging has a separate entry point and excludes keyring. The optional voice build checks local recognition, narration and adapter loading independently of live hardware.

Native privacy checks use a short-lived localhost TLS certificate and a random marker. The test replaces the imported HTTPS connection factory, keeping the production destination fixed. The test endpoint retains check results as booleans only. The transport validates provider mode, the request shape, model, authorization header, response size and output cap. A budget preview must match before the vault is read and the locked reservation still runs before sending. Only validated integer counters reach the desktop usage label. The personal route remains disabled.

## Guided practice

The tracker replays stored attempts in sequence and groups direct prerequisite reviews by topic. Export and restore use the existing schema. The teacher view generates two isolated synthetic classes with the same quiz engine and never queries the learner tracker. Learn parses bounded vertex-form coefficients and encodes only validated integers in a fragment. Algebra validates again before setting controls. Text search keeps the first occurrence of each exact excerpt and discards pending reads after navigation.

The browser worker strips only the URL fragment before matching its fixed asset list. Query strings stay distinct. Cache v8 refreshes the mobile file input styles. The WAV-only PyInstaller target bundles the decoder and speech synthesizer while excluding sounddevice and keyring. The source-only Windows adapter requests local machine persistence and rejects ignored settings.

Desktop Ask uses a formula-only branch that returns before any model call, including on unsupported input. The separate Ollama button retains the loopback route. Example selection asks before replacing text. A pending job locks selection and editing until its result is consumed. Topic recognition only fills the editor. The browser build has no dependency on the Tk picker.

Learn shares a single bilingual example picker across static and loopback editions. Fixed patterns parse numeric input only. The browser computes the ten example families locally. Algebra links pass through the existing bounds validator. Loopback Solve offline still uses the Python engine. Editing invalidates stale worked answers and aborts outstanding local model display. Synthetic delayed-response tests check cancellation separately from the live loopback formula path.

## Release verification

tests/release.py compares the tracked dist files with a separate site checkout and the offline ZIP, then recomputes the synthetic benchmark in memory. tests/browser.py serves the selected distribution on loopback, waits for service worker control and takes the browser offline. This isolates caching and persistence behavior from the host's sign-in layer. Desktop packaging and OS credentials need separate platform evidence.
