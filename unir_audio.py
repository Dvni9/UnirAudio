import os
import re
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox

def extraer_numero(nombre_archivo):
    """Extrae el primer número cardinal encontrado en el nombre del archivo."""
    numeros = re.findall(r'\d+', nombre_archivo)
    return int(numeros[0]) if numeros else float('inf')

def unir_audios():
    root = tk.Tk()
    root.withdraw()  # Ocultar la ventana principal de tkinter

    # Seleccionar carpeta
    directorio = filedialog.askdirectory(title="Selecciona la carpeta con los audios")
    if not directorio:
        return

    # Extensiones de audio comunes
    extensiones_validas = ('.mp3', '.wav', '.m4a', '.flac', '.ogg')
    archivos = [f for f in os.listdir(directorio) if f.lower().endswith(extensiones_validas)]

    if not archivos:
        messagebox.showwarning("Sin archivos", "No se encontraron archivos de audio en la carpeta seleccionada.")
        return

    # Ordenar archivos por el número cardinal en su nombre
    archivos.sort(key=extraer_numero)

    # Confirmar orden con el usuario
    lista_formateada = "\n".join([f"{extraer_numero(f)}: {f}" for f in archivos])
    if not messagebox.askyesno("Confirmar orden", f"Se unirán los archivos en este orden:\n\n{lista_formateada}\n\n¿Es correcto?"):
        return

    # Archivo de salida
    archivo_salida = filedialog.asksaveasfilename(
        title="Guardar audio unido como",
        defaultextension=".mp3",
        filetypes=[("Audio MP3", "*.mp3"), ("Audio WAV", "*.wav"), ("Todos los archivos", "*.*")],
        initialdir=directorio
    )
    
    if not archivo_salida:
        return

    # Crear archivo temporal para ffmpeg concat demuxer
    lista_txt = os.path.join(directorio, "lista_ffmpeg.txt")
    try:
        with open(lista_txt, "w", encoding="utf-8") as f:
            for archivo in archivos:
                # ffmpeg requiere escapar comillas simples y usar rutas relativas o absolutas seguras
                ruta_abs = os.path.abspath(os.path.join(directorio, archivo))
                # Ffmpeg en Windows se lleva mejor con barras normales (forward slashes)
                ruta_abs_segura = ruta_abs.replace('\\', '/')
                # Escapar comillas simples 
                ruta_abs_segura = ruta_abs_segura.replace("'", "'\\''")
                f.write(f"file '{ruta_abs_segura}'\n")

        # Ejecutar ffmpeg
        # -f concat: usa el demuxer de concatenación
        # -safe 0: permite rutas absolutas
        # -c copy: intenta copiar el stream sin re-codificar (muy rápido)
        # Si falla el copy (por diferentes formatos), se podría quitar '-c copy' para re-codificar
        comando = [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", lista_txt, "-c", "copy", archivo_salida
        ]

        print(f"Ejecutando: {' '.join(comando)}")
        resultado = subprocess.run(comando, capture_output=True, text=True)

        if resultado.returncode != 0:
            # Si falla 'copy', intentamos re-codificando (más lento pero más compatible)
            print("Fallo con '-c copy', reintentando con re-codificación...")
            comando_reencode = [
                "ffmpeg", "-y", "-f", "concat", "-safe", "0",
                "-i", lista_txt, archivo_salida
            ]
            resultado = subprocess.run(comando_reencode, capture_output=True, text=True)

        if resultado.returncode == 0:
            messagebox.showinfo("Éxito", f"Audio unido guardado en:\n{archivo_salida}")
        else:
            messagebox.showerror("Error de FFmpeg", resultado.stderr)

    except Exception as e:
        messagebox.showerror("Error", str(e))
    finally:
        if os.path.exists(lista_txt):
            os.remove(lista_txt)

if __name__ == "__main__":
    unir_audios()
