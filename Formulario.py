import base64
import json
from datetime import datetime
from io import BytesIO

import pandas as pd
import psycopg2
import streamlit as st


DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "postgres",
    "user": "postgres",
    "password": "Geagro8809@"
}

LOGO_PATH = "logo_geagro.png.png"


st.set_page_config(
    page_title="PDIA - Diagnóstico de Automação",
    page_icon="🌱",
    layout="wide"
)


st.markdown("""
<style>
    html, body, [class*="css"] {
        font-family: Inter, Arial, sans-serif;
    }

    .stApp {
        background-color: #ffffff !important;
        color: #111827 !important;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1180px;
    }

    header[data-testid="stHeader"] {
        background-color: #ffffff !important;
    }

    h1, h2, h3, h4, h5, h6, p, span, label, div {
        color: #111827;
    }

    .app-header {
        background: linear-gradient(135deg, #eef9ed 0%, #f8fff7 55%, #dff2dc 100%);
        border: 1px solid #cfe8c9;
        border-radius: 18px;
        padding: 32px 38px;
        margin-bottom: 28px;
        box-shadow: 0 10px 28px rgba(15, 23, 42, 0.08);
        display: flex;
        justify-content: space-between;
        align-items: center;
        min-height: 145px;
        overflow: hidden;
    }

    .app-title {
        font-size: 52px;
        font-weight: 900;
        color: #000000 !important;
        margin-bottom: 12px;
        letter-spacing: -0.04em;
    }

    .app-subtitle {
        font-size: 17px;
        color: #000000 !important;
        line-height: 1.5;
        margin: 0;
    }

    .app-logo {
        max-width: 130px;
        height: auto;
        object-fit: contain;
        margin-left: 24px;
    }

    .small-muted {
        color: #6b7280 !important;
        font-size: 15px;
    }

    section[data-testid="stSidebar"] {
        background-color: #f9fafb !important;
        border-right: 1px solid #e5e7eb;
    }

    section[data-testid="stSidebar"] * {
        color: #111827 !important;
    }

    .stTextInput label,
    .stTextArea label,
    .stSelectbox label {
        color: #111827 !important;
        font-weight: 700 !important;
    }

    div[data-testid="InputInstructions"] {
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
    }

    .stTextInput input,
    .stTextArea textarea {
        background: #ffffff !important;
        background-color: #ffffff !important;
        color: #111827 !important;
        border: 1px solid #d1d5db !important;
        border-radius: 10px !important;
        box-shadow: none !important;
        min-height: 44px !important;
    }

    .stTextInput input:focus,
    .stTextArea textarea:focus {
        border: 1px solid #16821f !important;
        box-shadow: 0 0 0 1px #16821f !important;
        outline: none !important;
    }

    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder {
        color: #9ca3af !important;
    }

    /* ── SELECTBOX / BASEWEB ── */
    .stSelectbox > div > div,
    div[data-baseweb="select"] > div:first-child {
        background-color: #ffffff !important;
        border: 1px solid #d1d5db !important;
        border-radius: 10px !important;
        box-shadow: none !important;
        min-height: 44px !important;
    }

    div[data-baseweb="select"] > div:first-child:focus-within {
        border-color: #16821f !important;
        box-shadow: 0 0 0 1px #16821f !important;
    }

    /* texto dentro do select */
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] div[class*="placeholder"],
    div[data-baseweb="select"] div[class*="singleValue"] {
        color: #111827 !important;
        background-color: transparent !important;
    }

    /* seta/ícone */
    div[data-baseweb="select"] svg {
        fill: #6b7280 !important;
        color: #6b7280 !important;
    }

    /* dropdown aberto */
    div[data-baseweb="popover"],
    ul[role="listbox"] {
        background-color: #ffffff !important;
        border: 1px solid #e5e7eb !important;
        border-radius: 10px !important;
        box-shadow: 0 8px 24px rgba(15,23,42,0.10) !important;
    }

    li[role="option"] {
        background-color: #ffffff !important;
        color: #111827 !important;
    }

    li[role="option"]:hover,
    li[role="option"][aria-selected="true"] {
        background-color: #eef9ed !important;
        color: #111827 !important;
    }

    /* ── FIM SELECTBOX ── */

    .diagnostic-item {
        display: flex;
        gap: 16px;
        align-items: flex-start;
        padding: 18px 0;
        border-bottom: 1px solid #e5e7eb;
    }

    .diagnostic-number {
        min-width: 34px;
        height: 34px;
        border-radius: 50%;
        background: #d8f0d7;
        color: #16821f !important;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 900;
        font-size: 18px;
        margin-top: 2px;
    }

    .diagnostic-content {
        width: 100%;
    }

    .diagnostic-topic {
        color: #16821f !important;
        font-size: 14px;
        font-weight: 800;
        margin-bottom: 2px;
    }

    .diagnostic-question {
        color: #111827 !important;
        font-size: 15px;
        font-weight: 800;
        margin-bottom: 8px;
    }

    .stButton button,
    .stDownloadButton button,
    .stFormSubmitButton button {
        border-radius: 10px !important;
        padding: 0.7rem 1.3rem !important;
        font-weight: 800 !important;
        border: 1px solid #16821f !important;
        background-color: #16821f !important;
        color: #ffffff !important;
    }

    .stButton button:hover,
    .stDownloadButton button:hover,
    .stFormSubmitButton button:hover {
        background-color: #0f6517 !important;
        border-color: #0f6517 !important;
        color: #ffffff !important;
    }

    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 16px;
        padding: 18px;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.04);
    }

    div[data-testid="stDataFrame"] {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid #e5e7eb;
    }

    hr {
        margin-top: 2rem;
        margin-bottom: 2rem;
        border-color: #e5e7eb;
    }
</style>
""", unsafe_allow_html=True)


