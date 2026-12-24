"""Gera a "planilha bruta" FICTÍCIA usada pela análise.

Nada aqui vem de clientes, operadores ou valores reais. Os nomes são de árvores e
pássaros de propósito, e preços, atrasos e sazonalidade foram inventados.
A sujeira imita as regras de limpeza do sistema original (horário no lugar do
horímetro, data digitada pela metade, nome com grafias diferentes etc.).

Uso: python gerar_dados.py
"""
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
PASTA = Path(__file__).parent / "dados"
INICIO, DATA_REF = date(2024, 12, 1), date(2026, 11, 30)

# trator: (serviços por mês, preço/hora no 1º ano, preço/hora no 2º ano, horímetro inicial)
TRATORES = {"TRATOR A": (11, 150, 165, 1200.0), "TRATOR B": (8, 130, 140, 3400.0)}
SAZONALIDADE = {1: 1.1, 2: 0.9, 3: 1.2, 4: 1.0, 5: 0.7, 6: 0.6, 7: 0.6,
                8: 0.7, 9: 1.0, 10: 1.4, 11: 1.5, 12: 1.3}

ARVORES = ["JATOBÁ", "IPÊ", "AROEIRA", "CEDRO", "PEQUI", "BURITI", "SUCUPIRA", "ANGICO",
           "JACARANDÁ", "MANGABEIRA", "CAJUEIRO", "UMBUZEIRO", "JUAZEIRO", "PAINEIRA",
           "COPAÍBA", "BARAÚNA", "CARNAÚBA", "MACAÚBA", "TAMBORIL", "GAMELEIRA",
           "PITANGUEIRA", "JENIPAPO", "ARATICUM", "GUAPURUVU", "CANAFÍSTULA",
           "EMBAÚBA", "QUARESMEIRA", "BARBATIMÃO"]
CLIENTES = [("SÍTIO " if i % 3 else "FAZENDA ") + a for i, a in enumerate(ARVORES)]
# Mesmo cliente digitado de outro jeito: a limpeza só sugere a unificação.
CLIENTE_VARIANTE = {"SÍTIO IPÊ": "SITIO IPE", "SÍTIO BURITI": "SITIO BURITY",
                    "SÍTIO AROEIRA": "SIT. AROEIRA"}
INTERNO = "USO INTERNO"

OPERADORES = {"SABIÁ": ["sabiá", "SABIA"], "CURIÓ": ["Curió", "CURIO"],
              "TICO-TICO": ["TICO TICO"], "BEM-TE-VI": ["BEM TE VI", "BENTEVI"]}
TIPOS = {"GRADAGEM": ["GRADAJEM"], "PLANTANDO MILHO": ["PLANTADO MILHO"],
         "NIVELANDO": ["LIVELANDO"], "CANTEIRAMENTO": ["CANTERANDO"], "ROÇAGEM": ["ROCAGEM"]}
PESO_TIPO = [0.38, 0.20, 0.14, 0.12, 0.16]


def residuo(valor):
    """Alguns valores saem com resíduo de ponto flutuante, como numa planilha."""
    return repr(float(valor) + 6e-14) if valor and rng.random() < 0.15 else repr(float(valor))


def sujar_data(d):
    """Alguns dias foram digitados sem o ano (ex.: 18.12, 11--02)."""
    x = rng.random()
    if x < 0.02:
        return f"{d.day:02d}.{d.month:02d}"
    if x < 0.035:
        return f"{d.day:02d}--{d.month:02d}"
    return d.strftime("%d/%m/%Y")


def variar(nome, opcoes, chance):
    return str(rng.choice(opcoes[nome])) if rng.random() < chance else nome


