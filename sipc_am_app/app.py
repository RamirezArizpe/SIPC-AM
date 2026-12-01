import os
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
import streamlit as st

from src.styles import apply_institutional_styles, render_header, render_footer
from src.analytics_data import (
    ENTIDADES_CONFIG,
    ENASCI_2022_NACIONAL,
    get_conapo_series,
    get_sidecu_centers,
)
from src.oracle_voz import OracleVozEngine, transcribir_audio_whisper, UMBRAL_CONFIANZA

st.set_page_config(
    page_title="SIPC-AM | Sistema Inteligente para el Cuidado del Adulto Mayor",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_institutional_styles()

@st.cache_resource
def get_engine():
    return OracleVozEngine(db_path="data/sipc_am_eventos.db")

engine = get_engine()

# --- BARRA LATERAL DE NAVEGACIÓN ---
with st.sidebar:
    st.markdown("### SIPC-AM · SNPC México")
    st.caption("Sistema Nacional y Progresivo de Cuidados · DIF / Secretaría de las Mujeres")
    st.markdown("---")
    vista = st.radio(
        "Módulos del Sistema",
        [
            "1. Panorama Territorial (Panorama-AM)",
            "2. Asistente Cognitivo (ORACLE Voz)",
            "3. Bitácora Operativa y Despacho (SIRAG-D)",
            "4. Gobernanza Ética, Modelo y Negocio",
        ],
    )
    st.markdown("---")
    st.markdown("**Reglas Metodológicas Activas**")
    st.markdown("- **RNF-CC01:** Ruteo operativo, sin diagnóstico clínico.")
    st.markdown("- **RNF01:** ENASIC 2022 solo a escala nacional.")
    st.markdown("- **Temporalidad:** Serie histórica (≤2019) separada de proyecciones (≥2020).")

# ==============================================================================
# VISTA 1: PANORAMA TERRITORIAL Y DEMOGRÁFICO (PANORAMA-AM)
# ==============================================================================
if vista == "1. Panorama Territorial (Panorama-AM)":
    render_header(
        "Panorama-AM · Monitoreo Demográfico e Infraestructura de Cuidados",
        "Integración territorial CONAPO (1970–2070), SIDECU (104,326 centros) y referencia nacional ENASIC 2022"
    )

    # Filtros superiores
    col_f1, col_f2, col_f3 = st.columns([1.2, 1.2, 1.2])
    with col_f1:
        entidad_sel = st.selectbox(
            "Entidad Federativa",
            list(ENTIDADES_CONFIG.keys()),
            index=0
        )
    with col_f2:
        anio_sel = st.slider("Año de Consulta (CONAPO)", min_value=1970, max_value=2070, value=2026)
    with col_f3:
        grupo_sel = st.selectbox(
            "Grupo Etario de Análisis",
            ["Todos (60 años y más)", "60-69 años", "70-79 años", "80 años y más"]
        )

    df_conapo = get_conapo_series(entidad_sel)
    fila_anio = df_conapo[df_conapo["anio"] == anio_sel].iloc[0]
    fila_2070 = df_conapo[df_conapo["anio"] == 2070].iloc[0]

    # KPIs Principales
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        val_pob = fila_anio["poblacion_60_mas"] if grupo_sel == "Todos (60 años y más)" else fila_anio[grupo_sel]
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Población Objetivo ({anio_sel})</div>
                <div class="kpi-value">{val_pob/1e6:.2f} M</div>
                <div class="kpi-sub">{entidad_sel} · {fila_anio['periodo']}</div>
            </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Peso Relativo 60+ ({anio_sel})</div>
                <div class="kpi-value">{fila_anio['pct_60_mas']:.2f}%</div>
                <div class="kpi-sub">Proyección 2070: {fila_2070['pct_60_mas']:.2f}% ({fila_2070['poblacion_60_mas']/1e6:.1f}M)</div>
            </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Subgrupo 80 años y más</div>
                <div class="kpi-value">{fila_anio['pct_80_en_60_mas']:.2f}%</div>
                <div class="kpi-sub">Del total 60+ (pasa de 14.87% en 2019 a 28.77% en 2070)</div>
            </div>
        """, unsafe_allow_html=True)
    with k4:
        centros_num = ENTIDADES_CONFIG[entidad_sel]["sidecu"]
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Centros Públicos SIDECU</div>
                <div class="kpi-value">{centros_num:,}</div>
                <div class="kpi-sub">17 instituciones · Contar inmuebles no mide capacidad efectiva</div>
            </div>
        """, unsafe_allow_html=True)

    # Bloque ENASIC 2022 con restricción geográfica RNF01
    st.markdown("#### Referencia Exclusivamente Nacional (ENASIC 2022)")
    if entidad_sel != "Nacional":
        st.warning(
            f"**Restricción Metodológica (RNF01):** Ha seleccionado **{entidad_sel}**. "
            "La Encuesta Nacional para el Sistema de Cuidados (ENASIC 2022) posee representatividad muestral "
            "estrictamente nacional; está prohibido desagregar o imputar sus tasas a entidades o municipios. "
            "A continuación se muestran exclusivamente los indicadores agregados nacionales:"
        )

    st.markdown(f"""
        <div class="enasic-box">
            <div class="enasic-title">Edad ≠ Dependencia Funcional (Enfoque OMS · Escala Nacional ENASIC 2022)</div>
            <p style="margin:0.2rem 0;">
                <strong>Población 60+ con discapacidad o dependencia:</strong> {ENASCI_2022_NACIONAL['pob_60_dependencia']} de {ENASCI_2022_NACIONAL['pob_60_mas_encuesta']} ({ENASCI_2022_NACIONAL['reciben_cuidados_pct']}).<br>
                <strong>Brecha de género en cuidados informales:</strong> {ENASCI_2022_NACIONAL['cuidadoras_totales']} — {ENASCI_2022_NACIONAL['cuidadoras_mujeres']} frente a {ENASCI_2022_NACIONAL['cuidadores_hombres']}.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Gráficas demográficas
    g1, g2 = st.columns([1.35, 1.0])
    with g1:
        st.markdown(f"**Evolución Demográfica 60+ ({entidad_sel}, 1970–2070)**")
        fig_evol = px.line(
            df_conapo,
            x="anio",
            y="poblacion_60_mas",
            color="periodo",
            color_discrete_map={
                "Conciliación Histórica (1970–2019)": "#111827",
                "Proyección Demográfica (2020–2070)": "#1E3A8A",
            },
            labels={"anio": "Año", "poblacion_60_mas": "Personas de 60 años y más", "periodo": "Serie"},
        )
        fig_evol.add_vline(x=2019.5, line_dash="dash", line_color="#991B1B", annotation_text="Corte 2019 / Proyección 2020")
        fig_evol.add_vline(x=anio_sel, line_dash="dot", line_color="#4B5563")
        fig_evol.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            margin=dict(l=20, r=20, t=30, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
        )
        st.plotly_chart(fig_evol, use_container_width=True)

    with g2:
        st.markdown(f"**Composición Etaria Interna ({entidad_sel})**")
        df_comp = df_conapo[df_conapo["anio"].isin([1970, 2019, anio_sel, 2050, 2070])].drop_duplicates("anio")
        df_melt = df_comp.melt(
            id_vars=["anio"],
            value_vars=["60-69 años", "70-79 años", "80 años y más"],
            var_name="Grupo",
            value_name="Poblacion"
        )
        df_melt["anio_str"] = df_melt["anio"].astype(str)
        fig_comp = px.bar(
            df_melt,
            x="anio_str",
            y="Poblacion",
            color="Grupo",
            color_discrete_sequence=["#93C5FD", "#2563EB", "#1E3A8A"],
            labels={"anio_str": "Año", "Poblacion": "Población", "Grupo": "Grupo Etario"},
        )
        fig_comp.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            margin=dict(l=20, r=20, t=30, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
        )
        st.plotly_chart(fig_comp, use_container_width=True)

    # Mapa georreferenciado SIDECU y detección de anomalías localizadas
    st.markdown("#### Mapa de Oferta Pública (SIDECU) y Detección de Anomalías Localizadas")
    st.caption("Diseñado para evitar el 'espejismo del promedio' mediante alertas focalizadas por clúster territorial (Incidente Crítico PM2.5 / Ozono).")

    df_map = get_sidecu_centers(entidad_sel)
    cfg = ENTIDADES_CONFIG[entidad_sel]
    m = folium.Map(location=[cfg["lat"], cfg["lon"]], zoom_start=cfg["zoom"], tiles="CartoDB positron")

    for _, row in df_map.iterrows():
        color_marker = "red" if row["anomalia"] else "darkblue"
        popup_html = (
            f"<b>{row['nombre']}</b><br>"
            f"Institución: {row['institucion']}<br>"
            f"Estado operativo: {row['detalle_anomalia']}"
        )
        folium.Marker(
            location=[row["lat"], row["lon"]],
            popup=folium.Popup(popup_html, max_width=280),
            tooltip=f"{row['nombre']} ({'ANOMALÍA ACTIVA' if row['anomalia'] else 'Normal'})",
            icon=folium.Icon(color=color_marker, icon="info-sign")
        ).add_to(m)

    col_m1, col_m2 = st.columns([1.6, 1.0])
    with col_m1:
        st_folium(m, width=None, height=380)
    with col_m2:
        st.markdown("**Alertas de Anomalía Localizada Activas**")
        anomalias = df_map[df_map["anomalia"]]
        if anomalias.empty:
            st.info("Sin anomalías críticas registradas en esta selección.")
        else:
            for _, a in anomalias.iterrows():
                st.error(f"**{a['nombre']}** ({a['entidad']}): {a['detalle_anomalia']}")

    render_footer()

# ==============================================================================
# VISTA 2: ASISTENTE COGNITIVO ORACLE VOZ (TEXTO Y AUDIO)
# ==============================================================================
elif vista == "2. Asistente Cognitivo (ORACLE Voz)":
    render_header(
        "ORACLE Voz · Asistente Cognitivo de Ruteo Operativo",
        "Transcripción Whisper tiny (es) -> Clasificación Multiclase (6 intenciones) -> Extracción Léxica -> Prioridad Operativa"
    )

    # Contexto Operativo Editable
    st.markdown("#### 1. Contexto Operativo de la Persona Usuaria")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        usuario_id = st.text_input("ID Usuario (Anonimizado)", value="USR_0245")
    with c2:
        zona = st.selectbox("Zona / Alcaldía", ["Coyoacán", "Iztapalapa", "Oaxaca Centro", "Mérida", "Chalco"])
    with c3:
        nivel_dep = st.selectbox("Nivel de Dependencia", ["alta", "media", "baja"], index=0)
    with c4:
        cuidador_disp = st.selectbox("¿Cuidador Disponible?", [False, True], index=0)
    with c5:
        servicio_prog = st.selectbox("¿Servicio Programado?", [True, False], index=0)

    contexto = {
        "usuario_id": usuario_id,
        "zona": zona,
        "nivel_dependencia": nivel_dep,
        "cuidador_disponible": cuidador_disp,
        "servicio_programado": servicio_prog,
    }

    st.markdown("#### 2. Captura Multimodal de Solicitud")
    tab_texto, tab_voz = st.tabs(["Entrada por Texto", "Entrada por Voz (Audio / Micrófono)"])

    evento_generado = None

    with tab_texto:
        st.markdown("**Pruebas rápidas de validación operativa:**")
        b1, b2, b3, b4, b5 = st.columns(5)
        ejemplos_txt = [
            "Me caí y no puedo levantarme",
            "Mi cuidadora no llegó y necesito ayuda hoy",
            "A qué hora viene la enfermera mañana",
            "Me siento mareado y me falta el aire",
            "Quiero reprogramar la cita del jueves",
        ]
        if "mensaje_oracle" not in st.session_state:
            st.session_state["mensaje_oracle"] = ejemplos_txt[1]

        if b1.button("Caída / Emergencia", use_container_width=True):
            st.session_state["mensaje_oracle"] = ejemplos_txt[0]
        if b2.button("Ausencia Cuidador", use_container_width=True):
            st.session_state["mensaje_oracle"] = ejemplos_txt[1]
        if b3.button("Consulta Horario", use_container_width=True):
            st.session_state["mensaje_oracle"] = ejemplos_txt[2]
        if b4.button("Malestar / Aire", use_container_width=True):
            st.session_state["mensaje_oracle"] = ejemplos_txt[3]
        if b5.button("Reprogramar Cita", use_container_width=True):
            st.session_state["mensaje_oracle"] = ejemplos_txt[4]

        texto_input = st.text_area(
            "Mensaje de la persona mayor o cuidadora:",
            value=st.session_state["mensaje_oracle"],
            height=90
        )
        if st.button("Procesar Mensaje de Texto", type="primary"):
            if texto_input.strip():
                evento_generado = engine.procesar_y_guardar(texto_input, contexto, canal="texto")
            else:
                st.warning("Ingrese un mensaje válido antes de procesar.")

    with tab_voz:
        st.markdown("Suba un archivo de audio (`.wav`, `.mp3`, `.ogg`, `.m4a`) o grabe directamente desde el navegador:")
        col_v1, col_v2 = st.columns(2)
        with col_v1:
            audio_file = st.file_uploader("Subir archivo de audio", type=["wav", "mp3", "ogg", "m4a"])
        with col_v2:
            audio_mic = st.audio_input("Grabar mensaje de voz") if hasattr(st, "audio_input") else None

        audio_source = audio_mic if audio_mic is not None else audio_file
        if st.button("Transcribir con Whisper tiny y Clasificar", type="primary"):
            if audio_source is not None:
                with st.spinner("Transcribiendo audio en español con Whisper tiny..."):
                    ext = os.path.splitext(getattr(audio_source, "name", "grabacion.wav"))[1] or ".wav"
                    transcripcion = transcribir_audio_whisper(audio_source.read(), extension=ext)
                if transcripcion:
                    st.success(f"**Transcripción Whisper:** {transcripcion}")
                    evento_generado = engine.procesar_y_guardar(transcripcion, contexto, canal="voz")
                else:
                    st.error("No se detectó voz inteligible en el archivo proporcionado.")
            else:
                st.warning("Seleccione un archivo de audio o grabe un mensaje primero.")

    # Resultado de Inferencia
    if evento_generado is not None:
        st.markdown("---")
        st.markdown("#### 3. Resultado de Clasificación y Ruteo Operativo")

        if evento_generado["requiere_revision"] == 1:
            st.error(
                f"**REVISIÓN HUMANA OBLIGATORIA ACTIVADA** — Confianza Softmax: `{evento_generado['confianza']:.4f}` "
                f"(Umbral operativo: `{UMBRAL_CONFIANZA}`) o activación de Red de Seguridad."
            )

        r1, r2, r3, r4 = st.columns(4)
        with r1:
            st.metric("Intención Clasificada", evento_generado["intencion"])
        with r2:
            st.metric("Confianza Softmax", f"{evento_generado['confianza']:.4f}")
        with r3:
            prio = evento_generado["prioridad"]
            badge_cls = "badge-alta" if prio == "ALTA" else ("badge-media" if prio == "MEDIA" else "badge-baja")
            st.markdown(f"**Prioridad Operativa**<br><span class='{badge_cls}'>{prio}</span>", unsafe_allow_html=True)
        with r4:
            st.metric("Persistencia SQLite", "Guardado OK")

        st.caption(f"Criterio aplicado: {evento_generado['motivo_prioridad']} · Motor: {evento_generado['motor']}")

        col_res1, col_res2 = st.columns(2)
        with col_res1:
            st.markdown("**Distribución de Probabilidades (Softmax 6 Clases)**")
            df_rank = pd.DataFrame(evento_generado["ranking"])
            fig_rank = px.bar(
                df_rank,
                x="probabilidad",
                y="intencion",
                orientation="h",
                color_discrete_sequence=["#1E3A8A"],
                labels={"probabilidad": "Probabilidad", "intencion": "Clase"}
            )
            fig_rank.update_layout(
                yaxis=dict(autorange="reversed"),
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                height=260,
                margin=dict(l=10, r=10, t=10, b=10)
            )
            st.plotly_chart(fig_rank, use_container_width=True)

        with col_res2:
            st.markdown("**Evento Estructurado JSON (`eventos_cuidado`)**")
            evento_json_view = {k: v for k, v in evento_generado.items() if k not in ["ranking", "motor"]}
            st.json(evento_json_view)

    render_footer()

# ==============================================================================
# VISTA 3: BITÁCORA OPERATIVA SQLITE Y COLA DE DESPACHO (SIRAG-D)
# ==============================================================================
elif vista == "3. Bitácora Operativa y Despacho (SIRAG-D)":
    render_header(
        "Bitácora Operativa SQLite y Cola de Despacho para Simulación (SIRAG-D)",
        "Persistencia en data/sipc_am_eventos.db, matriz Intención × Prioridad y exportación interoperable"
    )

    df_eventos = engine.cargar_eventos_df()

    # Filtros
    f1, f2 = st.columns(2)
    with f1:
        filtro_prio = st.multiselect(
            "Filtrar por Prioridad Operativa",
            ["ALTA", "MEDIA", "BAJA"],
            default=["ALTA", "MEDIA", "BAJA"]
        )
    with f2:
        filtro_rev = st.selectbox(
            "Filtrar por Revisión Humana",
            ["Todos", "Solo Requiere Revisión (1)", "Automáticos (0)"]
        )

    df_filtrado = df_eventos[df_eventos["prioridad"].isin(filtro_prio)].copy()
    if filtro_rev == "Solo Requiere Revisión (1)":
        df_filtrado = df_filtrado[df_filtrado["requiere_revision"] == 1]
    elif filtro_rev == "Automáticos (0)":
        df_filtrado = df_filtrado[df_filtrado["requiere_revision"] == 0]

    st.markdown(f"**Registros en Base de Datos (`eventos_cuidado`):** {len(df_filtrado)} eventos mostrados")
    st.dataframe(
        df_filtrado[[
            "evento_id", "usuario_id", "fecha_hora", "canal", "texto_original",
            "intencion", "confianza", "requiere_revision", "prioridad", "zona", "estado"
        ]],
        use_container_width=True,
        hide_index=True
    )

    # Matriz Intención x Prioridad y Cola SIRAG-D
    c_mat, c_sim = st.columns(2)
    with c_mat:
        st.markdown("#### Matriz Resumen: Intención × Prioridad")
        if not df_eventos.empty:
            ct = pd.crosstab(df_eventos["intencion"], df_eventos["prioridad"], margins=True, margins_name="Total")
            st.dataframe(ct, use_container_width=True)

    with c_sim:
        st.markdown("#### Cola de Despacho `SIRAG-D` (Prioridad ALTA)")
        df_alta = df_eventos[df_eventos["prioridad"] == "ALTA"]
        solicitudes_sim = [
            {
                "evento_id": r["evento_id"],
                "usuario_id": r["usuario_id"],
                "zona": r["zona"],
                "prioridad_numerica": 3,
                "tipo_demanda": r["intencion"],
                "fecha_hora": r["fecha_hora"],
            }
            for _, r in df_alta.iterrows()
        ]
        st.caption(f"Solicitudes críticas listas para optimización de rutas y personal: **{len(solicitudes_sim)}**")
        st.json(solicitudes_sim[:5])

    # Exportación CSV y JSON
    st.markdown("#### Exportación de Datos Interoperables (RF-CC05)")
    d1, d2 = st.columns(2)
    with d1:
        csv_data = df_eventos.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="Descargar eventos_cuidado.csv",
            data=csv_data,
            file_name="eventos_cuidado.csv",
            mime="text/csv",
            use_container_width=True
        )
    with d2:
        json_data = df_eventos.to_json(orient="records", force_ascii=False, indent=2).encode("utf-8")
        st.download_button(
            label="Descargar eventos_cuidado.json",
            data=json_data,
            file_name="eventos_cuidado.json",
            mime="application/json",
            use_container_width=True
        )

    render_footer()

# ==============================================================================
# VISTA 4: GOBERNANZA ÉTICA, MÉTRICAS DEL MODELO Y PLAN DE NEGOCIO
# ==============================================================================
elif vista == "4. Gobernanza Ética, Modelo y Negocio":
    render_header(
        "Gobernanza Ética, Auditoría del Clasificador y Viabilidad Financiera",
        "Transparencia algorítmica, mitigación de sesgos sociolingüísticos y modelo financiero a 5 años"
    )

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        st.markdown("#### Ficha Técnica del Pipeline Cognitivo (`ORACLE Voz`)")
        st.markdown("""
        - **Etapa Acústica (STT):** OpenAI Whisper `tiny` (72.1 MB, idioma forzado `es`, decodificación `ffmpeg`).
        - **Vectorización:** `TextVectorization` (5,000 tokens, secuencia fija de 30 tokens).
        - **Arquitectura Neuronal:** `Embedding(5000, 64)` -> `GlobalAveragePooling1D` -> `Dense(64, ReLU)` -> `Dropout(0.30)` -> `Dense(6, Softmax)`.
        - **Parámetros Entrenables:** `324,550` parámetros (optimizador Adam, pérdida `sparse_categorical_crossentropy`).
        - **Mecanismo de Salvaguarda:** Umbral de confianza `0.70` + Red de Seguridad léxica con revisión humana obligatoria.
        """)

    with col_t2:
        st.markdown("#### Auditoría de Generalización (Honestidad Algorítmica)")
        df_audit = pd.DataFrame({
            "Protocolo de Evaluación": [
                "Partición Aleatoria 80/20 (Corpus Sintético)",
                "Frases Base No Vistas (GroupShuffleSplit)",
                "45 Mensajes Nuevos Escritos a Mano",
                "Urgencias Cubiertas (Pipeline + Red Seguridad)"
            ],
            "Exactitud / Cobertura": ["100.0%", "57.5%", "53.3% (IC 95%: 39–67%)", "100.0% (12/12 casos)"],
            "Diagnóstico Técnico": [
                "Inflado por plantillas compartidas entre train y test.",
                "Caída esperada al eliminar fuga de plantillas.",
                "Empata con Regresión Logística TF-IDF (53.3%); falla en negaciones.",
                "Mitiga falsos negativos críticos enviando alertas a operador humano."
            ]
        })
        st.dataframe(df_audit, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("#### Resumen Ejecutivo del Plan de Negocios y Evaluación Financiera (MXN)")

    f1, f2, f3, f4 = st.columns(4)
    with f1:
        st.markdown("""
            <div class="kpi-card">
                <div class="kpi-label">Inversión Inicial (Año 0)</div>
                <div class="kpi-value">$3.65 M</div>
                <div class="kpi-sub">Desarrollo 8 meses ($3,652,000 MXN)</div>
            </div>
        """, unsafe_allow_html=True)
    with f2:
        st.markdown("""
            <div class="kpi-card">
                <div class="kpi-label">Financiamiento Máximo</div>
                <div class="kpi-value">$8.91 M</div>
                <div class="kpi-sub">Caso base (Etapa 1 validación: $1.57 M)</div>
            </div>
        """, unsafe_allow_html=True)
    with f3:
        st.markdown("""
            <div class="kpi-card">
                <div class="kpi-label">Punto de Equilibrio</div>
                <div class="kpi-value">$6.80 M</div>
                <div class="kpi-sub">Ingresos anuales (EBITDA positivo en Año 3)</div>
            </div>
        """, unsafe_allow_html=True)
    with f4:
        st.markdown("""
            <div class="kpi-card">
                <div class="kpi-label">Ingresos Año 5 (Base)</div>
                <div class="kpi-value">$16.33 M</div>
                <div class="kpi-sub">EBITDA Año 5: $4.27 M · LTV/CAC B2B: 6.5x</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    **Líneas de Ingreso del Ecosistema (B2G y B2B):**
    1. **Licencia Anual Dashboard Territorial (`Panorama-AM`):** $600,000 MXN/año por entidad federativa (Sistemas DIF / Instancias de las Mujeres).
    2. **Módulo Institucional `ORACLE Voz`:** $350,000 MXN/año como complemento operativo por entidad.
    3. **Diagnósticos Estatales de Cuidados:** $450,000 MXN por proyecto único alineado al SNPC.
    4. **Suscripción SaaS `ORACLE Voz` para Proveedores Privados:** $6,500 MXN/mes por residencia o agencia de cuidado domiciliario (ciclo de venta corto).
    5. **Reportes de Inteligencia de Mercado (Silver Economy):** $35,000 MXN por estudio territorial.
    """)

    render_footer()
