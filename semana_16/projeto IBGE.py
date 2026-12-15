import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from datetime import datetime
import os

# ==========================================
# 1. MAPEAMENTO DOS DADOS
# ==========================================
TEMAS_DICIONARIO = {
    "Possui animal de estimação (%)": {"tipo": "domicilio", "coluna": "C11"},
    "Atendimento em saúde nos últimos 12 meses (%)": {"tipo": "morador", "coluna": "G01"},
    "Possui plano de saúde (%)": {"tipo": "morador", "coluna": "G05"},
    "Aposentado (%)": {"tipo": "morador", "coluna": "I03_1"},
    "Esgotamento sanitário fossa séptica (%)": {"tipo": "domicilio", "coluna": "B14_1_1_1"}
}

REGIOES_DICIONARIO = {
    "Plano Piloto": "5301",
    "Gama": "5302",
    "Taguatinga": "5303",
    "Brazlândia": "5304",
    "Sobradinho": "5305",
    "Planaltina": "5306",
    "Paranoá": "5307",
    "Núcleo Bandeirante": "5308",
    "Ceilândia": "5309",
    "Guará": "5310",
    "Cruzeiro": "5311",
    "Samambaia": "5312",
    "Santa Maria": "5313",
    "São Sebastião": "5314",
    "Recanto Das Emas": "5315",
    "Lago Sul": "5316",
    "Riacho Fundo": "5317",
    "Lago Norte": "5318",
    "Candangolândia": "5319",
    "Águas Claras": "5320",
    "Riacho Fundo II": "5321",
    "Sudoeste e Octogonal": "5322",
    "Varjão": "5323",
    "Park Way": "5324",
    "SCIA": "5325",
    "Sobradinho II": "5326",
    "Jardim Botânico": "5327",
    "Itapoã": "5328",
    "SIA": "5329",
    "Vicente Pires": "5330",
    "Fercal": "5331",
    "Sol Nascente/Pôr do Sol": "5332",
    "Arniqueira": "5333",
    "Arapoanga": "5334",
    "Água Quente": "5335",
    "Área Rural": "5336",
    "Águas Lindas de Goiás": "5241",
    "Alexânia": "5242",
    "Cidade Ocidental": "5243",
    "Cristalina": "5244",
    "Cocalzinho de Goiás": "5245",
    "Formosa": "5246",
    "Luziânia": "5247",
    "Novo Gama": "5248",
    "Padre Bernardo": "5249",
    "Planaltina de Goiás": "5250",
    "Santo Antônio do Descoberto": "5251",
    "Valparaíso de Goiás": "5252"
}
CODIGO_PARA_REGIAO = {v: k for k, v in REGIOES_DICIONARIO.items()}
# inverte o dicionário. Ela pega a chave (k) e o valor (v) e os troca de lugar para poder usar na função de cálculo.

temas_selecionados = []
regioes_selecionadas = []

# ==========================================
# 2. FUNÇÃO PARA PROCESSAR OS DADOS
# ==========================================
def calcular_porcentagens():
    dados_por_tema = {}
    
  
    caminho_moradores = "D:/2026.2/APC/pandas/projeto/moradores.csv"
    caminho_domicilios = "D:/2026.2/APC/pandas/projeto/domicilios.csv"
    
    if not os.path.exists(caminho_moradores) or not os.path.exists(caminho_domicilios):
        print("\n[ERRO FATAL] Um dos arquivos não foi encontrado. Verifique os caminhos.")
        return None

    try:
        df_moradores = pd.read_csv(caminho_moradores, sep=";", dtype=str, encoding="utf-8")
        df_domicilios = pd.read_csv(caminho_domicilios, sep=";", dtype=str, encoding="utf-8")
    except Exception as e:
        print(f"\n[ERRO FATAL] Falha ao ler os arquivos: {e}")
        return None

    for nome_tema, info in TEMAS_DICIONARIO.items():
        # Verifica o TIPO
        if info["tipo"] == "domicilio":
            df = df_domicilios
        else:
            df = df_moradores
            
        coluna = info["coluna"]
        
        # Calcula a porcentagem de '1' (sim)
	# O Pandas pega a tabela inteira e separa em "caixinhas" (grupos). Uma caixinha só com as linhas do Lago Sul, outra só com Cruzeiro...
	# foca apenas na coluna do tema e aplica a formula (x == '1').sum()/len(x)*100
        porcentagens = df.groupby('localidade')[coluna].apply(
            lambda x: (x == '1').sum() / len(x) * 100 if len(x) > 0 else 0
        )
        dados_por_tema[nome_tema] = porcentagens
	# Cria uma "gaveta" com o nome do tema no dicionário vazio de cima e Guarda o resultado do cálculo
    df_resultados = pd.DataFrame(dados_por_tema)
    df_resultados.index = df_resultados.index.map(lambda cod: CODIGO_PARA_REGIAO.get(cod, f"Desconhecida ({cod})"))
    
    return df_resultados

