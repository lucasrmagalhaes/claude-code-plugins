"""privacy-scan.sh, check-frontmatter.py e examples/statusline.sh."""
import json
import shutil
import subprocess
import unittest

from tests.apoio import RAIZ, ComRepositorio

# Montado em partes para a varredura do próprio repositório não acusar o teste.
EMAIL = "pessoa" + "@" + "empresa.com.br"


class Varredura(ComRepositorio):
    def setUp(self):
        super().setUp()
        (self.repo / "scripts").mkdir()
        shutil.copy(RAIZ / "scripts" / "privacy-scan.sh", self.repo / "scripts")

    def varrer(self, *args, **extra):
        return subprocess.run(
            ["bash", "scripts/privacy-scan.sh", *args], cwd=self.repo,
            env={**self.env, **extra}, capture_output=True, text=True, timeout=60,
        )

    def test_repositorio_limpo(self):
        r = self.varrer()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_acha_em_nomes_dificeis(self):
        for nome in ("simples.md", "com espaço.md", "anotação.md", "aspas\".md", "-n.md",
                     "$(touch invadido).md", "quebra\nde linha.md"):
            with self.subTest(nome=nome):
                alvo = self.repo / nome
                alvo.write_text(EMAIL + "\n", encoding="utf-8")
                r = self.varrer()
                alvo.unlink()
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("e-mail", r.stdout)
        self.assertEqual(list(self.tmp.rglob("invadido")), [])

    def test_termo_privado(self):
        (self.repo / "nota.md").write_text("Projeto Zebra\n", encoding="utf-8")
        self.assertEqual(self.varrer(PRIVACY_SCAN_TERMS="projeto zebra").returncode, 1)

    def test_termo_privado_invalido_falha_sem_mostrar_o_termo(self):
        r = self.varrer(PRIVACY_SCAN_TERMS="segredo(")
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("segredo(", r.stdout + r.stderr)

    def test_historico(self):
        self.commit("limpo")
        (self.repo / "b.txt").write_text(EMAIL, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "entra")
        self.git("rm", "-q", "b.txt")
        self.git("commit", "-q", "-m", "sai")
        self.assertEqual(self.varrer().returncode, 0)
        r = self.varrer("--historico")
        self.assertEqual(r.returncode, 1)
        self.assertIn(EMAIL, r.stdout)

    def test_historico_com_byte_nulo_continua_sendo_lido(self):
        self.commit(EMAIL, arquivo="b.txt")
        self.git("rm", "-q", "b.txt")
        self.git("commit", "-q", "-m", "sai")
        # O git só procura o byte nulo nos primeiros 8.000 bytes: depois disso, o diff sai como texto.
        (self.repo / "c.txt").write_bytes(b"linha\n" * 2000 + b"\0\n")
        self.git("add", "c.txt")
        self.git("commit", "-q", "-m", "byte nulo")
        r = self.varrer("--historico")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn(EMAIL, r.stdout)

    def test_historico_nao_confunde_decorator_com_email(self):
        # No diff, o sinal de + antes do arroba faria a linha parecer um e-mail.
        self.commit("@modulo.nome", arquivo="b.py")
        r = self.varrer("--historico")
        self.assertEqual(r.returncode, 0, r.stdout)


@unittest.skipUnless(shutil.which("jq"), "jq não instalado")
class StatusLine(unittest.TestCase):
    def linha(self, dados):
        entrada = dados if isinstance(dados, str) else json.dumps(dados)
        r = subprocess.run(["bash", str(RAIZ / "examples" / "statusline.sh")], input=entrada,
                           capture_output=True, text=True, timeout=30)
        return r.stdout.rstrip("\n")

    def test_completa(self):
        self.assertEqual(self.linha({
            "model": {"display_name": "Modelo"},
            "context_window": {"used_percentage": 8},
            "rate_limits": {"five_hour": {"used_percentage": 23.5},
                            "seven_day": {"used_percentage": 41.2}},
            "cost": {"total_cost_usd": 1.5},
        }), "[Modelo]  ctx 8%  5h 23%  7d 41%  $1.5")

    def test_custo_arredonda_centavos(self):
        self.assertTrue(self.linha({"cost": {"total_cost_usd": 0.29}}).endswith("$0.29"))

    def test_campos_ausentes_nulos_e_entrada_vazia(self):
        vazio = "[?]  ctx -  5h -  7d -  $0"
        self.assertEqual(self.linha({}), vazio)
        self.assertEqual(self.linha({"context_window": {"used_percentage": None}}), vazio)
        self.assertEqual(self.linha(""), "")

    def test_texto_hostil_nao_executa(self):
        nome = "$(touch invadido) \"'"
        self.assertIn(nome, self.linha({"model": {"display_name": nome}}))


if __name__ == "__main__":
    unittest.main()
