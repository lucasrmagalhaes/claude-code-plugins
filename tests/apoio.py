"""Apoio dos testes: repositório git local e um gh simulado. Sem rede e sem IA."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PLUGIN = RAIZ / "plugins" / "lucas-skills"
ABRIR_PR = PLUGIN / "skills" / "abrir-pr" / "scripts" / "abrir-pr.sh"

GH_SIMULADO = r"""#!/usr/bin/env bash
printf '%s\0' "$@" $'\n' >> "$GH_LOG"
case "$1 $2" in
    "auth status") exit "${GH_AUTH:-0}" ;;
    "repo view") echo main ;;
    "pr list") printf '%s' "${GH_PR_ABERTA:-}" ;;
    "pr create") echo "https://github.com/acme/loja-web/pull/7" ;;
    "pr view")
        case "$*" in
            *baseRefName*) echo "${GH_DESTINO-main}" ;;
            *) echo "${GH_HEAD:-}" ;;
        esac ;;
    "api "*)
        case "$*" in
            *"/files"*) printf '%s\n' "${GH_ARQUIVOS:-}" ;;
            *"/branches/"*) echo "${GH_BASE:-}" ;;
        esac ;;
esac
"""


class ComRepositorio(unittest.TestCase):
    """Cria origin local, um clone na branch `entrega` e o gh simulado no PATH."""

    def setUp(self):
        pasta = tempfile.TemporaryDirectory(prefix="plugins teste ")
        self.addCleanup(pasta.cleanup)
        self.tmp = Path(pasta.name)
        (self.tmp / "bin").mkdir()
        gh = self.tmp / "bin" / "gh"
        gh.write_text(GH_SIMULADO, encoding="utf-8")
        gh.chmod(0o755)
        self.log = self.tmp / "gh.log"
        email = "teste" + "@" + "users.noreply.github.com"  # a varredura aceita
        self.env = {
            "PATH": f"{self.tmp / 'bin'}{os.pathsep}{os.environ['PATH']}",
            "HOME": str(self.tmp),
            "TMPDIR": str(self.tmp),
            "LC_ALL": "C.UTF-8",
            "GH_LOG": str(self.log),
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_AUTHOR_NAME": "Teste",
            "GIT_AUTHOR_EMAIL": email,
            "GIT_COMMITTER_NAME": "Teste",
            "GIT_COMMITTER_EMAIL": email,
        }
        self.origin = self.tmp / "origin.git"
        self.repo = self.tmp / "repo"
        self.git("init", "-q", "--bare", "-b", "main", str(self.origin), cwd=self.tmp)
        self.git("clone", "-q", str(self.origin), str(self.repo), cwd=self.tmp)
        self.git("checkout", "-q", "-B", "main")
        self.commit("base")
        self.git("push", "-q", "origin", "main")
        self.git("checkout", "-q", "-b", "entrega")
        self.commit("corrige o total do carrinho")
        self.git("push", "-q", "origin", "entrega")

    def git(self, *args, cwd=None):
        return subprocess.run(
            ["git", *args], cwd=cwd or self.repo, env=self.env, check=True,
            capture_output=True, text=True,
        ).stdout.strip()

    def commit(self, mensagem, arquivo="a.txt"):
        with (self.repo / arquivo).open("a", encoding="utf-8") as f:
            f.write(mensagem + "\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", mensagem)
        return self.git("rev-parse", "HEAD")

    def bash(self, codigo, **extra):
        return subprocess.run(
            ["bash", "-c", codigo], cwd=self.repo, env={**self.env, **extra},
            capture_output=True, text=True, timeout=60,
        )

    def chamadas(self, *inicio):
        """Chamadas feitas ao gh simulado que começam com `inicio`."""
        if not self.log.exists():
            return []
        brutas = self.log.read_text(encoding="utf-8").split("\0\n\0")
        todas = [c.split("\0") for c in brutas if c]
        return [c for c in todas if c[: len(inicio)] == list(inicio)]
