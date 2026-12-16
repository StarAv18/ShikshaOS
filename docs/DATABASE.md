# Storage and deletion

The local storage entries are keyed by browser origin and profile. There is no shared roster, server database or student identity.

| Entry | Contents | Removal |
| --- | --- | --- |
| records-v1 | JSON list of [zero-based topic ID, correct boolean, Unix milliseconds] | Settings → Clear lesson history |
| practice | Algebra [correct, total] | Algebra Lab → Clear history |
| explanation | Preferred language | Change selection or clear site data |
| Uploaded notes | Memory only, original text fragments and line numbers | Remove notes or reload |
| Synthetic classes | Deterministic fixtures | Nothing persisted |

Settings exports lesson history only. Do not post the export publicly. The private deployment, static local server and local-model launcher have different origins and therefore independent histories. On shared devices use separate browser profiles. Local file storage can be unavailable. When blocked, the open page can hold progress only in memory.
