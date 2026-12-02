import os  
import re  

PADROES_PRONTOS = {
    "1": ("Telefone", r"\(?\d{2}\)?\s?9?\d{4}-\d{4}"),
    "2": ("E-mail", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    "3": ("Data (dd/mm/aaaa)", r"\d{2}/\d{2}/\d{4}"),
    "4": ("Sequência numérica", r"\d+"),
}

def ler_arquivo(caminho):
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            linhas = arquivo.read().splitlines()
    except FileNotFoundError:
        print(f"Erro: o arquivo '{caminho}' não foi encontrado.")
        return None
    except PermissionError:
        print(f"Erro: sem permissão para ler o arquivo '{caminho}'.")
        return None
    except UnicodeDecodeError:
        print(f"Erro: '{caminho}' não pôde ser lido como texto UTF-8.")
        return None
    except OSError as erro:
        print(f"Erro ao ler '{caminho}': {erro}")
        return None

    if len(linhas) == 0:
        print(f"Aviso: o arquivo '{caminho}' está vazio.")
        return None

    return linhas

def buscar_termo(linhas, termo, ignorar_maiusculas):
   
    resultados = []
    if ignorar_maiusculas:
        termo_comparacao = termo.lower()
    else:
        termo_comparacao = termo

    for numero, linha in enumerate(linhas, start=1):
        if ignorar_maiusculas:
            linha_comparacao = linha.lower()
        else:
            linha_comparacao = linha

        quantidade = linha_comparacao.count(termo_comparacao)

        if quantidade > 0:
            resultados.append((numero, linha, quantidade, []))

    return resultados

def buscar_varios_termos(linhas, termos, ignorar_maiusculas): 
    resultados_por_termo = {}
    for termo in termos:
        resultados_por_termo[termo] = buscar_termo(linhas, termo, ignorar_maiusculas)
    return resultados_por_termo 

def buscar_regex(linhas, padrao, ignorar_maiusculas):
    if ignorar_maiusculas:
        opcoes = re.IGNORECASE
    else:
        opcoes = 0

    try:
        regex = re.compile(padrao, opcoes)
    except re.error as erro:
        print(f"Erro: expressão regular inválida ({erro}).")
        return None

    resultados = []
    for numero, linha in enumerate(linhas, start=1):
        trechos = []
        for casamento in regex.finditer(linha):
            texto = casamento.group()
            if texto != "":
                trechos.append(texto)

        if len(trechos) > 0:
            resultados.append((numero, linha, len(trechos), trechos))

    return resultados

def contar_totais(resultados):
    total_linhas = len(resultados)
    total_ocorrencias = 0
    for resultado in resultados:
        total_ocorrencias += resultado[2]  
    return total_linhas, total_ocorrencias

def formatar_resultados(nome_arquivo, descricao, resultados):
    linhas_texto = []
    linhas_texto.append(f"Arquivo: {nome_arquivo}")
    linhas_texto.append(f"Busca: {descricao}")
    linhas_texto.append("")

    if len(resultados) == 0:
        linhas_texto.append("Nenhuma ocorrência encontrada.")
    else:
        for numero, linha, _, trechos in resultados:
            linhas_texto.append(f"Linha {numero}: {linha}")
            if len(trechos) > 0:
                linhas_texto.append(f"   Trechos: {', '.join(trechos)}")

        total_linhas, total_ocorrencias = contar_totais(resultados)
        linhas_texto.append("")
        linhas_texto.append(f"Linhas encontradas: {total_linhas}")
        linhas_texto.append(f"Total de ocorrências: {total_ocorrencias}")

    return "\n".join(linhas_texto)

def exibir_resultados(texto):
    print()
    print(texto)


def salvar_resultados(caminho, texto):
    if os.path.exists(caminho):
        if not perguntar_sim_nao(f"'{caminho}' já existe. Sobrescrever?"):
            print("Salvamento cancelado.")
            return False

    try:
        with open(caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write(texto + "\n")
    except PermissionError:
        print(f"Erro: sem permissão para gravar em '{caminho}'.")
        return False
    except OSError as erro:
        print(f"Erro ao gravar '{caminho}': {erro}")
        return False

    print(f"Resultado salvo em '{caminho}'.")
    return True 

def exibir_menu():
    print()
    print("=== MINI GREP ===")
    print("[1] Carregar arquivo")
    print("[2] Buscar palavra ou expressão")
    print("[3] Buscar várias palavras")
    print("[4] Buscar com expressão regular (telefone, e-mail, data, números)")
    print("[0] Sair")


def perguntar_sim_nao(pergunta):
    while True:
        resposta = input(f"{pergunta} (s/n): ").strip().lower()
        if resposta == "s":
            return True
        if resposta == "n":
            return False
        print("Resposta inválida. Digite 's' para sim ou 'n' para não.")


def carregar_arquivo():
    caminho = input("Nome do arquivo de texto: ").strip()
    if caminho == "":
        print("Erro: você não digitou nenhum nome de arquivo.")
        return None, None

    linhas = ler_arquivo(caminho)
    if linhas is None:
        return None, None

    print(f"Arquivo '{caminho}' carregado: {len(linhas)} linha(s).")
    return caminho, linhas


def escolher_padrao():
    print()
    print("Escolha o que procurar:")
    for chave, (descricao, _) in PADROES_PRONTOS.items():
        print(f"[{chave}] {descricao}")
    print("[5] Digitar minha própria expressão regular")

    opcao = input("Opção: ").strip()

    if opcao in PADROES_PRONTOS:
        return PADROES_PRONTOS[opcao]

    if opcao == "5":
        padrao = input("Digite a expressão regular: ")
        if padrao.strip() == "":
            print("Erro: a expressão não pode ser vazia.")
            return None
        return "Expressão personalizada", padrao

    print("Opção inválida.")
    return None


def oferecer_salvamento(texto):
    if not perguntar_sim_nao("Salvar este resultado em arquivo?"):
        return

    caminho = input("Nome do arquivo de saída (Enter para 'resultado.txt'): ").strip()
    if caminho == "":
        caminho = "resultado.txt"
    salvar_resultados(caminho, texto) 

def executar_busca_simples(nome_arquivo, linhas):
    termo = input("Palavra ou expressão a buscar: ")
    if termo.strip() == "":
        print("Erro: o termo de busca não pode ser vazio.")
        return

    ignorar = perguntar_sim_nao("Ignorar diferença entre maiúsculas e minúsculas?")
    resultados = buscar_termo(linhas, termo, ignorar)

    descricao = f"'{termo}'"
    if ignorar:
        descricao += " (ignorando maiúsculas)"

    texto = formatar_resultados(nome_arquivo, descricao, resultados)
    exibir_resultados(texto)
    oferecer_salvamento(texto)

def executar_busca_varios(nome_arquivo, linhas):
    entrada = input("Palavras separadas por vírgula: ")
    ignorar = perguntar_sim_nao("Ignorar diferença entre maiúsculas e minúsculas?")
    termos = []
    termos_vistos = []
    for parte in entrada.split(","):
        parte = parte.strip()
        chave = parte.lower() if ignorar else parte
        if parte != "" and chave not in termos_vistos:
            termos.append(parte)
            termos_vistos.append(chave)

    if len(termos) == 0:
        print("Erro: informe pelo menos uma palavra.")
        return

    resultados_por_termo = buscar_varios_termos(linhas, termos, ignorar)

    partes = []
    for termo, resultados in resultados_por_termo.items():
        descricao = f"'{termo}'"
        if ignorar:
            descricao += " (ignorando maiúsculas)"
        partes.append(formatar_resultados(nome_arquivo, descricao, resultados))

    separador = "\n\n" + "-" * 40 + "\n\n"
    texto = separador.join(partes)
    exibir_resultados(texto)
    oferecer_salvamento(texto)


def executar_busca_regex(nome_arquivo, linhas):
    escolha = escolher_padrao()
    if escolha is None:
        return
    descricao_padrao, padrao = escolha

    ignorar = perguntar_sim_nao("Ignorar diferença entre maiúsculas e minúsculas?")
    resultados = buscar_regex(linhas, padrao, ignorar)
    if resultados is None: 
        return

    descricao = f"{descricao_padrao}  [regex: {padrao}]"
    texto = formatar_resultados(nome_arquivo, descricao, resultados)
    exibir_resultados(texto)
    oferecer_salvamento(texto)

def main():
    nome_arquivo = None
    linhas = None

    while True:
        exibir_menu()
        opcao = input("Opção: ").strip()

        if opcao == "1":
            nome_arquivo, linhas = carregar_arquivo()
        elif opcao in ("2", "3", "4"):
            if linhas is None:
                print("Carregue um arquivo primeiro (opção 1).")
            elif opcao == "2":
                executar_busca_simples(nome_arquivo, linhas)
            elif opcao == "3":
                executar_busca_varios(nome_arquivo, linhas)
            else:
                executar_busca_regex(nome_arquivo, linhas)
        elif opcao == "0":
            print("Encerrando o programa. Até logo!")
            break
        else:
            print("Opção inválida. Escolha 1, 2, 3, 4 ou 0.")

if __name__ == "__main__":
    main()