# ==========================================
# 3. FUNÇÃO PARA GERAR O PDF
# ==========================================
def gerar_pdf():
    if len(temas_selecionados) != 2 or len(regioes_selecionadas) != 3:
        print("\n[ERRO] Você precisa selecionar exatamente 2 temas e 3 regiões!")
        return

    print("\nProcessando dados e gerando o PDF...")
    df_completo = calcular_porcentagens()
    
    if df_completo is None:
        return

    df_plot = df_completo.loc[regioes_selecionadas, temas_selecionados]

    # Gera um nome único com data e hora
    data_hora = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    nome_pdf = f"D:/2026.2/APC/pandas/projeto/Relatorio_{data_hora}.pdf"
    
    with PdfPages(nome_pdf) as pdf:
        fig, ax = plt.subplots(figsize=(12, 7))
        
        df_plot.plot(kind='bar', ax=ax, colormap='Set2', edgecolor='black', width=0.7)
        
        # 1. Título principal (aumentei o 'pad' para 40 para dar espaço para os textos abaixo)
        ax.set_title("Relatório de Comparação por Região Administrativa", fontsize=16, fontweight='bold', pad=40)
        
        # 2. Definindo o Autor e a Data Completa
        autor = "Younes Boumediene" 
        data_completa = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        
        # 3. Texto com Autor e Data (Posicionado a 1.02 de altura)
        texto_autor_data = f"Autor: {autor}  |  Gerado em: {data_completa}"
        ax.text(0.5, 1.03, texto_autor_data, transform=ax.transAxes, 
                ha='center', fontsize=11, color='black')
        
        # 4. Subtítulo com as Regiões (Posicionado a 0.98 de altura, abaixo do autor)
        subtitulo = f"Regiões: {', '.join(regioes_selecionadas)}"
        ax.text(0.5, 0.97, subtitulo, transform=ax.transAxes, 
                ha='center', fontsize=11, style='italic', color='gray')
        
        # ========================================================
        
        ax.set_ylabel("Porcentagem (%)", fontsize=12, fontweight='bold')
        ax.set_xlabel("Temas Analisados", fontsize=12, fontweight='bold')
        
        ax.legend(title="Regiões Administrativas", bbox_to_anchor=(1.05, 1), loc='upper left')
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        
        for p in ax.patches:
            if p.get_height() > 0:
                ax.annotate(f"{p.get_height():.1f}%", 
                            (p.get_x() + p.get_width() / 2., p.get_height()), 
                            ha='center', va='bottom', fontsize=9, rotation=0, xytext=(0, 3), textcoords='offset points')
        
        plt.xticks(rotation=15, ha='right')
        plt.tight_layout()
        pdf.savefig(fig, bbox_inches='tight')

    print(f"\n[SUCESSO] Relatório gerado e salvo em: {nome_pdf}")

    # Abrir o PDF automaticamente
    import os
    try:
        os.startfile(nome_pdf) 
    except Exception as e:
        print(f"Não foi possível abrir o PDF automaticamente: {e}")

    # Mostrar o gráfico na tela
    print("\nAbrindo a visualização do gráfico na tela...")
    print("(Feche a janela do gráfico para voltar ao menu)")
    plt.show() 
    plt.close(fig) 
# ==========================================
# 4. INTERFACE DO MENU
# ==========================================
def main():
    global temas_selecionados, regioes_selecionadas
    
    lista_temas = list(TEMAS_DICIONARIO.keys())
    lista_regioes = list(REGIOES_DICIONARIO.keys())
    
    while True:
        print("\n" + "="*50)
        print("       MENU DE RELATÓRIOS IBGE")
        print("="*50)
        print("1. Selecionar Temas (Escolha 2)")
        print("2. Selecionar Regiões (Escolha 3)")
        print("3. Imprimir Relatório PDF")
        print("0. Sair")
        print("-" * 50)
        print(f"Temas: {temas_selecionados if temas_selecionados else 'Nenhum'}")
        print(f"Regiões: {regioes_selecionadas if regioes_selecionadas else 'Nenhuma'}")
        print("="*50)
        
        opcao = input("Escolha uma opção: ").strip()
        
        if opcao == "1":
            print("\n--- TEMAS DISPONÍVEIS ---")
            for i, tema in enumerate(lista_temas, 1):
                print(f"{i}. {tema}")
            
            escolhas = input("\nDigite os números dos 2 temas (ex: 1,3): ")
            try:
                indices = [int(x.strip()) - 1 for x in escolhas.split(",")]
                if len(indices) == 2 and all(0 <= i < len(lista_temas) for i in indices):
                    temas_selecionados = [lista_temas[i] for i in indices]
                    print(f"[OK] Temas selecionados: {temas_selecionados}")
                else:
                    print("[ERRO] Escolha exatamente 2 temas válidos.")
            except ValueError:
                print("[ERRO] Entrada inválida.")
                
        elif opcao == "2":
            if not temas_selecionados:
                print("\n[AVISO] Selecione os temas primeiro (Opção 1).")
                continue
                
            print("\n--- REGIÕES DISPONÍVEIS ---")
            for i, regiao in enumerate(lista_regioes, 1):
                print(f"{i}. {regiao}")
                
            escolhas = input("\nDigite os números das 3 regiões (ex: 1,2,5): ")
            try:
                indices = [int(x.strip()) - 1 for x in escolhas.split(",")]
                if len(indices) == 3 and all(0 <= i < len(lista_regioes) for i in indices):
                    regioes_selecionadas = [lista_regioes[i] for i in indices]
                    print(f"[OK] Regiões selecionadas: {regioes_selecionadas}")
                else:
                    print("[ERRO] Escolha exatamente 3 regiões válidas.")
            except ValueError:
                print("[ERRO] Entrada inválida.")
                
        elif opcao == "3":
            gerar_pdf()
            
        elif opcao == "0":
            print("Saindo...")
            break
        else:
            print("[ERRO] Opção inválida.")

if __name__ == "__main__":
    main()