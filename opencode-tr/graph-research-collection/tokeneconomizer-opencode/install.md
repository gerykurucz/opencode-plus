# Install — TokenEconomizer OpenCode plugin

Prerequisites: Python 3.10+ on PATH, a clone of the source repo left in place
(the plugin reads its dispatcher from there).

1. Clone the source repo (read-only reference; never modified by this collection):

   git clone https://github.com/microsoft/TokenEconomizer.git
   # keep it at a stable path, e.g. ~/src/TokenEconomizer

2. Install the OpenCode plugin file:

   mkdir -p ~/.config/opencode/plugins
   cp ~/src/TokenEconomizer/plugin/opencode/tokeneconomizer.ts \
      ~/.config/opencode/plugins/tokeneconomizer.ts

   (The vendored copy in this collection, `tokeneconomizer.ts`, is byte-identical
   to upstream and may be used instead of cloning just for the file.)

3. Point the plugin at the dispatcher:

   export TE_CORE_PATH="$HOME/src/TokenEconomizer/plugin"

   Add that to your shell rc so it applies to every session. `TE_PLUGIN_ROOT`
   (a folder containing `scripts/`) works too.

4. Start opencode. Commands run from the plugin's own server:

   /tokeneconomizer/status
   /tokeneconomizer/microskills
   /tokeneconomizer/config
   /tokeneconomizer/repos

   Terminal (opencode 1.x): ~/.tokeneconomizer/bin/te --host opencode <command>

5. Tune (repo-scoped, additive, all reversible):

   /tokeneconomizer:config set microskills=on
   /tokeneconomizer:config set loopguard=on
   /tokeneconomizer:config set toolprune=off   # not yet wired for opencode

   Add `--global` to apply to every repository.

6. Verify: `~/.tokeneconomizer/bin/te --host opencode status` in a repository.

Uninstall: remove `~/.config/opencode/plugins/tokeneconomizer.ts` and unset
`TE_CORE_PATH`; state stays in `~/.tokeneconomizer/` until you delete it.