QUESTIONS = [
    {
        "key": "q1",
        "topic": "Pessoas envolvidas",
        "question": "Quantas pessoas estão envolvidas diretamente na execução desse processo?",
        "options": [
            ("Nenhuma, totalmente automático", 1),
            ("1 pessoa", 2),
            ("2 a 3 pessoas", 3),
            ("4 a 10 pessoas", 5),
            ("Mais de 10 pessoas", 8),
        ],
    },
    {
        "key": "q2",
        "topic": "Frequência de execução",
        "question": "Com que frequência esse processo é executado?",
        "options": [
            ("Uma vez por mês ou menos", 1),
            ("Uma vez por semana", 2),
            ("2 a 3 vezes por semana", 3),
            ("Diariamente", 5),
            ("Várias vezes ao dia", 8),
        ],
    },
    {
        "key": "q3",
        "topic": "Tempo gasto",
        "question": "Quantas horas por semana cada pessoa gasta nesse processo?",
        "options": [
            ("Menos de 1 hora", 1),
            ("De 1 a 3 horas", 2),
            ("De 4 a 8 horas", 3),
            ("De 8 a 24 horas", 5),
            ("Mais de 20 horas", 8),
        ],
    },
    {
        "key": "q4",
        "topic": "Impacto de falha",
        "question": "Qual o impacto se o processo falhar por um dia?",
        "options": [
            ("Nenhum impacto", 1),
            ("Impacto leve", 2),
            ("Impacto moderado", 3),
            ("Impacto alto", 5),
            ("Crítico, paralisa operações", 8),
        ],
    },
    {
        "key": "q5",
        "topic": "Tolerância à interrupção",
        "question": "Por quanto tempo esse processo pode ser interrompido sem afetar a empresa?",
        "options": [
            ("Mais de 1 mês", 1),
            ("Até 2 semanas", 2),
            ("Até 1 semana", 3),
            ("Até 2 dias", 5),
            ("Nem por 1 dia", 8),
        ],
    },
    {
        "key": "q6",
        "topic": "Padronização",
        "question": "O processo é altamente padronizado ou variável?",
        "options": [
            ("Totalmente padronizado", 1),
            ("Maior parte padronizado", 2),
            ("Metade padronizado e metade variável", 3),
            ("Bastante variável", 5),
            ("Altamente variável e subjetivo", 8),
        ],
    },
    {
        "key": "q7",
        "topic": "Digitalização",
        "question": "Qual o grau de digitalização atual?",
        "options": [
            ("Totalmente digital e estruturado", 1),
            ("Digital, mas com planilhas manuais", 2),
            ("Mistura de digital e papel", 3),
            ("Principalmente em papel", 5),
            ("Nenhuma digitalização", 8),
        ],
    },
    {
        "key": "q8",
        "topic": "Automação atual",
        "question": "Esse processo já possui alguma automação?",
        "options": [
            ("Totalmente automatizado", 1),
            ("Automatizado em partes críticas", 2),
            ("Automatizado em pequenas partes", 3),
            ("Nenhuma automação, mas com intenção", 5),
            ("Nenhuma automação e nenhuma intenção", 8),
        ],
    },
    {
        "key": "q9",
        "topic": "Experiência do cliente",
        "question": "O processo impacta a experiência do cliente?",
        "options": [
            ("Não impacta", 1),
            ("Impacto leve", 2),
            ("Impacto moderado", 3),
            ("Impacto alto", 5),
            ("Impacto crítico", 8),
        ],
    },
    {
        "key": "q10",
        "topic": "Complexidade das decisões",
        "question": "Qual o nível de complexidade das decisões no processo?",
        "options": [
            ("Nenhuma decisão", 1),
            ("Decisões simples e repetitivas", 2),
            ("Decisões com base em regras claras", 3),
            ("Análise subjetiva moderada", 5),
            ("Decisões complexas e subjetivas", 8),
        ],
    },
    {
        "key": "q11",
        "topic": "Erro humano",
        "question": "Qual é a possibilidade de erro humano?",
        "options": [
            ("Nenhum erro ocorre", 1),
            ("Erros raros e de baixo impacto", 2),
            ("Ocorrem ocasionalmente e causam retrabalho", 3),
            ("Erros frequentes, afetam produtividade", 5),
            ("Erros comuns, afetam resultado ou cliente", 8),
        ],
    },
]


