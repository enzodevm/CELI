import re
import sys
import os

class CeliEngine:
    def __init__(self):
        self.regras = {}
        self.language_name = ""
        self.file_extension = ""

    def carregar_definicoes(self, caminho_celi):
        padrao_def = re.compile(r'define\s+"(\w+)\((.*?)\)"\s*=\s*"(.*)"')
        with open(caminho_celi, 'r', encoding='utf-8') as f:
            for linha in f:
                linha = linha.strip()
                if not linha or linha.startswith("#"):
                    continue
                if linha.startswith("language:"):
                    self.language_name = linha.split(":", 1)[1].strip()
                elif linha.startswith("extension:"):
                    self.file_extension = linha.split(":", 1)[1].strip()
                else:
                    m = padrao_def.match(linha)
                    if not m:
                        print(f"Linha inválida: {linha}")
                        continue
                    comando, args_str, template = m.groups()
                    args = [a.strip() for a in args_str.split(",")] if args_str else []
                    self.regras[comando] = (args, template)

    def interpretar_linha(self, linha):
        linha = linha.strip()
        if not linha:
            return ""

        for comando, (args, template) in self.regras.items():
            if linha.startswith(comando):
                resto = linha[len(comando):].strip()
                if resto.startswith("(") and resto.endswith(")"):
                    arg_vals = [a.strip() for a in resto[1:-1].split(",")]
                else:
                    arg_vals = [a.strip() for a in resto.split(",")]
                if len(arg_vals) != len(args):
                    raise ValueError(f"Erro: argumentos inválidos para '{comando}'")
                d = dict(zip(args, arg_vals))
                codigo_python = template
                for k, v in d.items():
                    codigo_python = codigo_python.replace(k, v)
                return codigo_python
        return linha

    def interpretar(self, codigo_fonte):
        return "\n".join(self.interpretar_linha(l) for l in codigo_fonte.strip().split("\n"))

    def executar(self, codigo_fonte):
        exec(self.interpretar(codigo_fonte), globals())

    def exportar_interpretador(self, caminho_arquivo="interpretador_celi.py"):
        with open(caminho_arquivo, "w", encoding="utf-8") as f:
            f.write("# Interpretador gerado automaticamente pela CELI\n")
            f.write("import sys\n\n")
            f.write("def interpretar(codigo):\n")
            f.write(f"    regras = {repr(self.regras)}\n")
            f.write("    def interpretar_linha(linha):\n")
            f.write("        linha = linha.strip()\n")
            f.write("        if not linha:\n")
            f.write("            return \"\"\n")
            f.write("        for comando, (args, template) in regras.items():\n")
            f.write("            if linha.startswith(comando):\n")
            f.write("                resto = linha[len(comando):].strip()\n")
            f.write("                if resto.startswith(\"(\") and resto.endswith(\")\"):\n")
            f.write("                    arg_vals = [a.strip() for a in resto[1:-1].split(\",\")]\n")
            f.write("                else:\n")
            f.write("                    arg_vals = [a.strip() for a in resto.split(\",\")]\n")
            f.write("                d = dict(zip(args, arg_vals))\n")
            f.write("                codigo_python = template\n")
            f.write("                for k, v in d.items():\n")
            f.write("                    codigo_python = codigo_python.replace(k, v)\n")
            f.write("                return codigo_python\n")
            f.write("        return linha\n\n")
            f.write("    codigo_python = \"\\n\".join(interpretar_linha(l) for l in codigo.strip().split(\"\\n\"))\n")
            f.write("    exec(codigo_python, globals())\n\n")
            f.write("if __name__ == \"__main__\":\n")
            f.write("    if len(sys.argv) < 2:\n")
            f.write("        print(\"Uso: python interpretador.py arquivo\")\n")
            f.write("        sys.exit(1)\n")
            f.write("    with open(sys.argv[1], 'r', encoding='utf-8') as f:\n")
            f.write("        interpretar(f.read())\n")
        print(f"Interpretador exportado como {caminho_arquivo}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python celi_engine.py linguagem.celi [arquivo] [--export nome.py]")
        sys.exit(1)

    caminho_def = sys.argv[1]
    engine = CeliEngine()
    engine.carregar_definicoes(caminho_def)

    if len(sys.argv) >= 4 and sys.argv[2] == "--export":
        engine.exportar_interpretador(sys.argv[3])
        sys.exit(0)

    if len(sys.argv) < 3:
        print("Arquivo de código não fornecido.")
        sys.exit(1)

    caminho_codigo = sys.argv[2]
    _, ext = os.path.splitext(caminho_codigo)

    if ext != engine.file_extension:
        print(f"❌ Extensão inválida! Esperado: {engine.file_extension}, encontrado: {ext}")
        sys.exit(1)

    print(f"--- [{engine.language_name}] Executando {caminho_codigo} ---")
    with open(caminho_codigo, 'r', encoding='utf-8') as f:
        engine.executar(f.read())
