#!/usr/bin/env python3
# Allowed and refused cases for guard.py and bash_guard.py, run as the hooks
# are run: a subprocess with the event on stdin, judged by its exit code.
#
#   python3 .claude/hooks/write-guard/test_guards.py

import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.realpath(os.path.join(HERE, "..", "..", ".."))
BRAIN = os.path.realpath(os.path.join(REPO, "..", "brain"))
ENV = dict(os.environ, CLAUDE_PROJECT_DIR=REPO)


def run(script, args, event, env=None):
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, script), *args],
        input=json.dumps(event), capture_output=True, text=True, env=env or ENV,
    )
    return proc.returncode, proc.stderr


class BashGuard(unittest.TestCase):
    def check(self, command, allowed, agent="aule", cwd=REPO):
        code, err = run("bash_guard.py", ["aule"], {
            "agent_type": agent, "cwd": cwd,
            "tool_name": "Bash", "tool_input": {"command": command},
        })
        self.assertEqual(code, 0 if allowed else 2, f"{command!r}: {err}")

    def test_allowed(self):
        for command in [
            "git status",
            "git diff main...HEAD --stat",
            "git log --oneline -5 origin/main",
            "git switch -c feat/aule",
            "git switch main",
            "git add .claude/agents/aule.md IMPLEMENTATION.md",
            'git commit -m "feat(agents): add aule; the smith" -m "Co-Authored-By: Claude <noreply@anthropic.com>"',
            'git commit -m "docs: never reads ../brain"',
            "git push -u origin feat/aule",
            "git pull --ff-only",
            "git fetch origin",
            'gh pr create --base main --title "feat: x" --body "Touches /tmp in prose only"',
            "gh pr view 73",
            "rg -n Aule .claude/agents",
            "ls -la .claude/hooks",
            "git log --oneline 2>&1 | head -20",
            "ls > /dev/null 2>/dev/null",
            "python3 .claude/hooks/write-guard/test_guards.py -v",
            "python3 -m py_compile .claude/hooks/write-guard/guard.py",
            "python3 .claude/scripts/gimli/mcp_server.py --help",
            "cd .claude && ls",
            "chmod +x .claude/hooks/write-guard/bash_guard.py",
            "git status && git diff\ngit log -1",
        ]:
            self.check(command, True)

    def test_refused(self):
        for command in [
            "git merge feat/aule",
            "git rebase main",
            "git reset --hard HEAD~1",
            "git clean -fd",
            "git checkout -- .",
            "git restore README.md",
            "git push origin main",
            "git push origin HEAD:main",
            "git push origin feat/x:main",
            "git push",
            "git push --force origin feat/aule",
            "git push --force-with-lease origin feat/aule",
            "git push -f origin feat/aule",
            "git push origin +feat/aule",
            "git add -f .claude/gandalf.env",
            "git branch -D feat/old",
            "git pull",
            "git -c core.hooksPath=/tmp commit -m x",
            "git -C ../brain status",
            "gh pr merge 73",
            "gh api repos/x/y",
            "rm -rf .claude",
            "rm file.txt",
            "curl https://example.com",
            "wget https://example.com",
            "pip install requests",
            "npm install",
            "sudo ls",
            "cat ../brain/core/profile.md",
            "ls /home/rpi-jarkendar/github/second_brain/brain",
            "rg secret ~/",
            "cd .. && ls",
            "cd ../brain",
            "ls /tmp",
            "echo $HOME",
            "echo `whoami`",
            "ls $(pwd)/..",
            "FOO=1 git status",
            "(cd .. && ls)",
            "ls &",
            "cat < x",
            "git commit -F - <<'EOF'\nmsg\nEOF",
            "echo x > notes.txt",
            "git status | sh",
            "ls | xargs rm",
            "python3 -c 'import os'",
            "python3",
            "python3 -m pip install x",
            "rg --pre cat x",
            "find . -delete",
            "bash script.sh",
            "git status; rm -rf .",
        ]:
            self.check(command, False)

    def test_other_agent_passes(self):
        self.check("rm -rf /", True, agent="frodo")

    def test_cwd_outside_repo(self):
        self.check("git status", False, cwd=BRAIN)

    def test_garbage_input(self):
        proc = subprocess.run([sys.executable, os.path.join(HERE, "bash_guard.py"), "aule"],
                              input="not json", capture_output=True, text=True, env=ENV)
        self.assertEqual(proc.returncode, 2)


