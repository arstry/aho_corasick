import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from main import CommandLineApp


def run(*argv):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        code = CommandLineApp().run(list(argv))
    return code, output.getvalue()


class CommandLineTest(unittest.TestCase):
    def test_example_shows_all_phases(self):
        code, output = run("exemplo")
        self.assertEqual(code, 0)
        for section in (
            "1) Inserção dos padrões na trie",
            "2) Matriz goto em numpy",
            "3) Ligações de falha e de saída",
            "4) Autômato final",
            "5) Busca passo a passo",
            "6) Ocorrências",
        ):
            self.assertIn(section, output)
        self.assertIn("output += hers", output)
        self.assertIn("g(1, e) = 2", output)

    def test_default_command_is_example(self):
        self.assertEqual(run()[1], run("exemplo")[1])

    def test_search_with_text_and_file(self):
        code, output = run("buscar", "--padroes", "he", "she", "--texto", "ushe")
        self.assertEqual(code, 0)
        self.assertIn("Total de ocorrências (z): 2", output)

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "texto.txt"
            path.write_text("hehe", encoding="utf-8")
            _, output = run("buscar", "--padroes", "he", "--arquivo", str(path))
        self.assertIn("Total de ocorrências (z): 2", output)

    def test_search_requires_text(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            run("buscar", "--padroes", "he")


if __name__ == "__main__":
    unittest.main()