def get_conn():
    return psycopg2.connect(**DB_CONFIG)


def init_db():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS responses (
                    id           SERIAL PRIMARY KEY,
                    created_at   TEXT NOT NULL,
                    respondent   TEXT,
                    process_name TEXT,
                    area         TEXT,
                    answers_json TEXT NOT NULL,
                    notes        TEXT,
                    total_score  INTEGER NOT NULL
                )
            """)
        conn.commit()


def score_label(score: int) -> str:
    if score <= 22:
        return "Baixa prioridade"
    if score <= 44:
        return "Média prioridade"
    if score <= 66:
        return "Alta prioridade"
    return "Prioridade crítica"


def load_responses() -> pd.DataFrame:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, created_at, respondent, process_name, area,
                       answers_json, notes, total_score
                  FROM responses
                 ORDER BY id DESC
            """)
            rows = cur.fetchall()

    records = []

    for row in rows:
        rid, created_at, respondent, process_name, area, answers_json, notes, total_score = row
        answers = json.loads(answers_json)

        rec = {
            "ID": rid,
            "Data/Hora": created_at,
            "Respondente": respondent or "",
            "Processo": process_name or "",
            "Área": area or "",
            "Observação": notes or "",
            "Pontuação Total": total_score,
            "Classificação": score_label(total_score),
        }

        for q in QUESTIONS:
            a = answers.get(q["key"], {})
            rec[f'{q["key"]} - {q["topic"]}'] = a.get("answer", "")
            rec[f'{q["key"]} - Peso'] = a.get("weight", 0)

        records.append(rec)

    return pd.DataFrame(records)


