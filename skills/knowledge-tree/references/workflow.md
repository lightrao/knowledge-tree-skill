# Knowledge tree workflow

## Storage and scope

- `notes/` contains reviewed Markdown notes. Use topic folders for coarse-to-fine navigation, optional `index.md` files for entry points, and leaf notes for knowledge. A single source can inform more than one leaf; a leaf can have many sources.
- Keep original material in the owner's local archive. Keep drafts and source-ID mappings in a project-local location excluded from Git. The tool does not read these directories, ingest export archives, or create indexes automatically.
- Record a safe source alias for each key claim. Use local private mappings when the exact ID, title, or link should not be exposed. Do not invent aliases that cannot be resolved by the owner.

## Merge by question, not by conversation

1. Identify one concrete question. Search for a canonical leaf before drafting a new one.
2. Compare claims in context. State shared knowledge once and keep its relevant sources. Add distinct scope conditions, examples, counterexamples, and results from each source. If the records conflict, explain the disagreement without silently choosing one.
3. Separate reported advice, direct observations, verified findings, and unknowns. Mention how and when a claim was verified, if it was. Repetition is not verification.
4. Link related leaves with a relationship label, such as prerequisite, example, or counterexample. Do not duplicate content just to place it in two folders.
5. Present a proposed update for approval. Apply only approved changes, run the bundled link check, and keep originals unchanged.

## Search and link limits

The helper uses case-insensitive literal Markdown search; it does not infer related topics. It supports plain relative inline Markdown links between notes, including percent-encoded paths. It checks the target file, not its heading anchors, and does not resolve reference-style links or `[[wikilinks]]`. External URLs and non-Markdown assets are not fetched or checked.
