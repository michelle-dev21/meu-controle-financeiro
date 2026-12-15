
import json
import os
import calendar
from datetime import date

ARQUIVO = "dados_financeiros.json"

CATEGORIAS = {
    "1": "Contas",
    "2": "Compras",
    "3": "Alimentação",
    "4": "Transporte",
    "5": "Outros"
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

    with open(ARQUIVO, "w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=4, ensure_ascii=False)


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

            return valor

        except ValueError:
            print("Valor inválido. Tente novamente.")


# REGISTRAR GANHO
def adicionar_ganho():
    mes_atual = date.today().strftime("%Y-%m")

    if mes_esta_fechado(mes_atual):
        print("\nEste mês já foi fechado.")
        return

    print("\n===== REGISTRAR GANHO =====")

    valor = pedir_valor("Quanto recebeu? R$ ")

    entradas.append({
        "descricao": "Trabalho",
        "origem": "Trabalho",
        "valor": valor,
        "data": str(date.today())
    })

    salvar_dados()
    print("\nGanho registrado como Trabalho!")


# REGISTRAR GASTO
def adicionar_gasto():
    mes_atual = date.today().strftime("%Y-%m")

    if mes_esta_fechado(mes_atual):
        print("\nEste mês já foi fechado.")
        return

    print("\n===== REGISTRAR GASTO =====")

    descricao = input("Com o que gastou? ").strip()

    if not descricao:
        print("A descrição não pode ficar vazia.")
        return

    valor = pedir_valor("Quanto gastou? R$ ")

    print("\nEscolha a categoria:")
    for numero, categoria in CATEGORIAS.items():
        print(f"{numero} - {categoria}")

    while True:
        categoria_opcao = input("Categoria: ").strip()

        if categoria_opcao in CATEGORIAS:
            break

        print("Opção inválida. Escolha de 1 a 5.")

    despesas.append({
        "descricao": descricao,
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
            print("\nDescrição:", item.get("descricao", item.get("origem", "Trabalho")))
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
            print("\nDescrição:", item.get("descricao", "Sem descrição"))
            print("Categoria:", item.get("categoria", "Sem categoria"))
            print("Data:", obter_data(item) or "Sem data")
        else:
            print("\nRegistro antigo, sem data e categoria")

        print("Valor:", dinheiro(obter_valor(item)))
        print("----------------------")


# HISTÓRICO DE INVESTIMENTOS
def historico_investimentos():
    print("\n===== HISTÓRICO DE INVESTIMENTOS =====")

    if not investimentos:
        print("Nenhum investimento registrado.")
        return

    for item in investimentos:
        print("\nData:", obter_data(item) or "Sem data")

        if isinstance(item, dict) and item.get("automatico"):
            print("Tipo: Investimento automático do mês")
        else:
            print("Tipo: Registro anterior")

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

    total_ganhos = sum(obter_valor(item) for item in ganhos_mes)
    total_gastos = sum(obter_valor(item) for item in gastos_mes)

    investimentos_anteriores = sum(
        obter_valor(item)
        for item in investimentos_mes
        if not isinstance(item, dict)
        or not item.get("automatico", False)
    )

    ja_existe_automatico = any(
        isinstance(item, dict) and item.get("automatico", False)
        for item in investimentos_mes
    )

    sobra = total_ganhos - total_gastos - investimentos_anteriores

    ultimo_dia = calendar.monthrange(
        int(mes[:4]), int(mes[5:7])
    )[1]

    if sobra > 0 and not ja_existe_automatico:
        investimentos.append({
            "valor": round(sobra, 2),
            "data": f"{mes}-{ultimo_dia:02d}",
            "automatico": True,
            "mes_referencia": mes
        })

        print("\n===== FECHAMENTO AUTOMÁTICO =====")
        print("Sobra do mês:", dinheiro(sobra))
        print("Registrada em Investido no banco!")

    else:
        print(f"\nMês {mes} fechado.")
        if sobra <= 0:
            print("Não houve sobra positiva para investir.")

    meses_fechados.append(mes)
    salvar_dados()


# VERIFICAR FECHAMENTOS AUTOMÁTICOS
def verificar_fechamento_automatico():
    hoje = date.today()
    mes_atual = hoje.strftime("%Y-%m")

    meses_registrados = set()

    for lista in [entradas, despesas, investimentos]:
        for item in lista:
            data_registro = obter_data(item)

            if data_registro and len(data_registro) >= 7:
                meses_registrados.add(data_registro[:7])

    # Fecha meses anteriores que ainda não foram fechados
    for mes in sorted(meses_registrados):
        if mes < mes_atual and not mes_esta_fechado(mes):
            fechar_mes_automaticamente(mes)

    # Fecha o mês atual no último dia
    ultimo_dia = calendar.monthrange(
        hoje.year, hoje.month
    )[1]

    if hoje.day == ultimo_dia and not mes_esta_fechado(mes_atual):
        fechar_mes_automaticamente(mes_atual)


# FECHAMENTO MENSAL
def fechamento_mensal(mes):
    ganhos_mes = filtrar_por_mes(entradas, mes)
    gastos_mes = filtrar_por_mes(despesas, mes)
    investimentos_mes = filtrar_por_mes(investimentos, mes)

    total_ganhos = sum(obter_valor(item) for item in ganhos_mes)
    total_gastos = sum(obter_valor(item) for item in gastos_mes)
    total_investido = sum(obter_valor(item) for item in investimentos_mes)

    saldo = total_ganhos - total_gastos - total_investido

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
        if len(mes) != 7:
            raise ValueError

        ano, numero_mes = map(int, mes.split("-"))

        if not (1 <= numero_mes <= 12) or ano < 1:
            raise ValueError

        return mes

    except ValueError:
        print("Mês inválido. Use o formato AAAA-MM.")
        return None


# RESUMO DE TODOS OS MESES
def resumo_todos_meses():
    meses = set()

    for lista in [entradas, despesas, investimentos]:
        for item in lista:
            data_registro = obter_data(item)

            if data_registro:
                meses.add(data_registro[:7])

    print("\n===== RESUMO DE TODOS OS MESES =====")

    if not meses:
        print("Ainda não existem registros com data.")
        return

    for mes in sorted(meses, reverse=True):
        fechamento_mensal(mes)


# MENU PRINCIPAL
while True:
    verificar_fechamento_automatico()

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
    print("9 - Histórico de investimentos")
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

    elif opcao == "9":
        historico_investimentos()

    else:
        print("\nOpção inválida. Tente novamente.")
