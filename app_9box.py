import streamlit as st
import json
import os
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

# Configuração da página
st.set_page_config(
    page_title="Sistema 9Box - Avaliação de Colaboradores",
    page_icon="📊",
    layout="wide"
)

# Arquivo de dados
DATA_FILE = "dados_9box.json"

# Definições globais dos quadrantes
QUADRANTES_NOMES = {
    (3, 3): "Estrela",
    (3, 2): "Alto Desempenho",
    (3, 1): "Profissional Sólido",
    (2, 3): "Potencial Inexperiente",
    (2, 2): "Contribuidor Chave",
    (2, 1): "Desempenho Adequado",
    (1, 3): "Enigma",
    (1, 2): "Inconsistente",
    (1, 1): "Risco"
}

QUADRANTES_CORES = {
    (3, 3): "#00B050",
    (3, 2): "#92D050",
    (3, 1): "#FFFF00",
    (2, 3): "#00B0F0",
    (2, 2): "#FFC000",
    (2, 1): "#FFC000",
    (1, 3): "#FF0000",
    (1, 2): "#FF6666",
    (1, 1): "#C00000"
}


# ===== FUNÇÕES DE DADOS =====
def inicializar_dados():
    if not os.path.exists(DATA_FILE) or os.path.getsize(DATA_FILE) == 0:
        dados = {
            "colaboradores": [],
            "perguntas": {
                "Técnica": {"performance": [], "potencial": []},
                "Negócio": {"performance": [], "potencial": []},
                "Gestão": {"performance": [], "potencial": []}
            },
            "avaliacoes": []
        }
        salvar_dados(dados)
        return dados
    return carregar_dados()


def carregar_dados():
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return inicializar_dados()


def salvar_dados(dados):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


# ===== FUNÇÃO DE VISUALIZAÇÃO 9BOX (OPÇÃO 2 - AGRUPAMENTO COM HOVER) =====
def criar_9box_agrupado(area, dados):
    fig = go.Figure()

    # 1. Desenhar a grade dos 9 quadrantes
    for perf in [1, 2, 3]:
        for pot in [1, 2, 3]:
            fig.add_shape(
                type="rect",
                x0=perf - 0.5, x1=perf + 0.5,
                y0=pot - 0.5, y1=pot + 0.5,
                fillcolor=QUADRANTES_CORES[(perf, pot)],
                opacity=0.3,
                line=dict(color="black", width=2)
            )
            fig.add_annotation(
                x=perf, y=pot + 0.35,
                text=f"<b>{QUADRANTES_NOMES[(perf, pot)]}</b>",
                showarrow=False,
                font=dict(size=10, color="black"),
                bgcolor="white",
                opacity=0.8
            )

    # 2. Agrupar colaboradores por quadrante
    avaliacoes_area = [a for a in dados['avaliacoes'] if a.get('area') == area]
    colaboradores_map = {c['id']: c for c in dados['colaboradores']}

    quadrant_groups = {}
    for aval in avaliacoes_area:
        colab_id = aval['colaborador_id']
        if colab_id in colaboradores_map:
            perf_level = aval['performance_nivel']
            pot_level = aval['potencial_nivel']
            key = (perf_level, pot_level)

            if key not in quadrant_groups:
                quadrant_groups[key] = []

            quadrant_groups[key].append({
                'nome': colaboradores_map[colab_id]['nome'],
                'cargo': colaboradores_map[colab_id]['cargo'],
                'media_perf': aval['media_performance'],
                'media_pot': aval['media_potencial']
            })

    # 3. Plotar um único ponto agrupado por quadrante
    for (perf, pot), colabs in quadrant_groups.items():
        if colabs:
            count = len(colabs)

            # Montar texto de hover com todos os colaboradores
            hover_lines = [f"<b>{QUADRANTES_NOMES[(perf, pot)]} ({count} colaborador{'es' if count > 1 else ''})</b>", ""]
            for c in colabs:
                hover_lines.append(f"• <b>{c['nome']}</b>")
                hover_lines.append(f"  {c['cargo']}")
                hover_lines.append(f"  Performance: {c['media_perf']:.2f} | Potencial: {c['media_pot']:.2f}")
                hover_lines.append("")

            hover_text = "<br>".join(hover_lines)

            fig.add_trace(go.Scatter(
                x=[perf],
                y=[pot],
                mode='markers+text',
                marker=dict(
                    size=45,
                    color='#2c3e50',
                    symbol='circle',
                    line=dict(width=3, color='white')
                ),
                text=[str(count)],
                textfont=dict(color='white', size=18, family='Arial Black'),
                textposition='middle center',
                hoverinfo='text',
                hovertext=hover_text,
                showlegend=False
            ))

    # 4. Configurar layout do gráfico
    fig.update_layout(
        title=dict(
            text=f"<b>Matriz 9Box - {area}</b>",
            font=dict(size=24, color='#1f77b4'),
            x=0.5,
            xanchor='center'
        ),
        xaxis=dict(
            title=dict(
                text="<b>PERFORMANCE / DESEMPENHO</b>",
                font=dict(size=16)
            ),
            ticktext=["Baixo", "Médio", "Alto"],
            tickvals=[1, 2, 3],
            range=[0.5, 3.5],
            showgrid=False
        ),
        yaxis=dict(
            title=dict(
                text="<b>POTENCIAL</b>",
                font=dict(size=16)
            ),
            ticktext=["Baixo", "Médio", "Alto"],
            tickvals=[1, 2, 3],
            range=[0.5, 3.5],
            showgrid=False
        ),
        height=700,
        plot_bgcolor='white',
        hovermode='closest'
    )

    return fig


