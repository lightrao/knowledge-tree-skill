# Knowledge Tree Skill

Turn reviewed material from conversations, research, or personal notes into a local Markdown knowledge tree. Navigate down topic folders and across note links. Return to original sources only when the notes are not enough.

中文简介：目录和索引用于导航，叶子笔记回答具体问题。多段对话可以汇入同一个叶子，但保留出处、增量和分歧。查询只读，草稿经审查后才入库。

## Add it to a project

The portable skill lives in [`skills/knowledge-tree/`](skills/knowledge-tree/SKILL.md). From a project using Pi, install just this skill with the [skills CLI](https://skills.sh/docs/cli):

```sh
mkdir -p work/tmp work/npm-cache
TMPDIR="$PWD/work/tmp" npm_config_cache="$PWD/work/npm-cache" \
  npx skills add lightrao/knowledge-tree-skill --agent pi --skill knowledge-tree
```

Alternatively, copy `skills/knowledge-tree/` into your agent's **project-level** skills directory. Pi loads it from `.agents/skills/knowledge-tree/`; use `/skill:knowledge-tree` to invoke it explicitly. No global install is required.

The helper uses Python 3.10+ and the standard library. From the project root, create a local virtual environment if you do not already have one:

```sh
mkdir -p work/tmp
TMPDIR="$PWD/work/tmp" python3 -m venv --without-pip work/.venv
```

Run the commands from the project root, not from the skill directory. This example assumes the Pi project path above:

```sh
SKILL_DIR=.agents/skills/knowledge-tree
work/.venv/bin/python -B "$SKILL_DIR/scripts/knowledge_tree.py" tree
work/.venv/bin/python -B "$SKILL_DIR/scripts/knowledge_tree.py" search timestamp
work/.venv/bin/python -B "$SKILL_DIR/scripts/knowledge_tree.py" related field-journal/note-format.md
work/.venv/bin/python -B "$SKILL_DIR/scripts/knowledge_tree.py" check
```

To try those commands with the [fictional examples](skills/knowledge-tree/assets/example/notes/index.md), copy `assets/example/notes/` from the installed skill into a **new sandbox project** as `notes/`. Do not copy these over any existing notes. The example sources are in `assets/example/sample-sources.md`.

## What the helper does and does not do

- Reads `notes/` in the current project, skipping hidden entries and symbolic links. It shows the tree, searches leaf text, lists links and backlinks, and checks relative Markdown links.
- Does not parse chat export archives, perform semantic merge, write notes, or use the network. The Skill guides an agent through research and drafting; humans approve publication into the knowledge tree.
- Private source material and unpublished drafts belong outside the public skill. A local CLI does **not** make a hosted agent's model local; do not send private sources or unreviewed drafts to it.

For development, run the tests from this repository's root with a local virtual environment:

```sh
TMPDIR="$PWD/work/tmp" work/.venv/bin/python -B -m unittest discover -s tests -v
```

## License

[MIT](LICENSE).
