
import json
import os
import calendar
from datetime import date

ARQUIVO = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "dados_financeiros.json"
)

CATEGORIAS = {
    "1": "Contas",
    "2": "Compras",
    "3": "Alimentação",
    "4": "Transporte"
}

entradas = []
despesas = []
investimentos = []
meses_fechados = []


# CARREGAR DADOS SALVOS
if os.path.exists(ARQUIVO):
    try:
        with open(ARQUIVO, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        entradas = dados.get("entradas", [])
        despesas = dados.get("despesas", [])
        investimentos = dados.get("investimentos", [])
        meses_fechados = dados.get("meses_fechados", [])

    except (json.JSONDecodeError, OSError):
        print("Não foi possível carregar os dados salvos.")


# SALVAR DADOS
def salvar_dados():
    dados = {
        "entradas": entradas,
        "despesas": despesas,
        "investimentos": investimentos,
        "meses_fechados": meses_fechados
    }

    arquivo_temporario = ARQUIVO + ".tmp"

    with open(arquivo_temporario, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=4, ensure_ascii=False)

    os.replace(arquivo_temporario, ARQUIVO)


# OBTER VALOR
def obter_valor(item):
    if isinstance(item, dict):
        return float(item.get("valor", 0))
    return float(item)


# OBTER DATA
def obter_data(item):
    if isinstance(item, dict):
        return item.get("data", "")
    return ""


# FORMATAR DINHEIRO
def dinheiro(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


# VERIFICAR MÊS FECHADO
def mes_esta_fechado(mes):
    return mes in meses_fechados


# PEDIR VALOR
def pedir_valor(mensagem):
    while True:
        try:
            valor = float(input(mensagem).replace(",", "."))

            if valor <= 0:
                print("Digite um valor maior que zero.")
                continue

            return round(valor, 2)

        except ValueError:
            print("Valor inválido. Tente novamente.")


# REGISTRAR GANHO
def adicionar_ganho():
    mes_atual = date.today().strftime("%Y-%m")

    if mes_esta_fechado(mes_atual):
        print("\nEste mês já foi fechado.")
        return

    print("\n===== REGISTRAR GANHO =====")

    descricao = input("De onde veio o dinheiro? ").strip()

    if not descricao:
        print("Informe a origem do dinheiro.")
        return

    valor = pedir_valor("Quanto recebeu? R$ ")

    entradas.append({
        "descricao": descricao,
        "valor": valor,
        "data": str(date.today())
    })

    salvar_dados()
    print("\nGanho registrado com sucesso!")


# REGISTRAR GASTO
def adicionar_gasto():
    mes_atual = date.today().strftime("%Y-%m")

    if mes_esta_fechado(mes_atual):
        print("\nEste mês já foi fechado.")
        return

    print("\n===== REGISTRAR GASTO =====")

    valor = pedir_valor("Quanto gastou? R$ ")

    print("\nEscolha a categoria:")

    for numero, categoria in CATEGORIAS.items():
        print(numero, "-", categoria)

    while True:
        categoria_opcao = input("Categoria: ").strip()

        if categoria_opcao in CATEGORIAS:
            break

        print("Opção inválida. Escolha de 1 a 4.")

    despesas.append({
        "valor": valor,
        "categoria": CATEGORIAS[categoria_opcao],
        "data": str(date.today())
    })

    salvar_dados()
    print("\nGasto registrado com sucesso!")


# HISTÓRICO DE GANHOS
def historico_ganhos():
    print("\n===== HISTÓRICO DE GANHOS =====")

    if not entradas:
        print("Nenhum ganho registrado.")
        return

    for item in entradas:
        if isinstance(item, dict):
            print("\nDescrição:", item.get("descricao", "Ganho"))
            print("Data:", obter_data(item) or "Sem data")
        else:
            print("\nRegistro antigo, sem data")

        print("Valor:", dinheiro(obter_valor(item)))
        print("----------------------")


# HISTÓRICO DE GASTOS
def historico_gastos():
    print("\n===== HISTÓRICO DE GASTOS =====")

    if not despesas:
        print("Nenhum gasto registrado.")
        return

    for item in despesas:
        if isinstance(item, dict):
            print("\nCategoria:", item.get("categoria", "Sem categoria"))
            print("Data:", obter_data(item) or "Sem data")
        else:
            print("\nRegistro antigo, sem data e categoria")

        print("Valor:", dinheiro(obter_valor(item)))
        print("----------------------")


# FILTRAR POR MÊS
def filtrar_por_mes(lista, mes):
    return [
        item for item in lista
        if obter_data(item) and obter_data(item)[:7] == mes
    ]


# FECHAR MÊS E INVESTIR A SOBRA
def fechar_mes_automaticamente(mes):

    if mes_esta_fechado(mes):
        return

    ganhos_mes = filtrar_por_mes(entradas, mes)
    gastos_mes = filtrar_por_mes(despesas, mes)
    investimentos_mes = filtrar_por_mes(investimentos, mes)

    total_ganhos = sum(
        obter_valor(item) for item in ganhos_mes
    )

    total_gastos = sum(
        obter_valor(item) for item in gastos_mes
    )

    # Investimentos feitos anteriormente
    total_investido_manual = sum(
        obter_valor(item)
        for item in investimentos_mes
        if not isinstance(item, dict)
        or not item.get("automatico", False)
    )

    # Calcular sobra sem descontar investimentos automáticos antigos
    sobra = round(
        total_ganhos - total_gastos - total_investido_manual,
        2
    )

    # Verificar se já existe investimento automático
    ja_investiu = any(
        isinstance(item, dict)
        and item.get("automatico", False)
        for item in investimentos_mes
    )

    print("\n===== FECHAMENTO AUTOMÁTICO =====")
    print("Mês:", mes)
    print("Total de ganhos:", dinheiro(total_ganhos))
    print("Total de gastos:", dinheiro(total_gastos))

    if sobra > 0 and not ja_investiu:

        ultimo_dia = calendar.monthrange(
            int(mes[:4]), int(mes[5:7])
        )[1]

        investimentos.append({
            "valor": sobra,
            "data": f"{mes}-{ultimo_dia:02d}",
            "automatico": True,
            "mes_referencia": mes
        })

        print("Sobra do mês:", dinheiro(sobra))
        print("Registrada automaticamente em Investido no banco!")

    elif ja_investiu:
        print("Investimento automático já registrado.")

    else:
        print("Não houve sobra positiva para investir.")

    meses_fechados.append(mes)

    salvar_dados()

    print("Mês fechado com sucesso!")


# IDENTIFICAR MESES COM REGISTROS
def obter_meses_com_registros():
    meses = set()

    for lista in [entradas, despesas, investimentos]:
        for item in lista:
            data_registro = obter_data(item)

            if len(data_registro) >= 7:
                meses.add(data_registro[:7])

    return meses


# FECHAR MESES ANTERIORES AUTOMATICAMENTE
def verificar_fechamentos_automaticos():

    mes_atual = date.today().strftime("%Y-%m")

    meses = obter_meses_com_registros()

    meses_pendentes = sorted(
        mes for mes in meses
        if mes < mes_atual and not mes_esta_fechado(mes)
    )

    for mes in meses_pendentes:
        print("\nFoi encontrado um mês pendente:", mes)
        fechar_mes_automaticamente(mes)


# FECHAMENTO MENSAL
def fechamento_mensal(mes):

    ganhos_mes = filtrar_por_mes(entradas, mes)
    gastos_mes = filtrar_por_mes(despesas, mes)
    investimentos_mes = filtrar_por_mes(investimentos, mes)

    total_ganhos = sum(
        obter_valor(item) for item in ganhos_mes
    )

    total_gastos = sum(
        obter_valor(item) for item in gastos_mes
    )

    total_investido = sum(
        obter_valor(item) for item in investimentos_mes
    )

    saldo = round(
        total_ganhos - total_gastos - total_investido,
        2
    )

    print("\n================================")
    print("       FECHAMENTO MENSAL")
    print("================================")
    print("Mês:", mes)
    print("Total de ganhos:", dinheiro(total_ganhos))
    print("Total de gastos:", dinheiro(total_gastos))

    print("\n===== GASTOS POR CATEGORIA =====")

    for categoria in CATEGORIAS.values():

        total_categoria = sum(
            obter_valor(item)
            for item in gastos_mes
            if isinstance(item, dict)
            and item.get("categoria") == categoria
        )

        print(categoria + ":", dinheiro(total_categoria))

    print("\nTotal investido no banco:", dinheiro(total_investido))

    if mes_esta_fechado(mes):
        print("Status: Mês fechado")
    else:
        print("Status: Mês em andamento")

    print("Saldo disponível:", dinheiro(saldo))
    print("================================")


# FECHAMENTO ATUAL
def fechamento_atual():
    mes_atual = date.today().strftime("%Y-%m")
    fechamento_mensal(mes_atual)


# ESCOLHER MÊS
def escolher_mes():

    print("\nDigite o mês no formato AAAA-MM.")
    print("Exemplo: 2026-12")

    mes = input("Mês: ").strip()

    try:
        if len(mes) != 7 or mes[4] != "-":
            raise ValueError

        ano = int(mes[:4])
        numero_mes = int(mes[5:7])

        if ano < 1 or not 1 <= numero_mes <= 12:
            raise ValueError

        return mes

    except ValueError:
        print("Mês inválido. Use o formato AAAA-MM.")
        return None


# RESUMO DE TODOS OS MESES
def resumo_todos_meses():

    meses = obter_meses_com_registros()

    print("\n===== RESUMO DE TODOS OS MESES =====")

    if not meses:
        print("Ainda não existem registros com data.")
        return

    for mes in sorted(meses, reverse=True):
        fechamento_mensal(mes)


# MENU PRINCIPAL
while True:

    # Verificar meses anteriores pendentes
    verificar_fechamentos_automaticos()

    print("\n================================")
    print("     MEU CONTROLE FINANCEIRO")
    print("================================")
    print("1 - Registrar ganho")
    print("2 - Registrar gasto")
    print("3 - Fechamento do mês atual")
    print("4 - Sair")
    print("5 - Histórico de ganhos")
    print("6 - Histórico de gastos")
    print("7 - Fechamento de outro mês")
    print("8 - Resumo de todos os meses")
    print("================================")

    opcao = input("Escolha uma opção: ").strip()

    if opcao == "1":
        adicionar_ganho()

    elif opcao == "2":
        adicionar_gasto()

    elif opcao == "3":
        fechamento_atual()

    elif opcao == "4":
        print("\nAté logo! Seus dados estão salvos.")
        break

    elif opcao == "5":
        historico_ganhos()

    elif opcao == "6":
        historico_gastos()

    elif opcao == "7":
        mes = escolher_mes()

        if mes:
            fechamento_mensal(mes)

    elif opcao == "8":
        resumo_todos_meses()

    else:
        print("\nOpção inválida. Tente novamente.")