def get_response_by_id(response_id: int):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, created_at, respondent, process_name, area,
                       answers_json, notes, total_score
                  FROM responses
                 WHERE id = %s
            """, (response_id,))
            row = cur.fetchone()

    if not row:
        return None

    rid, created_at, respondent, process_name, area, answers_json, notes, total_score = row

    return {
        "id": rid,
        "created_at": created_at,
        "respondent": respondent or "",
        "process_name": process_name or "",
        "area": area or "",
        "answers": json.loads(answers_json),
        "notes": notes or "",
        "total_score": total_score,
    }


def save_response(respondent, process_name, area, answers, notes, response_id=None):
    total_score = sum(int(v["weight"]) for v in answers.values())
    payload = json.dumps(answers, ensure_ascii=False)

    with get_conn() as conn:
        with conn.cursor() as cur:
            if response_id:
                cur.execute("""
                    UPDATE responses
                       SET respondent   = %s,
                           process_name = %s,
                           area         = %s,
                           answers_json = %s,
                           notes        = %s,
                           total_score  = %s
                     WHERE id = %s
                """, (
                    respondent,
                    process_name,
                    area,
                    payload,
                    notes,
                    total_score,
                    response_id,
                ))
            else:
                cur.execute("""
                    INSERT INTO responses
                        (created_at, respondent, process_name, area, answers_json, notes, total_score)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (
                    datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                    respondent,
                    process_name,
                    area,
                    payload,
                    notes,
                    total_score,
                ))

        conn.commit()

    return total_score


def delete_response(response_id: int):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM responses WHERE id = %s", (response_id,))
        conn.commit()


def build_topic_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []

    if df.empty:
        return pd.DataFrame(columns=[
            "Tópico",
            "Pergunta",
            "Média do peso",
            "Maior peso",
            "Menor peso",
            "Resposta mais comum",
            "Quantidade",
        ])

    for q in QUESTIONS:
        weight_col = f'{q["key"]} - Peso'
        answer_col = f'{q["key"]} - {q["topic"]}'

        if weight_col not in df.columns:
            continue

        mode = df[answer_col].mode()

        rows.append({
            "Tópico": q["topic"],
            "Pergunta": q["question"],
            "Média do peso": round(float(df[weight_col].mean()), 2),
            "Maior peso": int(df[weight_col].max()),
            "Menor peso": int(df[weight_col].min()),
            "Resposta mais comum": mode.iloc[0] if not mode.empty else "",
            "Quantidade": int(df[weight_col].count()),
        })

    return pd.DataFrame(rows)


def build_excel(df: pd.DataFrame) -> BytesIO:
    output = BytesIO()
    resumo = build_topic_summary(df)

    ranking_cols = [
        "ID",
        "Data/Hora",
        "Respondente",
        "Processo",
        "Área",
        "Pontuação Total",
        "Classificação",
    ]

    ranking = (
        df[ranking_cols].sort_values("Pontuação Total", ascending=False)
        if not df.empty
        else pd.DataFrame(columns=ranking_cols)
    )

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Respostas")
        resumo.to_excel(writer, index=False, sheet_name="Resumo por Topico")
        ranking.to_excel(writer, index=False, sheet_name="Ranking")

    output.seek(0)
    return output