class WriteGuard(unittest.TestCase):
    def write(self, path, args, allowed, agent="aule"):
        code, err = run("guard.py", args, {
            "agent_type": agent, "cwd": REPO,
            "tool_name": "Write", "tool_input": {"file_path": path, "content": "x"},
        })
        self.assertEqual(code, 0 if allowed else 2, f"{path}: {err}")

    def read(self, tool, tool_input, allowed):
        code, err = run("guard.py", ["aule", "--read", "repo"], {
            "agent_type": "aule", "cwd": REPO, "tool_name": tool, "tool_input": tool_input,
        })
        self.assertEqual(code, 0 if allowed else 2, f"{tool} {tool_input}: {err}")

    def test_repo_writes(self):
        repo = ["aule", "repo"]
        self.write(os.path.join(REPO, ".claude/agents/aule.md"), repo, True)
        self.write(os.path.join(REPO, ".claude/hooks/x/guard.py"), repo, True)
        self.write("IMPLEMENTATION.md", repo, True)
        self.write(os.path.join(REPO, ".git/config"), repo, False)
        self.write(os.path.join(BRAIN, "core/profile.md"), repo, False)
        self.write("../brain/backlog/x.md", repo, False)
        self.write(os.path.join(tempfile.gettempdir(), "x.md"), repo, False)

    def test_existing_specs_unchanged(self):
        strider = ["strider", "brain:current/trips"]
        self.write(os.path.join(BRAIN, "current/trips/x.md"), strider, True, agent="strider")
        self.write(os.path.join(BRAIN, "current/trips/x.py"), strider, False, agent="strider")
        self.write(os.path.join(REPO, "x.md"), strider, False, agent="strider")
        frodo = ["frodo", "brain:knowledge", "!brain:knowledge/personas"]
        self.write(os.path.join(BRAIN, "knowledge/personas/x/p.md"), frodo, False, agent="frodo")
        self.write(os.path.join(BRAIN, "knowledge/places/x.md"), frodo, True, agent="frodo")

    def test_dain_analyses_only(self):
        dain = ["dain", "brain:knowledge/finance/analyses"]
        self.write(os.path.join(BRAIN, "knowledge/finance/analyses/2026-10-18_X_q3-check.md"), dain, True, agent="dain")
        self.write(os.path.join(BRAIN, "knowledge/finance/analyses/x.py"), dain, False, agent="dain")
        self.write(os.path.join(BRAIN, "knowledge/finance/X/2026-Q3.md"), dain, False, agent="dain")
        self.write(os.path.join(BRAIN, "core/finance/finance.md"), dain, False, agent="dain")
        self.write(os.path.join(REPO, "x.md"), dain, False, agent="dain")

    def test_glorfindel_plans_only(self):
        glor = ["glorfindel", "brain:current/fitness/plans"]
        self.write(os.path.join(BRAIN, "current/fitness/plans/2026-10-25.md"), glor, True, agent="glorfindel")
        self.write(os.path.join(BRAIN, "current/fitness/plans/2026-10-25-retro.md"), glor, True, agent="glorfindel")
        self.write(os.path.join(BRAIN, "current/fitness/plans/x.py"), glor, False, agent="glorfindel")
        self.write(os.path.join(BRAIN, "current/fitness/2026-10-25.md"), glor, False, agent="glorfindel")
        self.write(os.path.join(BRAIN, "current/daily/x.md"), glor, False, agent="glorfindel")
        self.write(os.path.join(BRAIN, "core/health/fitness.md"), glor, False, agent="glorfindel")
        self.write(os.path.join(BRAIN, "db/fitness.db"), glor, False, agent="glorfindel")
        self.write(os.path.join(REPO, "x.md"), glor, False, agent="glorfindel")

    def test_daeron_plans_only(self):
        dae = ["daeron", "brain:current/guitar/plans"]
        self.write(os.path.join(BRAIN, "current/guitar/plans/2026-11-02.md"), dae, True, agent="daeron")
        self.write(os.path.join(BRAIN, "current/guitar/plans/2026-11-15-retro.md"), dae, True, agent="daeron")
        self.write(os.path.join(BRAIN, "current/guitar/plans/x.py"), dae, False, agent="daeron")
        self.write(os.path.join(BRAIN, "current/guitar/2026-11.md"), dae, False, agent="daeron")
        self.write(os.path.join(BRAIN, "current/fitness/plans/2026-11-02.md"), dae, False, agent="daeron")
        self.write(os.path.join(BRAIN, "current/daily/x.md"), dae, False, agent="daeron")
        self.write(os.path.join(BRAIN, "core/identity/guitar.md"), dae, False, agent="daeron")
        self.write(os.path.join(BRAIN, "db/fitness.db"), dae, False, agent="daeron")
        self.write(os.path.join(REPO, "x.md"), dae, False, agent="daeron")

    def test_rumil_learning_only(self):
        rum = ["rumil", "brain:current/learning/plans", "brainfile:current/learning/topics.md",
               "brainfile:current/learning/CLAUDE.md"]
        for ok in ("current/learning/plans/2026-11-08.md", "current/learning/plans/2026-11-08-retro.md",
                   "current/learning/topics.md", "current/learning/CLAUDE.md"):
            self.write(os.path.join(BRAIN, ok), rum, True, agent="rumil")
        for no in ("current/learning/method.md", "current/learning/plans/x.py", "current/learning/x.md",
                   "current/learning/topics.md.bak", "current/CLAUDE.md", "current/fitness/plans/2026-11-08.md",
                   "current/guitar/plans/2026-11-08.md", "current/daily/x.md", "core/identity/goals.md"):
            self.write(os.path.join(BRAIN, no), rum, False, agent="rumil")
        self.write(os.path.join(REPO, "x.md"), rum, False, agent="rumil")

    def test_cirdan_projects_and_logs(self):
        cir = ["cirdan", "brain:knowledge/projects", "brain:backlog/projects"]
        for ok in ("knowledge/projects/x.md", "knowledge/projects/x.log.md",
                   "knowledge/projects/lessons.md", "backlog/projects/x.md"):
            self.write(os.path.join(BRAIN, ok), cir, True, agent="cirdan")
        for no in ("knowledge/projects/x.py", "knowledge/finance/x.md", "knowledge/recipes/x.log.md",
                   "current/learning/topics.md", "current/daily/x.md", "core/identity/profile.md",
                   "backlog/other.md", "backlog/x.md"):
            self.write(os.path.join(BRAIN, no), cir, False, agent="cirdan")
        self.write(os.path.join(REPO, "x.md"), cir, False, agent="cirdan")

    def test_bombur_meals_and_recipes_only(self):
        bom = ["bombur", "brain:knowledge/recipes", "brain:current/meals/plans",
               "brainfile:current/meals/proby.md", "brainfile:current/meals/CLAUDE.md"]
        for ok in ("knowledge/recipes/_index.md", "knowledge/recipes/owsianka.md",
                   "knowledge/recipes/owsianka.log.md", "current/meals/plans/2026-12-07.md",
                   "current/meals/plans/2026-12-07-week.md", "current/meals/proby.md",
                   "current/meals/CLAUDE.md"):
            self.write(os.path.join(BRAIN, ok), bom, True, agent="bombur")
        for no in ("knowledge/recipes/x.py", "knowledge/recipes/photo.jpg", "knowledge/places/x.md",
                   "current/meals/x.md", "current/meals/proby.md.bak", "current/meals/proby.md/x.md",
                   "current/meals/CLAUDE.md.bak", "current/CLAUDE.md", "current/daily/x.md",
                   "current/fitness/plans/2026-12-07.md", "core/health/health.md",
                   "core/health/eating-sensory-profile.md"):
            self.write(os.path.join(BRAIN, no), bom, False, agent="bombur")
        self.write(os.path.join(REPO, "x.md"), bom, False, agent="bombur")

    def test_frodo_not_in_recipes(self):
        frodo = ["frodo", "brain:knowledge", "!brain:knowledge/personas", "!brain:knowledge/recipes"]
        self.write(os.path.join(BRAIN, "knowledge/recipes/owsianka.md"), frodo, False, agent="frodo")
        self.write(os.path.join(BRAIN, "knowledge/recipes/owsianka.log.md"), frodo, False, agent="frodo")
        self.write(os.path.join(BRAIN, "knowledge/places/x.md"), frodo, True, agent="frodo")

    def test_frodo_learning_method_only(self):
        frodo = ["frodo", "brain:current/guitar", "brainfile:current/CLAUDE.md",
                 "brainfile:current/learning/method.md"]
        self.write(os.path.join(BRAIN, "current/learning/method.md"), frodo, True, agent="frodo")
        for no in ("current/learning/topics.md", "current/learning/CLAUDE.md",
                   "current/learning/plans/2026-11-08.md", "current/learning/method.md.bak"):
            self.write(os.path.join(BRAIN, no), frodo, False, agent="frodo")

    def test_frodo_guitar_and_current_claude(self):
        frodo = ["frodo", "brain:current/daily", "brain:current/guitar",
                 "brainfile:current/CLAUDE.md", "!brain:current/guitar/plans"]
        for ok in ("current/CLAUDE.md", "current/guitar/CLAUDE.md", "current/guitar/2026-11.md",
                   "current/daily/2026-11.md"):
            self.write(os.path.join(BRAIN, ok), frodo, True, agent="frodo")
        for no in ("current/guitar/plans/2026-11-02.md", "current/guitar/x.py", "current/guitar-x/y.md",
                   "current/OTHER.md", "current/CLAUDE.md.bak", "current/CLAUDE.md/x.md",
                   "current/smeagol/x.md", "current/inbox/x.md"):
            self.write(os.path.join(BRAIN, no), frodo, False, agent="frodo")
        self.write(os.path.join(REPO, "x.md"), frodo, False, agent="frodo")

    def test_ioreth_labs_but_not_transcriptions(self):
        ior = ["ioreth", "brain:core/health/labs", "!brain:core/health/labs/reports"]
        for ok in ("core/health/labs/2026-11-26_interpretation.md", "core/health/labs/CLAUDE.md"):
            self.write(os.path.join(BRAIN, ok), ior, True, agent="ioreth")
        for no in ("core/health/labs/reports/2026-03-02_x.md", "core/health/labs/x.py", "core/health/health.md",
                   "core/health/body.md", "core/identity/profile.md", "db/labs.db", "db/CLAUDE.md",
                   "current/inbox/x.md"):
            self.write(os.path.join(BRAIN, no), ior, False, agent="ioreth")
        self.write(os.path.join(REPO, "x.md"), ior, False, agent="ioreth")

    def test_brainfile_opens_nothing_for_others(self):
        dae = ["daeron", "brain:current/guitar/plans"]
        self.write(os.path.join(BRAIN, "current/CLAUDE.md"), dae, False, agent="daeron")
        glor = ["glorfindel", "brain:current/fitness/plans"]
        self.write(os.path.join(BRAIN, "current/CLAUDE.md"), glor, False, agent="glorfindel")

    def test_finrod_personas_only(self):
        fin = ["finrod", "brain:knowledge/personas", "tmp", "!brain:knowledge/personas/CLAUDE.md"]
        for ok in ("will-larson/persona.md", "will-larson/sources.md", "will-larson/validation.md"):
            self.write(os.path.join(BRAIN, "knowledge/personas", ok), fin, True, agent="finrod")
        self.write(os.path.join(tempfile.gettempdir(), "gandalf-persona/x/notes.md"), fin, True, agent="finrod")
        for bad in ("knowledge/personas/CLAUDE.md", "knowledge/personas/will-larson/sources.json",
                    "knowledge/personas/will-larson/validation.json", "knowledge/councils/x.md",
                    "knowledge/finance/x.md", "core/profile.md", "current/daily/x.md"):
            self.write(os.path.join(BRAIN, bad), fin, False, agent="finrod")
        self.write(os.path.join(REPO, "x.md"), fin, False, agent="finrod")
        self.write(os.path.join(REPO, ".claude/agents/finrod.md"), fin, False, agent="finrod")

    def test_finrod_reads_personas_and_repo_only(self):
        spec = ["finrod", "--read", "brain:knowledge/personas", "repo",
                "tmp:gandalf-persona", "home:.local/share/gandalf/personas"]
        home = os.path.expanduser("~")
        tmp = tempfile.gettempdir()
        for tool, tin, ok in (
            ("Read", {"file_path": os.path.join(tmp, "gandalf-persona/x/text/a.txt")}, True),
            ("Grep", {"pattern": "x", "path": os.path.join(tmp, "gandalf-persona/x/drafts")}, True),
            ("Read", {"file_path": os.path.join(home, ".local/share/gandalf/personas/x/validation/r/answers.json")}, True),
            ("Glob", {"pattern": home + "/.local/share/gandalf/personas/x/**/*.json"}, True),
            ("Read", {"file_path": os.path.join(tmp, "other/x.txt")}, False),
            ("Read", {"file_path": os.path.join(home, ".ssh/id_rsa")}, False),
            ("Read", {"file_path": os.path.join(home, ".local/share/other/x")}, False),
            ("Read", {"file_path": os.path.join(home, ".local/share/gandalf/gandalf.env")}, False),
            ("Read", {"file_path": os.path.join(tmp, "gandalf-persona/../other/x")}, False),
            ("Glob", {"pattern": "../x/*.json", "path": os.path.join(tmp, "gandalf-persona")}, False),
            ("Read", {"file_path": os.path.join(BRAIN, "knowledge/personas/x/persona.md")}, True),
            ("Grep", {"pattern": "x", "path": os.path.join(BRAIN, "knowledge/personas/x")}, True),
            ("Read", {"file_path": os.path.join(REPO, ".claude/skills/persona/SKILL.md")}, True),
            ("Read", {"file_path": os.path.join(BRAIN, "core/profile.md")}, False),
            ("Grep", {"pattern": "x", "path": os.path.join(BRAIN, "current")}, False),
            ("Glob", {"pattern": BRAIN + "/**/*.md"}, False),
        ):
            code, err = run("guard.py", spec, {"agent_type": "finrod", "cwd": REPO, "tool_name": tool, "tool_input": tin})
            self.assertEqual(code, 0 if ok else 2, f"{tool} {tin}: {err}")

    def test_reads(self):
        self.read("Read", {"file_path": os.path.join(REPO, "CLAUDE.md")}, True)
        self.read("Read", {"file_path": ".claude/rules/dev.md"}, True)
        self.read("Grep", {"pattern": "aule"}, True)
        self.read("Grep", {"pattern": "/brain/", "path": ".claude"}, True)
        self.read("Glob", {"pattern": ".claude/agents/*.md"}, True)
        self.read("Glob", {"pattern": "**/*.py", "path": REPO}, True)
        self.read("Read", {"file_path": os.path.join(BRAIN, "core/profile.md")}, False)
        self.read("Read", {"file_path": "../brain/CLAUDE.md"}, False)
        self.read("Grep", {"pattern": "x", "path": BRAIN}, False)
        self.read("Grep", {"pattern": "x", "path": ".."}, False)
        self.read("Glob", {"pattern": "../brain/**/*.md"}, False)
        self.read("Glob", {"pattern": BRAIN + "/**/*.md"}, False)
        self.read("Glob", {"pattern": "*.md", "path": BRAIN}, False)


