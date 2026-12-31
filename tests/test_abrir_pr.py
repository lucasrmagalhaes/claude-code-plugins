"""scripts/abrir-pr.sh: entrada normal, vazia e maliciosa."""
import re
import subprocess
import unittest

from tests.apoio import ABRIR_PR, RAIZ, ComRepositorio

HOSTIL = "corrige \"aspas\" e 'apóstrofo' $(touch invadido) `touch invadido`; touch invadido"


class AbrirPr(ComRepositorio):
    def setUp(self):
        super().setUp()
        self.descricao = self.tmp / "descrição $(touch invadido) 'x'.md"
        self.descricao.write_text("Corpo.\n", encoding="utf-8")

    def rodar(self, *args, titulo="corrige o total do carrinho", **extra):
        base = ["--descricao-arquivo", str(self.descricao)]
        if titulo is not None:
            base += ["--titulo", titulo]
        return subprocess.run(
            ["bash", str(ABRIR_PR), *base, *args], cwd=self.repo,
            env={**self.env, **extra}, capture_output=True, text=True, timeout=60,
        )

    def test_cria_a_pr(self):
        r = self.rodar("--revisor", "ana", "--rascunho")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "PR #7 criada: https://github.com/acme/loja-web/pull/7\n")
        self.assertEqual(self.chamadas("pr", "create"), [[
            "pr", "create", "--base", "main", "--head", "entrega",
            "--title", "corrige o total do carrinho", "--body-file", str(self.descricao),
            "--assignee", "@me", "--draft", "--reviewer", "ana",
        ]])

    def test_simular_nao_cria(self):
        r = self.rodar("--simular")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("gh pr create", r.stdout)
        self.assertEqual(self.chamadas("pr", "create"), [])

    def test_exemplo_do_readme_e_a_saida_real(self):
        self.descricao = "descricao.md"
        (self.repo / "descricao.md").write_text("Corpo.\n", encoding="utf-8")
        r = self.rodar("--simular")
        obtido = re.sub(r"(?m)^[0-9a-f]{7,} ", "<commit> ", r.stderr + r.stdout)
        for nome in ("README.md", "README.en.md"):
            self.assertIn(obtido.strip(), (RAIZ / nome).read_text(encoding="utf-8"), nome)

    def test_entrada_vazia(self):
        for args, titulo in (([], None), ([], ""), (["--destino", ""], "t"), (["--origem"], "t")):
            with self.subTest(args=args, titulo=titulo):
                r = self.rodar(*args, titulo=titulo)
                self.assertEqual(r.returncode, 2)
                self.assertIn("Erro:", r.stderr)
        self.assertEqual(self.chamadas("pr", "create"), [])

    def test_titulo_e_caminho_hostis_chegam_como_texto(self):
        r = self.rodar(titulo=HOSTIL)
        self.assertEqual(r.returncode, 0, r.stderr)
        criada = self.chamadas("pr", "create")[0]
        self.assertEqual(criada[criada.index("--title") + 1], HOSTIL)
        self.assertEqual(criada[criada.index("--body-file") + 1], str(self.descricao))
        self.assertEqual(list(self.tmp.rglob("invadido")), [])

    def test_comando_simulado_pode_ser_colado_no_shell(self):
        colado = self.bash(self.rodar("--simular", titulo=HOSTIL).stdout)
        self.assertEqual(colado.returncode, 0, colado.stderr)
        criada = self.chamadas("pr", "create")[0]
        self.assertEqual(criada[criada.index("--title") + 1], HOSTIL)
        self.assertEqual(list(self.tmp.rglob("invadido")), [])

    def test_titulo_lido_de_arquivo(self):
        titulo = self.tmp / "titulo.txt"
        titulo.write_text(HOSTIL + "\n", encoding="utf-8")
        r = self.rodar("--titulo-arquivo", str(titulo), titulo=None)
        self.assertEqual(r.returncode, 0, r.stderr)
        criada = self.chamadas("pr", "create")[0]
        self.assertEqual(criada[criada.index("--title") + 1], HOSTIL)

    def test_destino_com_refspec_nao_sobrescreve_branch_local(self):
        self.git("checkout", "-q", "-b", "trabalho")
        antes = self.commit("commit que só existe aqui")
        self.git("checkout", "-q", "entrega")
        r = self.rodar("--destino", "+main:refs/heads/trabalho")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.git("rev-parse", "trabalho"), antes)

    def test_branch_com_nome_hostil(self):
        nome = "x$(touch${IFS}invadido)'\";y"
        self.git("checkout", "-q", "-b", nome)
        self.git("push", "-q", "origin", f"HEAD:refs/heads/{nome}")
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        criada = self.chamadas("pr", "create")[0]
        self.assertEqual(criada[criada.index("--head") + 1], nome)
        self.assertEqual(list(self.tmp.rglob("invadido")), [])

    def test_head_destacado_e_explicado(self):
        self.git("checkout", "-q", "--detach")
        r = self.rodar()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--origem", r.stderr)

    def test_branch_nao_publicada(self):
        self.git("checkout", "-q", "-b", "nova")
        # `outra/nova` termina igual e não pode contar como publicada.
        self.git("push", "-q", "origin", "HEAD:refs/heads/outra/nova")
        r = self.rodar()
        self.assertEqual(r.returncode, 1)
        self.assertIn("não existe na origin", r.stderr)

    def test_origin_fora_do_ar_nao_vira_branch_inexistente(self):
        self.git("remote", "set-url", "origin", str(self.tmp / "sumiu.git"))
        r = self.rodar()
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("não existe na origin", r.stderr)

    def test_pr_ja_aberta(self):
        r = self.rodar(GH_PR_ABERTA="#5 https://github.com/acme/loja-web/pull/5")
        self.assertEqual(r.returncode, 1)
        self.assertIn("#5", r.stderr)
        self.assertEqual(self.chamadas("pr", "create"), [])

    def test_sem_login(self):
        r = self.rodar(GH_AUTH="1")
        self.assertEqual(r.returncode, 1)
        self.assertIn("gh auth login", r.stderr)

    def test_avisa_de_branch_empilhada(self):
        self.commit("ABC-1 uma coisa")
        self.commit("ABC-2 outra coisa")
        self.git("push", "-q", "origin", "entrega")
        self.assertIn("ABC-1 ABC-2", self.rodar("--simular").stderr)


if __name__ == "__main__":
    unittest.main()
