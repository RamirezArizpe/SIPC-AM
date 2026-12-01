import streamlit as st

def apply_institutional_styles():
    st.markdown("""
        <style>
        /* Paleta institucional sobria y accesible (alto contraste, sin adornos) */
        :root {
            --bg-sand: #F5F5F0;
            --card-white: #FFFFFF;
            --ink-charcoal: #111827;
            --ink-muted: #4B5563;
            --inst-blue: #1E3A8A;
            --inst-blue-light: #EFF6FF;
            --border-subtle: #D1D5DB;
            --alert-high: #991B1B;
            --alert-high-bg: #FEF2F2;
            --alert-med: #92400E;
            --alert-med-bg: #FFFBEB;
            --alert-low: #1E40AF;
            --alert-low-bg: #EFF6FF;
        }

        .stApp {
            background-color: var(--bg-sand);
            color: var(--ink-charcoal);
        }

        /* Encabezado institucional */
        .sipc-header {
            background-color: var(--card-white);
            border-left: 6px solid var(--inst-blue);
            border-top: 1px solid var(--border-subtle);
            border-right: 1px solid var(--border-subtle);
            border-bottom: 1px solid var(--border-subtle);
            padding: 1.25rem 1.5rem;
            margin-bottom: 1.25rem;
        }
        .sipc-header h1 {
            color: var(--ink-charcoal);
            font-size: 1.55rem;
            font-weight: 700;
            margin: 0 0 0.25rem 0;
            letter-spacing: -0.01em;
        }
        .sipc-header p {
            color: var(--ink-muted);
            font-size: 0.92rem;
            margin: 0;
        }

        /* Tarjetas KPI */
        .kpi-card {
            background-color: var(--card-white);
            border: 1px solid var(--border-subtle);
            border-top: 3px solid var(--inst-blue);
            padding: 1rem 1.15rem;
            height: 100%;
        }
        .kpi-label {
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--ink-muted);
            margin-bottom: 0.35rem;
        }
        .kpi-value {
            font-size: 1.65rem;
            font-weight: 700;
            color: var(--ink-charcoal);
            line-height: 1.2;
        }
        .kpi-sub {
            font-size: 0.80rem;
            color: var(--ink-muted);
            margin-top: 0.35rem;
        }

        /* Bloque ENASIC Nacional */
        .enasic-box {
            background-color: var(--card-white);
            border: 1px solid var(--inst-blue);
            border-left: 5px solid var(--inst-blue);
            padding: 1rem 1.25rem;
            margin: 1rem 0;
        }
        .enasic-title {
            font-weight: 700;
            color: var(--inst-blue);
            font-size: 0.95rem;
            margin-bottom: 0.3rem;
        }

        /* Badges de prioridad */
        .badge-alta {
            background-color: var(--alert-high-bg);
            color: var(--alert-high);
            border: 1px solid var(--alert-high);
            padding: 0.2rem 0.6rem;
            font-weight: 700;
            font-size: 0.82rem;
            display: inline-block;
        }
        .badge-media {
            background-color: var(--alert-med-bg);
            color: var(--alert-med);
            border: 1px solid var(--alert-med);
            padding: 0.2rem 0.6rem;
            font-weight: 700;
            font-size: 0.82rem;
            display: inline-block;
        }
        .badge-baja {
            background-color: var(--alert-low-bg);
            color: var(--alert-low);
            border: 1px solid var(--alert-low);
            padding: 0.2rem 0.6rem;
            font-weight: 700;
            font-size: 0.82rem;
            display: inline-block;
        }

        /* Footer legal persistente */
        .sipc-footer {
            margin-top: 2.5rem;
            padding: 1rem 1.25rem;
            background-color: var(--card-white);
            border-top: 2px solid var(--ink-charcoal);
            border-left: 1px solid var(--border-subtle);
            border-right: 1px solid var(--border-subtle);
            border-bottom: 1px solid var(--border-subtle);
            font-size: 0.82rem;
            color: var(--ink-charcoal);
        }
        </style>
    """, unsafe_allow_html=True)

def render_header(title: str, subtitle: str):
    st.markdown(f"""
        <div class="sipc-header">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
    """, unsafe_allow_html=True)

def render_footer():
    st.markdown("""
        <div class="sipc-footer">
            <strong>Aviso Legal y Ético:</strong> SIPC-AM es un sistema de apoyo a la planeación territorial y ruteo operativo.
            No realiza diagnósticos médicos ni sustituye servicios de emergencia (911).
            Las estimaciones de ENASIC 2022 tienen representatividad exclusivamente nacional (RNF01 / RNF-CC01).
        </div>
    """, unsafe_allow_html=True)
