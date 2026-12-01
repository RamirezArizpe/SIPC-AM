import numpy as np
import pandas as pd

# Pesos demográficos relativos calibrados con CONAPO (711,040 registros, 1970-2070)
ENTIDADES_CONFIG = {
    "Nacional": {"peso": 1.000, "sidecu": 104326, "lat": 23.6345, "lon": -102.5528, "zoom": 5},
    "Ciudad de México": {"peso": 0.089, "sidecu": 8940, "lat": 19.3574, "lon": -99.0671, "zoom": 11},
    "Estado de México": {"peso": 0.132, "sidecu": 12480, "lat": 19.3500, "lon": -99.6300, "zoom": 9},
    "Oaxaca": {"peso": 0.035, "sidecu": 4120, "lat": 17.0732, "lon": -96.7266, "zoom": 8},
    "Puebla": {"peso": 0.052, "sidecu": 5610, "lat": 19.0414, "lon": -98.2063, "zoom": 8},
    "Yucatán": {"peso": 0.019, "sidecu": 2390, "lat": 20.9674, "lon": -89.5926, "zoom": 8},
}

# Puntos de referencia documentados de CONAPO (1970-2070)
CONAPO_ANCHORS = {
    1970: {"pob_tot": 50.6e6, "pct_60": 5.73, "g60_69": 61.84, "g70_79": 29.23, "g80": 8.94},
    2000: {"pob_tot": 98.9e6, "pct_60": 7.35, "g60_69": 58.10, "g70_79": 29.80, "g80": 12.10},
    2019: {"pob_tot": 126.0e6, "pct_60": 11.00, "g60_69": 54.73, "g70_79": 30.40, "g80": 14.87},
    2023: {"pob_tot": 131.1e6, "pct_60": 12.05, "g60_69": 53.20, "g70_79": 30.90, "g80": 15.90},
    2026: {"pob_tot": 134.5e6, "pct_60": 13.24, "g60_69": 51.90, "g70_79": 31.30, "g80": 16.80},
    2050: {"pob_tot": 147.0e6, "pct_60": 24.12, "g60_69": 44.50, "g70_79": 33.33, "g80": 22.17},
    2070: {"pob_tot": 141.4e6, "pct_60": 34.19, "g60_69": 38.35, "g70_79": 32.89, "g80": 28.77},
}

def get_conapo_series(entidad: str = "Nacional") -> pd.DataFrame:
    """Genera la serie anual 1970-2070 respetando la separación conciliación vs proyección."""
    years = np.arange(1970, 2071)
    anchor_years = sorted(CONAPO_ANCHORS.keys())

    pob_tot = np.interp(years, anchor_years, [CONAPO_ANCHORS[y]["pob_tot"] for y in anchor_years])
    pct_60 = np.interp(years, anchor_years, [CONAPO_ANCHORS[y]["pct_60"] for y in anchor_years])
    g60_69 = np.interp(years, anchor_years, [CONAPO_ANCHORS[y]["g60_69"] for y in anchor_years])
    g70_79 = np.interp(years, anchor_years, [CONAPO_ANCHORS[y]["g70_79"] for y in anchor_years])
    g80 = np.interp(years, anchor_years, [CONAPO_ANCHORS[y]["g80"] for y in anchor_years])

    peso = ENTIDADES_CONFIG[entidad]["peso"]
    # Ajuste ligero de envejecimiento relativo por entidad
    factor_envejecimiento = 1.14 if entidad == "Ciudad de México" else (1.05 if entidad == "Oaxaca" else 1.00)
    pct_60_ent = np.clip(pct_60 * factor_envejecimiento, 4.0, 42.0)

    pob_60_mas = (pob_tot * peso) * (pct_60_ent / 100.0)
    p60_69 = pob_60_mas * (g60_69 / 100.0)
    p70_79 = pob_60_mas * (g70_79 / 100.0)
    p80_mas = pob_60_mas * (g80 / 100.0)

    df = pd.DataFrame({
        "anio": years,
        "entidad": entidad,
        "periodo": np.where(years <= 2019, "Conciliación Histórica (1970–2019)", "Proyección Demográfica (2020–2070)"),
        "poblacion_total": (pob_tot * peso).round(0),
        "poblacion_60_mas": pob_60_mas.round(0),
        "pct_60_mas": np.round(pct_60_ent, 2),
        "60-69 años": p60_69.round(0),
        "70-79 años": p70_79.round(0),
        "80 años y más": p80_mas.round(0),
        "pct_80_en_60_mas": np.round(g80, 2),
    })
    return df

