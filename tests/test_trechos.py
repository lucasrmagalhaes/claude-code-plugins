"""Executa os comandos escritos nas skills, com nomes maliciosos e o gh simulado."""
import re
import unittest

from tests.apoio import PLUGIN, ComRepositorio

HOSTIL = "a 'b' \"c\" $(touch invadido) `touch invadido`; touch invadido; #.txt"


def skill(nome):
    return (PLUGIN / "skills" / nome / "SKILL.md").read_text(encoding="utf-8")


def trecho(texto, contem):
    """Bloco bash (ou código inline) da skill que contém `contem`."""
    blocos = re.findall(r"```bash\n(.*?)```", re.sub(r"(?m)^ {3}", "", texto), re.S)
    achados = [b for b in blocos if contem in b] or [
        c for c in re.findall(r"`([^`\n]+)`", texto) if contem in c]
    if not achados:
        raise AssertionError(f"trecho com {contem!r} não encontrado")
    return achados[0]


class Trechos(ComRepositorio):
    def sem_invasao(self):
        self.assertEqual(list(self.tmp.rglob("invadido")), [])

    def test_comentario_inline_em_arquivo_com_nome_hostil(self):
        corpo = self.tmp / "corpo.md"
        corpo.write_text("texto", encoding="utf-8")
        codigo = trecho(skill("revisar-pr"), '/comments" -f commit_id')
        for marca, valor in (
            ("<n>", "2"), ("<SHA>", "abc"), ("<linha do lado novo>", "3"),
            ("<arquivo com o texto>", "corpo.md"), ("path=<arquivo>", f"path={HOSTIL}"),
        ):
            codigo = codigo.replace(marca, valor)
        self.bash(codigo, R="acme/loja-web", N="123", GH_ARQUIVOS=f"primeiro.txt\n{HOSTIL}")
        self.sem_invasao()
        enviado = self.chamadas("api", "-X", "POST")
        self.assertEqual(len(enviado), 1)
        self.assertIn(f"path={HOSTIL}", enviado[0])

    def test_titulo_da_pr_vindo_de_commit_hostil(self):
        titulo = self.tmp / "titulo.txt"
        titulo.write_text(HOSTIL + "\n", encoding="utf-8")
        codigo = trecho(skill("abrir-pr"), "gh pr create --base")
        for marca, valor in (
            ("<destino>", "main"), ("<branch>", "entrega"), ("<título>", HOSTIL),
            ("<arquivo do título>", str(titulo)), ("<arquivo>", "corpo.md"),
        ):
            codigo = codigo.replace(marca, valor)
        self.bash(codigo)
        self.sem_invasao()
        criada = self.chamadas("pr", "create")[0]
        self.assertEqual(criada[criada.index("--title") + 1], HOSTIL)
        self.assertEqual(criada[criada.index("--head") + 1], "entrega")

    def test_sugestao_de_revisor_com_arquivo_hostil(self):
        self.commit("arquivo estranho", arquivo=HOSTIL)
        codigo = trecho(skill("abrir-pr"), "log --format='%an'")
        codigo = codigo.replace("<arquivos>", HOSTIL).replace("<destino>", "main")
        r = self.bash(codigo)
        self.sem_invasao()
        self.assertRegex(r.stdout, r"^\s*3 Teste\n$")

    def test_busca_de_titulo_hostil_no_historico(self):
        self.commit(f"notas de {HOSTIL}")
        titulo = self.tmp / "titulo.txt"
        titulo.write_text(HOSTIL + "\n", encoding="utf-8")
        codigo = trecho(skill("notas-de-estudo"), "git log --all --oneline")
        codigo = codigo.replace("<título>", HOSTIL).replace("<arquivo do título>", str(titulo))
        r = self.bash(codigo)
        self.sem_invasao()
        self.assertEqual(len(r.stdout.splitlines()), 1, r.stderr)

    def revisar(self, numero_do_head):
        self.git("push", "-q", "-f", "origin", f"{numero_do_head}:refs/pull/123/head")
        codigo = trecho(skill("revisar-pr"), "clone -q").replace("<destino>", "main")
        return self.bash(
            codigo + '\necho "HEAD=$(git -C "$C" rev-parse HEAD)"; echo "PASTA=$C"',
            GIT_CONFIG_COUNT="1",
            GIT_CONFIG_KEY_0=f"url.file://{self.origin}.insteadOf",
            GIT_CONFIG_VALUE_0="https://github.com/acme/loja-web.git",
        )

    def test_segundo_review_no_mesmo_dia_ve_o_head_novo(self):
        primeiro = self.git("rev-parse", "entrega")
        self.assertIn(f"HEAD={primeiro}", self.revisar(primeiro).stdout)
        self.git("checkout", "-q", "main")
        self.git("checkout", "-q", "-b", "refeita")
        segundo = self.commit("entrega reescrita")
        self.assertIn(f"HEAD={segundo}", self.revisar(segundo).stdout)

    def aprovar(self, base, head):
        codigo = trecho(skill("revisar-pr"), "event=APPROVE")
        codigo = codigo.replace("<SHA de 40 do destino testado>", "b" * 40)
        codigo = codigo.replace("<SHA de 40 revisado>", "a" * 40)
        self.bash(codigo, GH_BASE=base, GH_HEAD=head)
        return self.chamadas("api", "-X", "POST")

    def test_trava_barra_quando_o_head_ou_o_destino_mudou(self):
        self.assertEqual(self.aprovar("b" * 40, "c" * 40), [])
        self.assertEqual(self.aprovar("c" * 40, "a" * 40), [])
        self.assertEqual(self.aprovar("", ""), [])

    def test_trava_libera_o_commit_revisado(self):
        self.assertEqual(len(self.aprovar("b" * 40, "a" * 40)), 1)


if __name__ == "__main__":
    unittest.main()