def main():
    PASTA.mkdir(exist_ok=True)
    perfil = dict(zip(CLIENTES, rng.choice(["bom", "lento", "ruim"], len(CLIENTES), p=[0.60, 0.27, 0.13])))
    peso = rng.dirichlet(np.full(len(CLIENTES), 1.3))
    planilha, gabarito, pagamentos, despesas = [], [], [], []
    n = 0

    for trator, (media, preco1, preco2, horimetro) in TRATORES.items():
        datas = []
        for mes in pd.date_range(INICIO, DATA_REF, freq="MS"):
            qtd = rng.poisson(media * SAZONALIDADE[mes.month])
            dias = rng.integers(0, mes.days_in_month, qtd)
            datas += [(mes + timedelta(days=int(d))).date() for d in dias]
            horas_mes = qtd * 2.6
            for categoria, valor in [("diesel", horas_mes * rng.uniform(42, 50)),
                                     ("operador", horas_mes * 25)]:
                if valor:
                    despesas.append((mes.date() + timedelta(days=27), categoria, trator, round(valor, 2)))
            if rng.random() < (0.22 if trator == "TRATOR A" else 0.38):
                despesas.append((mes.date() + timedelta(days=int(rng.integers(0, 28))), "pecas", trator,
                                 round(rng.uniform(400, 2600), 2)))

        for linha, d in enumerate(sorted(datas), start=2):
            n += 1
            codigo = f"S{n:04d}"
            interno = rng.random() < 0.02
            cliente = INTERNO if interno else str(rng.choice(CLIENTES, p=peso))
            operador = str(rng.choice(list(OPERADORES), p=[0.4, 0.3, 0.2, 0.1]))
            tipo = str(rng.choice(list(TIPOS), p=PESO_TIPO))
            preco = 0 if interno else (preco1 if d < date(2025, 12, 1) else preco2)
            horimetro = round(horimetro + rng.choice([0, 0, 0, 0.3]), 1)
            if rng.random() < 0.05:  # digitou horário no lugar do horímetro
                minutos = int(rng.integers(35, 240))
                inicio = int(rng.integers(7 * 60, 14 * 60))
                fim = inicio + minutos
                ini_txt, fim_txt = (f"{m // 60:02d}:{m % 60:02d}" for m in (inicio, fim))
                horas = round(minutos / 60, 2)
                horimetro = round(horimetro + horas, 1)
            else:
                horas = round(float(np.clip(rng.gamma(3.2, 0.85), 0.5, 9)), 1)
                ini, fim = horimetro, round(horimetro + horas, 1)
                horimetro = fim
                ini_txt, fim_txt = residuo(ini), residuo(fim)
            valor = round(horas * preco, 2)

            planilha.append((trator, linha, codigo, sujar_data(d),
                             CLIENTE_VARIANTE[cliente] if cliente in CLIENTE_VARIANTE and rng.random() < 0.3 else cliente,
                             variar(operador, OPERADORES, 0.12), variar(tipo, TIPOS, 0.08),
                             ini_txt, fim_txt, preco, residuo(valor)))
            gabarito.append((codigo, d, cliente, operador, tipo, horas, valor))
            if interno:
                continue

            # Pagamento: depende do perfil inventado do cliente
            p = perfil[cliente]
            chance = {"bom": 0.985, "lento": 0.90, "ruim": 0.55}[p]
            if rng.random() > chance:
                continue
            atraso = int(rng.exponential({"bom": 9, "lento": 38, "ruim": 60}[p]))
            x = rng.random()
            if x < 0.10:  # em duas vezes; às vezes a segunda parcela não vem
                metade = round(valor / 2, 2)
                partes = [(atraso, metade)]
                if rng.random() < 0.65:
                    partes.append((atraso + int(rng.integers(20, 60)), round(valor - metade, 2)))
            elif x < 0.12:  # arredondou para cima: pagamento a mais
                partes = [(atraso, float(np.ceil(valor / 50) * 50 + 50))]
            else:
                partes = [(atraso, valor)]
            for dias, v in partes:
                dp = d + timedelta(days=dias)
                if dp <= DATA_REF:
                    pagamentos.append((codigo, "" if rng.random() < 0.04 else dp.strftime("%d/%m/%Y"),
                                       residuo(v), str(rng.choice(["pix", "dinheiro", "transferencia"], p=[0.6, 0.3, 0.1]))))

    servicos = pd.DataFrame(planilha, columns=["aba", "linha", "codigo", "data", "cliente", "operador", "servico",
                                               "horimetro_inicial", "horimetro_final", "valor_hora", "valor_total"])
    # Dois serviços ficaram sem data na planilha.
    servicos.loc[rng.choice(servicos.index[servicos.valor_hora > 0], 2, replace=False), "data"] = ""
    servicos.to_csv(PASTA / "servicos_bruto.csv", index=False)
    pd.DataFrame(pagamentos, columns=["codigo_servico", "data", "valor", "forma"]).to_csv(
        PASTA / "pagamentos_bruto.csv", index=False)
    pd.DataFrame(despesas, columns=["data", "categoria", "trator", "valor"]).sort_values("data").to_csv(
        PASTA / "despesas_bruto.csv", index=False)
    pd.DataFrame(gabarito, columns=["codigo", "data", "cliente", "operador", "servico", "horas", "valor_total"]).to_csv(
        PASTA / "gabarito_servicos.csv", index=False)
    print(f"{len(servicos)} serviços, {len(pagamentos)} pagamentos, {len(despesas)} despesas em {PASTA}")


if __name__ == "__main__":
    main()