# ===== INTERFACE PRINCIPAL =====
def main():
    dados = inicializar_dados()

    st.title("📊 Sistema de Avaliação 9Box")
    st.markdown("---")

    menu = st.sidebar.selectbox(
        "Menu Principal",
        ["🏠 Início", "👥 Cadastro de Colaboradores", "❓ Configurar Perguntas", 
         "📝 Realizar Avaliação", "📊 Visualizar 9Box"]
    )

    # ===== TELA INÍCIO =====
    if menu == "🏠 Início":
        st.header("Bem-vindo ao Sistema 9Box")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total de Colaboradores", len(dados['colaboradores']))
        with col2:
            st.metric("Avaliações Realizadas", len(dados['avaliacoes']))
        with col3:
            total_perguntas = sum([
                len(dados['perguntas'][area]['performance']) + len(dados['perguntas'][area]['potencial']) 
                for area in ['Técnica', 'Negócio', 'Gestão']
            ])
            st.metric("Perguntas Cadastradas", total_perguntas)

        st.markdown("---")
        st.subheader("📋 Resumo por Área")
        for area in ['Técnica', 'Negócio', 'Gestão']:
            with st.expander(f"Área: {area}"):
                colabs = [c for c in dados['colaboradores'] if c['area'] == area]
                avals = [a for a in dados['avaliacoes'] if a['area'] == area]
                pergs = len(dados['perguntas'][area]['performance']) + len(dados['perguntas'][area]['potencial'])
                col1, col2, col3 = st.columns(3)
                col1.metric("Colaboradores", len(colabs))
                col2.metric("Avaliados", len(avals))
                col3.metric("Perguntas", pergs)

    # ===== CADASTRO DE COLABORADORES =====
    elif menu == "👥 Cadastro de Colaboradores":
        st.header("Cadastro de Colaboradores")
        tab1, tab2 = st.tabs(["➕ Novo Colaborador", "📋 Lista de Colaboradores"])

        with tab1:
            with st.form("form_colaborador", clear_on_submit=True):
                st.subheader("Adicionar Novo Colaborador")
                nome = st.text_input("Nome Completo*", placeholder="Ex: João Silva")
                cargo = st.text_input("Cargo*", placeholder="Ex: Analista de Sistemas")
                senioridade = st.selectbox("Senioridade*", ["", "Júnior", "Pleno", "Sênior", "Especialista", "Coordenador", "Gerente", "Diretor"])
                area = st.selectbox("Área*", ["", "Técnica", "Negócio", "Gestão"])
                submitted = st.form_submit_button("💾 Cadastrar Colaborador")

                if submitted:
                    if not nome or not cargo or not senioridade or not area:
                        st.error("⚠️ Por favor, preencha todos os campos obrigatórios!")
                    else:
                        novo_id = max([c['id'] for c in dados['colaboradores']], default=0) + 1
                        novo_colaborador = {
                            "id": novo_id,
                            "nome": nome,
                            "cargo": cargo,
                            "senioridade": senioridade,
                            "area": area,
                            "data_cadastro": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                        dados['colaboradores'].append(novo_colaborador)
                        salvar_dados(dados)
                        st.success(f"✅ Colaborador {nome} cadastrado com sucesso!")
                        st.rerun()

        with tab2:
            st.subheader("Lista de Colaboradores Cadastrados")
            if not dados['colaboradores']:
                st.info("Nenhum colaborador cadastrado ainda.")
            else:
                col1, col2 = st.columns(2)
                with col1:
                    filtro_area = st.selectbox("Filtrar por Área", ["Todas", "Técnica", "Negócio", "Gestão"])
                with col2:
                    filtro_senioridade = st.selectbox("Filtrar por Senioridade", ["Todas", "Júnior", "Pleno", "Sênior", "Especialista", "Coordenador", "Gerente", "Diretor"])

                colabs_filtrados = dados['colaboradores']
                if filtro_area != "Todas":
                    colabs_filtrados = [c for c in colabs_filtrados if c['area'] == filtro_area]
                if filtro_senioridade != "Todas":
                    colabs_filtrados = [c for c in colabs_filtrados if c['senioridade'] == filtro_senioridade]

                if colabs_filtrados:
                    df = pd.DataFrame(colabs_filtrados)[['nome', 'cargo', 'senioridade', 'area']]
                    df.columns = ['Nome', 'Cargo', 'Senioridade', 'Área']
                    st.dataframe(df, use_container_width=True, hide_index=True)

                    st.markdown("---")
                    st.subheader("🗑️ Excluir Colaborador")
                    colab_excluir = st.selectbox("Selecione o colaborador para excluir", [""] + [c['nome'] for c in colabs_filtrados])
                    if colab_excluir and st.button("🗑️ Confirmar Exclusão"):
                        id_excluido = next((c['id'] for c in dados['colaboradores'] if c['nome'] == colab_excluir), None)
                        dados['colaboradores'] = [c for c in dados['colaboradores'] if c['nome'] != colab_excluir]
                        if id_excluido:
                            dados['avaliacoes'] = [a for a in dados['avaliacoes'] if a['colaborador_id'] != id_excluido]
                        salvar_dados(dados)
                        st.success(f"✅ Colaborador {colab_excluir} excluído!")
                        st.rerun()
                else:
                    st.info("Nenhum colaborador encontrado com os filtros selecionados.")

    # ===== CONFIGURAR PERGUNTAS =====
    elif menu == "❓ Configurar Perguntas":
        st.header("Configuração de Perguntas por Área")
        st.info("📌 Configure perguntas específicas para cada área. As respostas serão em escala de 1 a 5.")

        area_selecionada = st.selectbox("Selecione a Área", ["Técnica", "Negócio", "Gestão"])
        tab1, tab2 = st.tabs([f"⚡ Performance - {area_selecionada}", f"🚀 Potencial - {area_selecionada}"])

        with tab1:
            with st.form(f"form_perf_{area_selecionada}", clear_on_submit=True):
                nova_pergunta = st.text_area("Nova Pergunta de Performance")
                if st.form_submit_button("➕ Adicionar"):
                    if nova_pergunta:
                        dados['perguntas'][area_selecionada]['performance'].append(nova_pergunta)
                        salvar_dados(dados)
                        st.success("✅ Pergunta adicionada!")
                        st.rerun()

            st.markdown("---")
            perguntas_perf = dados['perguntas'][area_selecionada]['performance']
            if not perguntas_perf:
                st.info("Nenhuma pergunta de performance cadastrada.")
            else:
                for idx, pergunta in enumerate(perguntas_perf):
                    col1, col2 = st.columns([4, 1])
                    col1.write(f"**{idx + 1}.** {pergunta}")
                    if col2.button("🗑️", key=f"del_perf_{area_selecionada}_{idx}"):
                        dados['perguntas'][area_selecionada]['performance'].pop(idx)
                        salvar_dados(dados)
                        st.rerun()

        with tab2:
            with st.form(f"form_pot_{area_selecionada}", clear_on_submit=True):
                nova_pergunta = st.text_area("Nova Pergunta de Potencial")
                if st.form_submit_button("➕ Adicionar"):
                    if nova_pergunta:
                        dados['perguntas'][area_selecionada]['potencial'].append(nova_pergunta)
                        salvar_dados(dados)
                        st.success("✅ Pergunta adicionada!")
                        st.rerun()

            st.markdown("---")
            perguntas_pot = dados['perguntas'][area_selecionada]['potencial']
            if not perguntas_pot:
                st.info("Nenhuma pergunta de potencial cadastrada.")
            else:
                for idx, pergunta in enumerate(perguntas_pot):
                    col1, col2 = st.columns([4, 1])
                    col1.write(f"**{idx + 1}.** {pergunta}")
                    if col2.button("🗑️", key=f"del_pot_{area_selecionada}_{idx}"):
                        dados['perguntas'][area_selecionada]['potencial'].pop(idx)
                        salvar_dados(dados)
                        st.rerun()

    # ===== REALIZAR AVALIAÇÃO =====
    elif menu == "📝 Realizar Avaliação":
        st.header("Realizar Avaliação 9Box")
        if not dados['colaboradores']:
            st.warning("⚠️ Nenhum colaborador cadastrado. Cadastre colaboradores primeiro!")
            return

        colaborador_nome = st.selectbox("Selecione o Colaborador", [""] + [c['nome'] for c in dados['colaboradores']])
        if colaborador_nome:
            colaborador = next((c for c in dados['colaboradores'] if c['nome'] == colaborador_nome), None)
            st.info(f"📋 **Cargo:** {colaborador['cargo']} | **Senioridade:** {colaborador['senioridade']} | **Área:** {colaborador['area']}")

            area = colaborador['area']
            perguntas_perf = dados['perguntas'][area]['performance']
            perguntas_pot = dados['perguntas'][area]['potencial']

            if not perguntas_perf or not perguntas_pot:
                st.warning(f"⚠️ Configure as perguntas para a área {area} antes de avaliar!")
                return

            with st.form("form_avaliacao"):
                st.subheader("⚡ Avaliação de PERFORMANCE")
                st.markdown("*Responda de 1 (Muito Baixo) a 5 (Muito Alto)*")
                respostas_perf = [st.slider(f"**{i+1}.** {p}", 1, 5, 3, key=f"perf_{i}") for i, p in enumerate(perguntas_perf)]

                st.subheader("🚀 Avaliação de POTENCIAL")
                st.markdown("*Responda de 1 (Muito Baixo) a 5 (Muito Alto)*")
                respostas_pot = [st.slider(f"**{i+1}.** {p}", 1, 5, 3, key=f"pot_{i}") for i, p in enumerate(perguntas_pot)]

                if st.form_submit_button("💾 Salvar Avaliação"):
                    media_perf = sum(respostas_perf) / len(respostas_perf)
                    media_pot = sum(respostas_pot) / len(respostas_pot)
                    nivel_perf = 1 if media_perf <= 2.33 else 2 if media_perf <= 3.66 else 3
                    nivel_pot = 1 if media_pot <= 2.33 else 2 if media_pot <= 3.66 else 3

                    dados['avaliacoes'] = [a for a in dados['avaliacoes'] if a['colaborador_id'] != colaborador['id']]
                    nova_avaliacao = {
                        "colaborador_id": colaborador['id'],
                        "area": area,
                        "respostas_performance": respostas_perf,
                        "respostas_potencial": respostas_pot,
                        "media_performance": round(media_perf, 2),
                        "media_potencial": round(media_pot, 2),
                        "performance_nivel": nivel_perf,
                        "potencial_nivel": nivel_pot,
                        "data_avaliacao": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    dados['avaliacoes'].append(nova_avaliacao)
                    salvar_dados(dados)
                    st.success(f"✅ Avaliação de {colaborador_nome} salva!")
                    st.info(f"📊 **Performance:** {media_perf:.2f} (Nível {nivel_perf}) | **Potencial:** {media_pot:.2f} (Nível {nivel_pot})")

    # ===== VISUALIZAR 9BOX =====
    elif menu == "📊 Visualizar 9Box":
        st.header("Visualização das Matrizes 9Box")
        if not dados['avaliacoes']:
            st.warning("⚠️ Nenhuma avaliação realizada ainda!")
            return

        tab1, tab2, tab3 = st.tabs(["🔧 Técnica", "💼 Negócio", "👔 Gestão"])
        areas = ['Técnica', 'Negócio', 'Gestão']
        tabs = [tab1, tab2, tab3]

        for i, area in enumerate(areas):
            with tabs[i]:
                st.subheader(f"Matriz 9Box - Área {area}")
                avaliacoes_area = [a for a in dados['avaliacoes'] if a.get('area') == area]

                if not avaliacoes_area:
                    st.info(f"Nenhuma avaliação na área {area}.")
                    continue

                # OPÇÃO 2: Gráfico com agrupamento e hover
                fig = criar_9box_agrupado(area, dados)
                st.plotly_chart(fig, use_container_width=True)

                st.info("💡 **Dica:** Passe o mouse sobre os círculos numerados para ver os colaboradores em cada quadrante.")

                # OPÇÃO 3: Tabela detalhada por quadrante com nota final
                st.markdown("---")
                st.subheader("📋 Detalhamento dos Colaboradores por Quadrante")

                # Agrupar dados por quadrante
                quadrant_details = {q_name: [] for q_name in QUADRANTES_NOMES.values()}
                colabs_map = {c['id']: c for c in dados['colaboradores']}

                for aval in avaliacoes_area:
                    colab_id = aval['colaborador_id']
                    if colab_id in colabs_map:
                        colab_info = colabs_map[colab_id]
                        quadrant_name = QUADRANTES_NOMES.get((aval['performance_nivel'], aval['potencial_nivel']))

                        if quadrant_name:
                            # Calcular nota final (média geral entre performance e potencial)
                            nota_final = (aval['media_performance'] + aval['media_potencial']) / 2

                            quadrant_details[quadrant_name].append({
                                'Nome': colab_info['nome'],
                                'Cargo': colab_info['cargo'],
                                'Senioridade': colab_info['senioridade'],
                                'Nota Performance': f"{aval['media_performance']:.2f}",
                                'Nota Potencial': f"{aval['media_potencial']:.2f}",
                                'Nota Final': f"{nota_final:.2f}"
                            })

                # Ordenar quadrantes pelos que têm mais colaboradores
                sorted_quadrants = sorted(quadrant_details.items(), key=lambda item: len(item[1]), reverse=True)

                for q_name, details in sorted_quadrants:
                    if details:
                        with st.expander(f"📌 **{q_name}** ({len(details)} colaborador{'es' if len(details) > 1 else ''})", expanded=True):
                            df_details = pd.DataFrame(details)
                            # Ordenar por nota final decrescente
                            df_details['_sort'] = df_details['Nota Final'].astype(float)
                            df_details = df_details.sort_values('_sort', ascending=False).drop('_sort', axis=1)
                            st.dataframe(df_details, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
