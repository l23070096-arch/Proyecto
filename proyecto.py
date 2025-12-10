import pandas as pd
import random
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from matplotlib import pyplot as plt

# Zonas oficiales
ZONAS = [
    "Centro-Centro", "Centro-Abajo", "Centro-Arriba",
    "Derecha-Centro", "Derecha-Abajo", "Derecha-Arriba",
    "Izquierda-Centro", "Izquierda-Abajo", "Izquierda-Arriba"
]

# Variables globales
portero = None
tiradores = None
df_resultados = None
df_resumen = None



# Cargar archivo Excel/CSV
def cargar_archivo():
    global portero, tiradores

    ruta = filedialog.askopenfilename(
        title="Selecciona archivo Excel o CSV",
        filetypes=[("Archivos Excel", "*.xlsx"), ("Archivos CSV", "*.csv")]
    )

    if not ruta:
        return

    try:
        df = pd.read_excel(ruta) if ruta.endswith(".xlsx") else pd.read_csv(ruta)

        porteros = df[df["Rol"].str.lower() == "portero"]
        if len(porteros) != 1:
            messagebox.showerror("Error", "Debe haber exactamente UN portero.")
            return

        portero = porteros.iloc[0]

        tiradores = df[df["Rol"].str.lower() == "tirador"]
        if tiradores.empty:
            messagebox.showerror("Error", "Debe haber al menos un tirador.")
            return

        mostrar_jugadores(df)
        messagebox.showinfo("Éxito", "Archivo cargado correctamente.")

    except Exception as e:
        messagebox.showerror("Error", str(e))



# Probabilidad competitiva

def simular_penal(tirador, portero, zona):
    prob_gol = tirador[zona] / 100
    prob_ataja = portero[zona] / 100

    # Fallo natural del tirador
    prob_fallo = 1 - max(prob_gol, prob_ataja)
    tiro = random.random()

    # Fallo por error de ejecución
    if tiro < prob_fallo:
        return "Fallo"

    # Competencia directa
    total = prob_gol + prob_ataja
    tiro_competencia = random.random()

    if tiro_competencia < (prob_gol / total):
        return "Gol"
    else:
        return "Atajado"



# Simular tanda

def simular_tanda():
    global df_resultados, df_resumen

    if portero is None or tiradores is None:
        messagebox.showerror("Error", "Debe cargar un archivo antes.")
        return

    try:
        tiros = int(entry_tiros.get())
    except:
        messagebox.showerror("Error", "Los tiros deben ser un número entero.")
        return

    resultados = []

    for _, t in tiradores.iterrows():
        for _ in range(tiros):
            zona = random.choice(ZONAS)
            res = simular_penal(t, portero, zona)

            resultados.append({
                "Tirador": t["Nombre"],
                "Zona": zona,
                "Resultado": res
            })

    df_resultados = pd.DataFrame(resultados)
    mostrar_resultados(df_resultados)

    # Crear resumen
    df_resumen = generar_resumen()
    mostrar_resumen(df_resumen)
    mostrar_marcador(df_resumen)
    grafica_barras(df_resumen)



# Resumen por tirador

def generar_resumen():
    resumen = df_resultados.copy()
    resumen["Gol"] = resumen["Resultado"].apply(lambda x: 1 if x == "Gol" else 0)
    resumen["Atajado"] = resumen["Resultado"].apply(lambda x: 1 if x == "Atajado" else 0)
    resumen["Fallo"] = resumen["Resultado"].apply(lambda x: 1 if x == "Fallo" else 0)

    df_group = resumen.groupby("Tirador").agg({
        "Gol": "sum",
        "Atajado": "sum",
        "Fallo": "sum"
    })
    df_group["Total"] = df_group["Gol"] + df_group["Atajado"] + df_group["Fallo"]
    df_group["Efectividad (%)"] = (df_group["Gol"] / df_group["Total"]) * 100
    return df_group.reset_index()



# Gráfico de barras

def grafica_barras(df_resumen):
    plt.figure()
    plt.bar(df_resumen["Tirador"], df_resumen["Efectividad (%)"])
    plt.title("Efectividad por tirador")
    plt.xlabel("Tirador")
    plt.ylabel("Efectividad (%)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


# Interfaz mostrar tablas

def mostrar_jugadores(df):
    for row in tabla_jugadores.get_children():
        tabla_jugadores.delete(row)
    for _, fila in df.iterrows():
        tabla_jugadores.insert("", tk.END, values=list(fila))


def mostrar_resultados(df):
    for row in tabla_resultados.get_children():
        tabla_resultados.delete(row)
    for _, fila in df.iterrows():
        tabla_resultados.insert("", tk.END, values=list(fila))


def mostrar_resumen(df):
    for row in tabla_resumen.get_children():
        tabla_resumen.delete(row)
    for _, fila in df.iterrows():
        tabla_resumen.insert("", tk.END, values=list(fila))


def mostrar_marcador(df):
    total_goles = df["Gol"].sum()
    total_atajados = df["Atajado"].sum()
    total_fallos = df["Fallo"].sum()
    marcador = f"Marcador total: {total_goles} Goles | {total_atajados} Atajados | {total_fallos} Fallos"
    lbl_marcador.config(text=marcador)



# Ventana principal

ventana = tk.Tk()
ventana.title("Simulador de Penales")
ventana.geometry("1200x900")


# Botón cargar archivo
btn_cargar = tk.Button(ventana, text="Cargar archivo", command=cargar_archivo)
btn_cargar.pack(pady=10)


# Selección de tiros
frame_tiros = tk.Frame(ventana)
frame_tiros.pack()
tk.Label(frame_tiros, text="Tiros por jugador:").pack(side=tk.LEFT)
entry_tiros = tk.Entry(frame_tiros, width=5)
entry_tiros.insert(0, "5")
entry_tiros.pack(side=tk.LEFT, padx=5)
btn_simular = tk.Button(ventana, text="Simular tanda", command=simular_tanda)
btn_simular.pack(pady=10)


# Tabla jugadores
tk.Label(ventana, text="Jugadores cargados:", font=("Arial", 12, "bold")).pack()
tabla_jugadores = ttk.Treeview(ventana, columns=["Nombre", "Rol"] + ZONAS, show="headings", height=8)
for col in ["Nombre", "Rol"] + ZONAS:
    tabla_jugadores.heading(col, text=col)
    tabla_jugadores.column(col, width=100)
tabla_jugadores.pack(pady=10)


# Tabla resultados
tk.Label(ventana, text="Resultados individuales:", font=("Arial", 12, "bold")).pack()
tabla_resultados = ttk.Treeview(ventana, columns=["Tirador", "Zona", "Resultado"], show="headings", height=10)
for col in ["Tirador", "Zona", "Resultado"]:
    tabla_resultados.heading(col, text=col)
    tabla_resultados.column(col, width=120)
tabla_resultados.pack(pady=10)


# Tabla resumen
tk.Label(ventana, text="Resumen por tirador:", font=("Arial", 12, "bold")).pack()
tabla_resumen = ttk.Treeview(ventana, columns=["Tirador","Gol","Atajado","Fallo","Total","Efectividad (%)"], show="headings", height=6)
for col in ["Tirador","Gol","Atajado","Fallo","Total","Efectividad (%)"]:
    tabla_resumen.heading(col, text=col)
    tabla_resumen.column(col, width=120)
tabla_resumen.pack(pady=10)

lbl_marcador = tk.Label(ventana, text="", font=("Arial", 10, "bold"))
lbl_marcador.pack(pady=5)


ventana.mainloop()

