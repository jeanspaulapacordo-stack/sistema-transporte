import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_gsheets import GSheetsConnection

# --- CONFIGURACIÓN ---
st.set_page_config(page_title="Control Flota Web", layout="wide", page_icon="🚛")

# --- CONEXIÓN CON GOOGLE SHEETS ---
conn = st.connection("gsheets", type=GSheetsConnection)

def cargar_datos():
    # Leemos la hoja de cálculo directamente (sin caché para ver cambios al instante)
    df = conn.read(worksheet="Hoja 1", ttl=0)
    return df

def guardar_datos(nuevo_df):
    # Escribimos en la hoja de cálculo
    conn.update(worksheet="Hoja 1", data=nuevo_df)

# --- MENÚ ---
st.sidebar.title("🚛 Menú 24/7")
opcion = st.sidebar.radio("Ir a:", ["📝 Registrar (Choferes)", "📊 Dashboard (Gerencia)", "📂 Ver Data"])

df = cargar_datos()
# Asegurar formato fecha
df['Fecha'] = pd.to_datetime(df['Fecha']).dt.date

# --- 1. REGISTRO ---
if opcion == "📝 Registrar (Choferes)":
    st.title("📝 Parte Diario - Móvil")
    
    with st.form("form_web"):
        fecha = st.date_input("Fecha")
        placa = st.selectbox("Unidad", ["BLANCO", "ROJO"])
        transportista = st.text_input("Tu Nombre")
        id_viaje = st.text_input("ID Viaje (Ej: V-001)")
        tramo = st.text_input("Ruta del día")
        
        c1, c2, c3 = st.columns(3)
        km = c1.number_input("Km Recorridos", min_value=0.0)
        gls = c2.number_input("Galones", min_value=0.0)
        costo = c3.number_input("Costo Combustible (S/.)", min_value=0.0)
        
        c4, c5, c6 = st.columns(3)
        peajes = c4.number_input("Peajes", min_value=0.0)
        viaticos = c5.number_input("Viáticos", min_value=0.0)
        varios = c6.number_input("Otros Gastos", min_value=0.0)
        ingreso = st.number_input("Ingreso Flete (Opcional)", min_value=0.0)
        
        enviar = st.form_submit_button("🚀 ENVIAR REPORTE")
        
        if enviar:
            if not id_viaje:
                st.error("Falta el ID del Viaje")
            else:
                total = costo + peajes + viaticos + varios
                nuevo_dato = pd.DataFrame([{
                    "Fecha": str(fecha), "ID_Viaje": id_viaje, "Placa": placa, 
                    "Transportista": transportista, "Tramo": tramo, "Km_Dia": km, 
                    "Gls_Dia": gls, "Costo_Comb": costo, "Peajes": peajes, 
                    "Viaticos": viaticos, "Gastos_Varios": varios, 
                    "Total_Gasto_Dia": total, "Ingreso_Flete": ingreso
                }])
                
                # Unir y Guardar
                df_actualizado = pd.concat([df, nuevo_dato], ignore_index=True)
                guardar_datos(df_actualizado)
                st.success("✅ ¡Datos subidos a la Nube!")

# --- 2. DASHBOARD ---
elif opcion == "📊 Dashboard (Gerencia)":
    st.title("📊 Control Gerencial")
    
    col1, col2, col3 = st.columns(3)
    ganancia = df["Ingreso_Flete"].sum() - df["Total_Gasto_Dia"].sum()
    col1.metric("Ingresos", f"S/ {df['Ingreso_Flete'].sum():,.0f}")
    col2.metric("Gastos", f"S/ {df['Total_Gasto_Dia'].sum():,.0f}")
    col3.metric("Utilidad", f"S/ {ganancia:,.0f}")
    
    st.bar_chart(df, x="ID_Viaje", y="Total_Gasto_Dia", color="Placa")

# --- 3. DATA ---
elif opcion == "📂 Ver Data":
    st.dataframe(df)