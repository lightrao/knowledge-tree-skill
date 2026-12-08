# Knowledge Tree Skill

**Find a past answer without rereading the whole conversation.** Knowledge Tree helps an AI assistant search your notes, follow related topics, and turn overlapping material into one useful note without losing sources or disagreements.

A **Skill** is a set of instructions and tools for an AI assistant, such as Pi. This one works with ordinary Markdown files (`.md`) in a project folder you control. It is not a separate app or a cloud knowledge base.

## When would I use it?

| If you're thinking… | Try asking your assistant… |
| --- | --- |
| I know we discussed this, but where was it? | “Use Knowledge Tree to find what my notes say about field-note timestamps. Show me the source.” |
| These two conversations repeat each other, but each adds something useful. | “Draft one note from these two excerpts. Say the shared advice once, keep the extra details and disagreements, and show me the draft before saving it.” |
| I found the answer, but what should I read next? | “Show me the prerequisite and related notes for this topic.” |
| I moved some notes and may have broken links. | “Check which note links are broken. Don't change any files.” |

**What you get:** an answer with a path back to its note and, when recorded, its original source; or a proposed update you can review. A topic folder helps you find the right note. Links take you from that note to examples, exceptions, and related questions without going back through the folders.

**What it doesn't do:** it doesn't import ChatGPT, Gemini, or other chat archives, and installing it won't create a knowledge base from your account. Start with a few Markdown notes, or give your assistant two short, reviewed excerpts and ask it to draft a note. A search is read-only; applying a draft requires your approval.

## Try it with Pi in a new project

You need [Pi](https://pi.dev/), Node.js with `npx` for the installer, and Python 3.10+ for the local helper. The shell examples are for macOS, Linux, or WSL. Use the folder you want Pi to work in; for the demo, use a new folder with no existing `notes/`.

### 1. Install the Skill and set up local Python

Run these commands in that folder:

```sh
mkdir -p work/tmp work/npm-cache
TMPDIR="$PWD/work/tmp" npm_config_cache="$PWD/work/npm-cache" \
  npx skills add lightrao/knowledge-tree-skill --agent pi --skill knowledge-tree
```

If you don't already have the project's Python environment at `work/.venv/`, create it once:

```sh
TMPDIR="$PWD/work/tmp" python3 -m venv --without-pip work/.venv
```

The Skill is installed in this project, not globally. The Python helper uses only the standard library. Using another Agent Skills-compatible assistant? Choose it in the [skills CLI](https://skills.sh/docs/cli) instead of Pi, or copy the entire [`skills/knowledge-tree/`](skills/knowledge-tree/SKILL.md) folder into that assistant's project-level skills directory.

### 2. Add the fictional example notes

```sh
if [ ! -e notes ] && [ ! -L notes ]; then
  cp -R .agents/skills/knowledge-tree/assets/example/notes ./notes
else
  printf '%s\n' 'notes/ already exists. Use a new demo folder instead.'
fi
```

The [demo notes](skills/knowledge-tree/assets/example/notes/index.md) compare two made-up recommendations about keeping a field journal. No personal data is needed for this example.

### 3. Ask your first question

Open Pi in the same folder. If Pi was already running there before installation, enter `/reload` first. Then enter this **in Pi**, not in your shell:

```text
/skill:knowledge-tree When should a field note include an exact timestamp? Show where the two sources disagree. Don't change any files.
```

**What to expect:** the answer should point to `notes/field-journal/timestamps.md` and explain the difference: one sample source recommends exact times for every entry; the other reserves them for time-sensitive observations. Neither is presented as a verified universal rule. No files should change.

## Use it with your own notes

Start with one question per note. You don't need to design a complete category tree first. For example:

```text
notes/
├── index.md                 # Optional directory of topics
└── projects/
    ├── why-we-chose-x.md    # One question, with reasons and sources
    └── when-to-revisit.md   # A linked question
```

When the same topic comes up again, ask for an update to the existing note. Keep the shared point once, add any unique conditions or counterexamples, and preserve meaningful disagreements. The [leaf template](skills/knowledge-tree/assets/leaf-template.md) and [workflow guide](skills/knowledge-tree/references/workflow.md) explain what to keep.

Keep original material and unpublished drafts outside the public Skill. The bundled helper doesn't use the network, but your assistant might use a hosted model. Don't send private source text or unreviewed drafts to a hosted model; use reviewed, sanitized material or keep processing on your machine.

中文速览：这是给 AI 助手使用的本地 Markdown 知识整理 Skill。适合回找聊过的问题、把几段对话合成一篇可追溯的笔记、顺着链接学习相关内容，或检查断链。不会自动导入聊天，也不会未经审查就改写笔记。

<details>
<summary>Use the helper without an AI assistant</summary>

Run these commands from the project folder that contains `notes/`:

```sh
helper=.agents/skills/knowledge-tree/scripts/knowledge_tree.py
work/.venv/bin/python -B "$helper" tree
work/.venv/bin/python -B "$helper" search timestamp
work/.venv/bin/python -B "$helper" related field-journal/note-format.md
work/.venv/bin/python -B "$helper" check
```

The helper matches keywords literally, lists incoming and outgoing note links, and checks relative Markdown links to note files. It doesn't infer meaning, check heading anchors, open external URLs, or write notes.

</details>

## Development and license

From this repository's root, with a local virtual environment and `work/tmp/` created:

```sh
TMPDIR="$PWD/work/tmp" work/.venv/bin/python -B -m unittest discover -s tests -v
```

[MIT License](LICENSE).
