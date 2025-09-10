# Laboratorio 1 - Procesamiento de datos de sensores
# Autores: 
#   Luis Guillermo Huchaca Hancco - U17211861
#   Jhon Larry Velezmoro Soza - U20202548
# Fecha: 30 de septiembre de 2025

import csv
from datetime import datetime
from pathlib import Path
from funciones import ConvertirAGradosCelsius

# obtener la ruta absoluta del proyecto
ROOT = Path(__file__).resolve().parents[1]

# definir la ruta del archivo CSV
csv_sucio = ROOT / "__DATA" / "datos_sucios_250_v2.csv"

csv_procesado = ROOT / "__DATA" / "Temperaturas_Procesado.csv"

#Numero de filas totales, validas y descartadas
Filas_totales = 0

#Numero de filas validas(las que tienen timestamp y valor correcto)
Filas_Validas = 0

#Numero de filas descartadas por error en timestamp
Descartes_Timestamp = 0

#Numero de filas descartadas por error en valor
Descartes_valor = 0

#Temperatura minima, maxima y promedio
temp_min = 0

#Temperatura maxima
temp_max = 0

#suma de temperaturas para calcular el promedio
temp_sum = 0

#Total de alertas
Alertas = 0

voltajes = []

with open(csv_sucio, "r", encoding="utf-8") as fin, \
    open(csv_procesado, "w", encoding="utf-8", newline="") as fout:
    reader = csv.DictReader(fin,delimiter=';')
    writer = csv.DictWriter(fout,fieldnames=["Timestamp", "Voltaje", "Temp_C", "Alertas"])
    writer.writeheader()    
    voltajes=[]
    for row in reader:
        #Contador de filas totales
        Filas_totales += 1

        #Leer y limpiar datos los espacios en blanco
        ts_raw  = (row.get("timestamp") or "").strip() #toma todos los valores de la columna timestamp
        val_raw = (row.get("value") or "").strip() #toma todos los valores de la columna value
        
        #Remplazamos comas por puntos en los valores
        val_raw = val_raw.replace(",", ".")

        #Si el valor no es un numero, descartamos la fila
        try:
            val = float(val_raw)
        except ValueError:
            Descartes_valor += 1
            continue 

        #validamos el timestamp(Primero intentamos con el formato ISO 8601, si no funciona, probamos con el formato DD/MM/YYYY HH:MM:SS)
        ts_clean = None
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%d/%m/%Y %H:%M:%S"):
            try:
                dt = datetime.strptime(ts_raw, fmt)
                ts_clean = dt.strftime("%Y-%m-%dT%H:%M:%S")
                break
            except ValueError:
                pass

        # Si no se pudo interpretar la fecha, posiblemente tenga caracteres adicionales
        # intentamos extraer la parte relevante
        if ts_clean is None and "T" in ts_raw and len(ts_raw) >= 19:
            try:
                dt = datetime.strptime(ts_raw[:19], "%Y-%m-%dT%H:%M:%S")
                ts_clean = dt.strftime("%Y-%m-%dT%H:%M:%S")
            except ValueError:
                ts_clean = None

        # Si aún no se pudo interpretar la fecha, descartamos la fila
        if ts_clean is None:
            Descartes_Timestamp += 1
            continue
        
        #En este punto ya tenemos un timestamp y un valor validos
        Filas_Validas += 1

        #Convertir voltaje a grados CELSIUS
        grados = ConvertirAGradosCelsius(val)

        if grados >= 40:
            control = "CUIDADO"
            Alertas += 1
        else:
            control = "OK"

        #Vamos guardando la temperatura maxima
        if grados > temp_max:
            temp_max = grados

        #Vamos guardando la temperatura minima
        if grados < temp_min or temp_min == 0:
            temp_min = grados

        #Vamos guardando la suma de temperaturas para calcular el promedio
        temp_sum += grados

        #grabar datos en writer
        writer.writerow({"Timestamp": ts_clean, "Voltaje": f"{val:.2f}", "Temp_C": f"{grados:.2f}" , "Alertas":control})


#Mostramos resumen        
print(f"Filas totales: {Filas_totales}")
print(f"Filas válidas: {Filas_Validas}")
print(f"Filas descartadas por error en timestamp: {Descartes_Timestamp}")
print(f"Filas descartadas por error en valor: {Descartes_valor}")
print(f"Temperatura mínima: {temp_min:.2f} °C")
print(f"Temperatura máxima: {temp_max:.2f} °C")
print(f"Temperatura promedio: {temp_sum / Filas_Validas:.2f} °C" if Filas_Validas > 0 else "Temperatura promedio: N/A")
print(f"Total de alertas: {Alertas}")
