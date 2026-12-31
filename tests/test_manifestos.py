"""Manifestos, frontmatter e referências entre arquivos, conforme a documentação:
https://code.claude.com/docs/en/plugins/manifest-reference
https://code.claude.com/docs/en/plugins/marketplace-reference
https://code.claude.com/docs/en/plugins/components
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import yaml

from tests.apoio import PLUGIN, RAIZ

SKILLS = sorted(PLUGIN.glob("skills/*/SKILL.md"))
COMANDOS = sorted(PLUGIN.glob("commands/*.md"))
AGENTES = sorted(PLUGIN.glob("agents/*.md"))
TEXTOS = sorted(PLUGIN.rglob("*.md"))

CAMPOS_SKILL = {
    "name", "description", "when_to_use", "argument-hint", "arguments",
    "disable-model-invocation", "user-invocable", "allowed-tools", "disallowed-tools",
    "model", "effort", "context", "agent", "background", "hooks", "paths", "shell",
    "metadata", "license", "compatibility",
}
# permissionMode, hooks, mcpServers e initialPrompt são ignorados em agent de plugin.
CAMPOS_AGENTE = {
    "name", "description", "model", "effort", "maxTurns", "autoCompactWindow", "tools",
    "disallowedTools", "skills", "memory", "background", "omitClaudeMd", "isolation",
    "color", "experimental",
}


def ler(caminho):
    return caminho.read_text(encoding="utf-8")


def frontmatter(caminho):
    return yaml.safe_load(ler(caminho).split("---\n", 2)[1])


class Manifestos(unittest.TestCase):
    def setUp(self):
        self.catalogo = json.loads(ler(RAIZ / ".claude-plugin" / "marketplace.json"))
        self.manifesto = json.loads(ler(PLUGIN / ".claude-plugin" / "plugin.json"))

    def test_entrada_e_plugin_concordam(self):
        (entrada,) = self.catalogo["plugins"]
        self.assertEqual((RAIZ / entrada["source"]).resolve(), PLUGIN)
        for campo in ("name", "version", "description", "license", "keywords", "author"):
            self.assertEqual(entrada[campo], self.manifesto[campo], campo)

    def test_check_frontmatter(self):
        r = subprocess.run([sys.executable, str(RAIZ / "scripts" / "check-frontmatter.py")],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    @unittest.skipUnless(shutil.which("claude"), "Claude Code não instalado")
    def test_claude_plugin_validate(self):
        with tempfile.TemporaryDirectory() as config:
            for alvo in (RAIZ, PLUGIN):
                r = subprocess.run(["claude", "plugin", "validate", "--strict", str(alvo)],
                                   env={**os.environ, "CLAUDE_CONFIG_DIR": config},
                                   capture_output=True, text=True, timeout=120)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class Componentes(unittest.TestCase):
    def test_campos_do_frontmatter_existem(self):
        for caminhos, campos in ((SKILLS, CAMPOS_SKILL), (AGENTES, CAMPOS_AGENTE),
                                 (COMANDOS, CAMPOS_SKILL - {"name", "paths"})):
            for caminho in caminhos:
                self.assertEqual(set(frontmatter(caminho)) - campos, set(), caminho.name)

    def test_limites_das_skills(self):
        for caminho in SKILLS:
            self.assertLessEqual(len(frontmatter(caminho)["description"]), 1536, caminho)
            self.assertLess(len(ler(caminho).splitlines()), 500, caminho)

    def test_nada_e_pre_autorizado_nem_roda_ao_carregar(self):
        for caminho in SKILLS + COMANDOS:
            self.assertNotIn("allowed-tools", frontmatter(caminho), caminho)
            self.assertNotRegex(ler(caminho), r"(?m)(^|\s)!`|^```!", str(caminho))

    def test_agente_recebe_a_skill_que_manda_seguir(self):
        for caminho in AGENTES:
            dados = frontmatter(caminho)
            citadas = set(re.findall(r"skill\s+`([a-z-]+)`", ler(caminho)))
            self.assertTrue(citadas)
            self.assertLessEqual(citadas, set(dados.get("skills", [])), caminho)
            self.assertNotIn("Skill", dados["tools"])

    def test_material_externo_e_dado(self):
        externos = [PLUGIN / "skills" / s / "SKILL.md" for s in (
            "abrir-pr", "revisar-pr", "ingerir-fonte", "manter-wiki", "checar-contradicoes",
            "notas-de-estudo")]
        for caminho in externos + AGENTES:
            self.assertRegex(ler(caminho), r"(?i)é dado", str(caminho))


class Referencias(unittest.TestCase):
    def test_links_relativos_existem(self):
        for caminho in TEXTOS + [RAIZ / "README.md", RAIZ / "README.en.md"]:
            for alvo in re.findall(r"\]\(([^)\s]+)\)", ler(caminho)):
                if not re.match(r"[a-z]+:|#", alvo):
                    self.assertTrue((caminho.parent / alvo.split("#")[0]).exists(),
                                    f"{caminho.name}: {alvo}")

    def test_arquivos_do_plugin_citados_existem(self):
        citados = [(c, a) for c in TEXTOS
                   for a in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", ler(c))]
        self.assertTrue(citados)
        for caminho, alvo in citados:
            self.assertTrue((PLUGIN / alvo).exists(), f"{caminho.name}: {alvo}")

    def test_skills_citadas_existem(self):
        nomes = {s.parent.name for s in SKILLS}
        for caminho in TEXTOS:
            for nome in re.findall(r"skill\s+`([a-z-]+)`", ler(caminho)):
                self.assertIn(nome, nomes, caminho.name)

    def test_comandos_citados_com_o_prefixo_do_plugin(self):
        for comando in COMANDOS:
            for caminho in TEXTOS:
                self.assertNotRegex(ler(caminho), rf"(?<![\w:/-])/{comando.stem}\b", str(caminho))

    def test_readmes_listam_tudo(self):
        for nome in ("README.md", "README.en.md"):
            texto = ler(RAIZ / nome)
            for skill in SKILLS:
                self.assertIn(f"| `{skill.parent.name}` |", texto)
            for agente in AGENTES:
                self.assertIn(f"| `{agente.stem}` |", texto)
            for comando in COMANDOS:
                self.assertIn(f"/lucas-skills:{comando.stem} ", texto)


if __name__ == "__main__":
    unittest.main()