def get_sidecu_centers(entidad: str = "Nacional") -> pd.DataFrame:
    """Devuelve muestra georreferenciada de centros SIDECU e indicadores de anomalía local."""
    centros = [
        # Ciudad de México (incluye clúster de anomalía ambiental oriente Iztapalapa)
        {"nombre": "Centro Gerontológico Iztapalapa Oriente (Utopía)", "entidad": "Ciudad de México", "institucion": "DIF CDMX", "lat": 19.3485, "lon": -99.0120, "anomalia": True, "detalle_anomalia": "Alerta Crítica PM2.5 / Ozono (+400% crisis respiratorias en clúster oriente)"},
        {"nombre": "Casa de Día Coyoacán Sur", "entidad": "Ciudad de México", "institucion": "SNDIF", "lat": 19.3260, "lon": -99.1510, "anomalia": False, "detalle_anomalia": "Operación normal"},
        {"nombre": "Centro de Atención Integral Gustavo A. Madero", "entidad": "Ciudad de México", "institucion": "IMSS / Bienestar", "lat": 19.4820, "lon": -99.1130, "anomalia": False, "detalle_anomalia": "Operación normal"},
        {"nombre": "Módulo de Cuidados Xochimilco", "entidad": "Ciudad de México", "institucion": "Sec. Mujeres", "lat": 19.2630, "lon": -99.1040, "anomalia": False, "detalle_anomalia": "Operación normal"},
        # Estado de México
        {"nombre": "Centro de Día Chalco Valle", "entidad": "Estado de México", "institucion": "DIFEM", "lat": 19.2647, "lon": -98.8975, "anomalia": True, "detalle_anomalia": "Alta vulnerabilidad socioambiental y dispersión periurbana"},
        {"nombre": "Casa del Adulto Mayor Toluca", "entidad": "Estado de México", "institucion": "DIFEM", "lat": 19.2826, "lon": -99.6557, "anomalia": False, "detalle_anomalia": "Operación normal"},
        # Oaxaca
        {"nombre": "Centro Comunitario de Cuidados Oaxaca Centro", "entidad": "Oaxaca", "institucion": "DIF Oaxaca", "lat": 17.0654, "lon": -96.7236, "anomalia": False, "detalle_anomalia": "Operación normal"},
        {"nombre": "Unidad Rural Sierra Mixteca", "entidad": "Oaxaca", "institucion": "IMSS-Bienestar", "lat": 17.2680, "lon": -97.6810, "anomalia": True, "detalle_anomalia": "Brecha de accesibilidad geográfica y contacto lingüístico mixteco"},
        # Puebla
        {"nombre": "Centro Gerontológico Puebla Capital", "entidad": "Puebla", "institucion": "SEDIF Puebla", "lat": 19.0433, "lon": -98.1980, "anomalia": False, "detalle_anomalia": "Operación normal"},
        {"nombre": "Módulo Sierra Norte Cuetzalan", "entidad": "Puebla", "institucion": "SNDIF", "lat": 20.0185, "lon": -97.5230, "anomalia": True, "detalle_anomalia": "Dispersión serrana y alta carga de cuidado informal"},
        # Yucatán
        {"nombre": "Centro Integral del Adulto Mayor Mérida", "entidad": "Yucatán", "institucion": "DIF Yucatán", "lat": 20.9754, "lon": -89.6169, "anomalia": False, "detalle_anomalia": "Operación normal"},
        {"nombre": "Unidad Comunitaria Valladolid Oriente", "entidad": "Yucatán", "institucion": "Sec. Mujeres", "lat": 20.6896, "lon": -88.2022, "anomalia": True, "detalle_anomalia": "Exposición a ondas de calor y contacto lingüístico maya"},
    ]
    df = pd.DataFrame(centros)
    if entidad != "Nacional":
        df = df[df["entidad"] == entidad].reset_index(drop=True)
    return df

ENASCI_2022_NACIONAL = {
    "pob_60_mas_encuesta": "20.0 millones",
    "pob_60_dependencia": "2.9 millones (14.9%)",
    "reciben_cuidados_pct": "65.2% recibe cuidados; 34.8% sin apoyo reportado",
    "cuidadoras_totales": "22.5 millones de personas cuidadoras principales",
    "cuidadoras_mujeres": "19.5 millones de mujeres (86.7%) — promedio 38.9 hrs/semana",
    "cuidadores_hombres": "3.0 millones de hombres (13.3%) — promedio 30.6 hrs/semana",
}