class RuleFiles(unittest.TestCase):
    """`rulefiles`: CLAUDE.md of brain/ folders, on a throwaway brain/ so that
    "exists" can be tested. The line is Frodo's, as in frodo.md."""

    FRODO = ["frodo", "brain:core", "brain:current/daily", "brain:backlog", "brain:knowledge",
             "brain:archive", "brain:current/guitar", "brainfile:current/CLAUDE.md",
             "!brain:current/guitar/plans", "!brain:knowledge/personas",
             "!brain:knowledge/recipes", "rulefiles"]

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = os.path.realpath(self.tmp.name)
        os.makedirs(os.path.join(self.project, ".claude"))
        self.brain = os.path.join(self.project, "brain")
        with open(os.path.join(self.project, ".claude", "gandalf.env"), "w") as fh:
            fh.write(f"BRAIN_PATH={self.brain}\n")
        for rel in ("knowledge/CLAUDE.md", "knowledge/recipes/CLAUDE.md", "core/CLAUDE.md",
                    "core/health/CLAUDE.md", "CLAUDE.md", "current/CLAUDE.md"):
            self.make(rel)

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, rel):
        path = os.path.join(self.brain, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write("rules\n")

    def check(self, rel, tool, allowed, tool_input=None):
        tin = {"file_path": os.path.join(self.brain, rel)}
        default = {"content": "x"} if tool == "Write" else {"old_string": "a", "new_string": "ab"}
        tin.update(tool_input or default)
        code, err = run("guard.py", self.FRODO, {
            "agent_type": "frodo", "cwd": self.project, "tool_name": tool, "tool_input": tin,
        }, env=dict(os.environ, CLAUDE_PROJECT_DIR=self.project))
        self.assertEqual(code, 0 if allowed else 2, f"{tool} {rel}: {err}")

    def test_edit_that_grows_is_allowed(self):
        for rel in ("knowledge/CLAUDE.md", "knowledge/recipes/CLAUDE.md", "current/CLAUDE.md"):
            self.check(rel, "Edit", True)
        self.check("knowledge/CLAUDE.md", "Edit", True, {"old_string": "abc", "new_string": "abc\nrow"})

    def test_new_rule_files_may_be_written(self):
        for rel in ("knowledge/projects/CLAUDE.md", "current/learning/CLAUDE.md", "current/meals/CLAUDE.md",
                    "backlog/CLAUDE.md", "conversations/CLAUDE.md", "archive/CLAUDE.md", "db/CLAUDE.md",
                    "knowledge/personas/CLAUDE.md", "current/guitar/plans/CLAUDE.md"):
            self.check(rel, "Write", True)

    def test_write_over_existing_refused(self):
        for rel in ("knowledge/CLAUDE.md", "knowledge/recipes/CLAUDE.md", "current/CLAUDE.md"):
            self.check(rel, "Write", False)

    def test_shortening_edit_refused(self):
        self.check("knowledge/CLAUDE.md", "Edit", False, {"old_string": "abc", "new_string": "ab"})
        self.check("knowledge/CLAUDE.md", "Edit", False, {"old_string": "abc", "new_string": ""})

    def test_core_and_root_refused(self):
        for rel in ("core/CLAUDE.md", "core/health/CLAUDE.md", "core/health/labs/CLAUDE.md", "CLAUDE.md"):
            self.check(rel, "Edit", False)
            self.check(rel, "Write", False)

    def test_other_files_unchanged(self):
        self.check("core/identity/profile.md", "Write", True)
        self.check("knowledge/CLAUDE.md.bak", "Write", False)
        self.check("knowledge/recipes/x.md", "Write", False)
        self.check("db/x.md", "Write", False)

    def test_other_agents_untouched(self):
        # A guard line without `rulefiles` behaves as before.
        code, err = run("guard.py", ["rumil", "brainfile:current/learning/CLAUDE.md"], {
            "agent_type": "rumil", "cwd": self.project, "tool_name": "Write",
            "tool_input": {"file_path": os.path.join(self.brain, "current/learning/CLAUDE.md"), "content": "x"},
        }, env=dict(os.environ, CLAUDE_PROJECT_DIR=self.project))
        self.assertEqual(code, 0, err)


if __name__ == "__main__":
    unittest.main()