def render_header():
    logo_html = ""

    try:
        with open(LOGO_PATH, "rb") as image_file:
            encoded = base64.b64encode(image_file.read()).decode()

        logo_html = f'<img class="app-logo" src="data:image/png;base64,{encoded}">'
    except Exception:
        logo_html = ""

    st.markdown(f"""
    <div class="app-header">
        <div>
            <div class="app-title">PDIA</div>
            <p class="app-subtitle">
                Diagnóstico de Processos para Automação.<br>
                Avalie processos, identifique prioridades e gere análises executivas.
            </p>
        </div>
        <div>
            {logo_html}
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_question_select(i, q, prefix, default_index=None):
    st.markdown(f"""
    <div class="diagnostic-item">
        <div class="diagnostic-number">{i}</div>
        <div class="diagnostic-content">
            <div class="diagnostic-topic">{q["topic"]}</div>
            <div class="diagnostic-question">{q["question"]}</div>
    """, unsafe_allow_html=True)

    labels = ["Selecione uma opção"] + [
        f"{text}  ·  peso {weight}" for text, weight in q["options"]
    ]

    select_index = 0 if default_index is None else default_index + 1

    selected = st.selectbox(
        label=f"Resposta da pergunta {i}",
        options=labels,
        index=select_index,
        key=f"{prefix}_{q['key']}",
        label_visibility="collapsed",
    )

    st.markdown("""
        </div>
    </div>
    """, unsafe_allow_html=True)

    if selected == "Selecione uma opção":
        answer_text, weight = "", 0
    else:
        idx = labels.index(selected) - 1
        answer_text, weight = q["options"][idx]

    return {
        "topic": q["topic"],
        "question": q["question"],
        "answer": answer_text,
        "weight": weight,
    }

try:
    init_db()
    df = load_responses()
except Exception as e:
    st.error("Não foi possível conectar ao banco de dados PostgreSQL.")
    st.code(str(e))
    st.stop()


render_header()


with st.sidebar:
    st.markdown("### Navegação")

    menu = st.radio(
        "Menu",
        [
            "Responder formulário",
            "Respostas e análise",
            "Editar/Excluir respostas",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        "<p class='small-muted'>Sistema de diagnóstico para priorização de processos com potencial de automação.</p>",
        unsafe_allow_html=True,
    )


if menu == "Responder formulário":
    st.markdown("## Nova resposta")
    st.markdown(
        "<p class='small-muted'>Preencha os dados do processo e responda às perguntas abaixo.</p>",
        unsafe_allow_html=True,
    )

    with st.form("pdia_form"):
        st.markdown("### Identificação")

        col1, col2, col3 = st.columns(3)

        with col1:
            respondent = st.text_input(
                "Nome do respondente",
                placeholder="Digite o nome do respondente"
            )

        with col2:
            process_name = st.text_input(
                "Nome do processo",
                placeholder="Digite o nome do processo"
            )

        with col3:
            area = st.text_input(
                "Área / Departamento",
                placeholder="Digite a área ou departamento"
            )

        st.markdown("---")
        st.markdown("### Diagnóstico")

        answers = {}

        for i, q in enumerate(QUESTIONS, start=1):
            answer = render_question_select(i, q, prefix="new")
            answers[q["key"]] = answer

        st.markdown("---")

        notes = st.text_area(
            "Como você imagina esse processo automatizado?",
            placeholder="Descreva como a automação funcionaria, quais etapas seriam eliminadas e quais sistemas poderiam ser integrados.",
            height=130,
        )

        submitted = st.form_submit_button("Enviar resposta")


    if submitted:
        missing_answers = [
            q["topic"]
            for q in QUESTIONS
            if answers[q["key"]]["weight"] == 0
        ]

        if missing_answers:
            st.warning("Responda todas as perguntas do diagnóstico antes de enviar.")
        else:
            total = save_response(
                respondent=respondent,
                process_name=process_name,
                area=area,
                answers=answers,
                notes=notes,
            )

            st.success(f"Resposta salva com sucesso. Pontuação total: {total} — {score_label(total)}")
            st.rerun()


elif menu == "Respostas e análise":
    st.markdown("## Respostas e análise")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total de respostas", len(df))
    c2.metric(
        "Média geral",
        round(float(df["Pontuação Total"].mean()), 2) if not df.empty else 0,
    )
    c3.metric(
        "Maior pontuação",
        int(df["Pontuação Total"].max()) if not df.empty else 0,
    )
    c4.metric(
        "Processos críticos",
        int((df["Classificação"] == "Prioridade crítica").sum()) if not df.empty else 0,
    )

    st.markdown("---")

    if df.empty:
        st.info("Ainda não há respostas cadastradas.")
    else:
        st.markdown("### Base de respostas")
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("---")

        resumo = build_topic_summary(df)

        col_a, col_b = st.columns([1, 1])

        with col_a:
            st.markdown("### Média por tópico")
            st.dataframe(resumo, use_container_width=True, hide_index=True)

        with col_b:
            st.markdown("### Gráfico de média por tópico")
            chart_data = resumo.set_index("Tópico")["Média do peso"]
            st.bar_chart(chart_data)

        st.markdown("---")
        st.markdown("### Ranking de processos")

        ranking_cols = [
            "ID",
            "Processo",
            "Área",
            "Respondente",
            "Pontuação Total",
            "Classificação",
            "Observação",
        ]

        ranking = df[ranking_cols].sort_values("Pontuação Total", ascending=False)

        st.dataframe(
            ranking,
            use_container_width=True,
            hide_index=True,
        )

        excel_file = build_excel(df)

        st.download_button(
            label="Exportar para Excel",
            data=excel_file,
            file_name="respostas_pdia.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )


elif menu == "Editar/Excluir respostas":
    st.markdown("## Editar ou excluir respostas")

    if df.empty:
        st.info("Ainda não há respostas para editar ou excluir.")
    else:
        selected_id = st.selectbox(
            "Selecione o ID da resposta",
            df["ID"].tolist(),
        )

        data = get_response_by_id(int(selected_id))

        if data:
            st.markdown(
                f"<p class='small-muted'>Resposta criada em: {data['created_at']}</p>",
                unsafe_allow_html=True,
            )

            with st.form("edit_form"):
                st.markdown("### Identificação")

                col1, col2, col3 = st.columns(3)

                with col1:
                    respondent = st.text_input(
                        "Nome do respondente",
                        value=data["respondent"],
                        placeholder="Digite o nome do respondente"
                    )

                with col2:
                    process_name = st.text_input(
                        "Nome do processo",
                        value=data["process_name"],
                        placeholder="Digite o nome do processo"
                    )

                with col3:
                    area = st.text_input(
                        "Área / Departamento",
                        value=data["area"],
                        placeholder="Digite a área ou departamento"
                    )

                st.markdown("---")
                st.markdown("### Diagnóstico")

                answers = {}

                for i, q in enumerate(QUESTIONS, start=1):
                    options = q["options"]

                    current_answer = data["answers"].get(q["key"], {}).get(
                        "answer",
                        options[0][0],
                    )

                    default_index = next(
                        (idx for idx, item in enumerate(options) if item[0] == current_answer),
                        0,
                    )

                    answer = render_question_select(
                        i=i,
                        q=q,
                        prefix=f"edit_{selected_id}",
                        default_index=default_index,
                    )

                    answers[q["key"]] = answer

                notes = st.text_area(
                    "Descrição da automação imaginada",
                    value=data["notes"],
                    height=130,
                )

                save_btn = st.form_submit_button("Salvar alterações")

                st.markdown("</div>", unsafe_allow_html=True)

            if save_btn:
                total = save_response(
                    respondent=respondent,
                    process_name=process_name,
                    area=area,
                    answers=answers,
                    notes=notes,
                    response_id=int(selected_id),
                )

                st.success(f"Resposta atualizada. Nova pontuação: {total} — {score_label(total)}")
                st.rerun()

            st.markdown("---")

            if st.button("Excluir esta resposta"):
                delete_response(int(selected_id))
                st.success("Resposta excluída com sucesso.")
                st.rerun()