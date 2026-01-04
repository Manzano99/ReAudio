import os
import sys
import threading
import ctypes
import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image

from reaudio_back import MotorReaudio

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

myappid = 'reaudio.app.desktop.v1' 
try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except:
    pass

def resolver_ruta(nombre_relativo):
    """
    Encuentra archivos tanto en .py como en .exe
    """
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, nombre_relativo)
    return os.path.join(os.path.abspath("."), nombre_relativo)

class InterfazReaudio(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.core = MotorReaudio()
        
        self.color_principal = "#6A0DAD"
        self.color_hover = "#4A0970"
        
        self.title("ReAudio Desktop")
        self.geometry("600x600")
        self.resizable(False, False)
        ruta_icono = resolver_ruta("icono.ico")
        try:
            self.iconbitmap(ruta_icono)
        except Exception as e:
            print(f"Error cargando icono .ico: {e}")

        self.texto_actual = ""
        self.construir_ui()

    def construir_ui(self):
        ctk.CTkLabel(self, text="ReAudio", font=("Futura", 32, "bold"), text_color=self.color_principal).pack(pady=(20, 5))
        ctk.CTkLabel(self, text="Suite de Conversión Texto-Voz", font=("Arial", 12)).pack(pady=(0, 20))

        self.btn_cargar = ctk.CTkButton(self, text="Importar Documento", 
                                        command=self.comando_cargar,
                                        fg_color="transparent",
                                        border_width=2,
                                        border_color=self.color_principal,
                                        text_color=self.color_principal,
                                        hover_color="#F3E5F5")
        self.btn_cargar.pack(pady=10)
        
        self.lbl_info = ctk.CTkLabel(self, text="Esperando entrada...", text_color="gray")
        self.lbl_info.pack(pady=5)

        self.caja_texto = ctk.CTkTextbox(self, height=150, state="disabled", fg_color="#F0F0F0", text_color="black")
        self.caja_texto.pack(pady=10, padx=20, fill="x")

        # Ajustes
        ctk.CTkLabel(self, text="Velocidad de Lectura:", text_color=self.color_principal, font=("Arial", 12, "bold")).pack()
        
        self.slider_ritmo = ctk.CTkSlider(self, from_=100, to=300, number_of_steps=5, 
                                          button_color=self.color_principal, 
                                          progress_color=self.color_principal,
                                          button_hover_color=self.color_hover)
        self.slider_ritmo.set(200)
        self.slider_ritmo.pack(pady=5)

        self.btn_transformar = ctk.CTkButton(self, text="EXPORTAR AUDIO", 
                                             command=self.comando_transformar, 
                                             fg_color=self.color_principal, 
                                             hover_color=self.color_hover,
                                             state="disabled",
                                             height=45,
                                             font=("Arial", 14, "bold"))
        self.btn_transformar.pack(pady=30, padx=40, fill="x")

    def comando_cargar(self):
        ruta = filedialog.askopenfilename(filetypes=[("Archivos", "*.pdf *.docx *.txt")])
        if ruta:
            try:
                self.lbl_info.configure(text=f"Procesando: {os.path.basename(ruta)}...")
                self.update()
                
                texto = self.core.procesar_texto(ruta)
                
                if not texto:
                    raise ValueError("Documento vacío.")

                self.texto_actual = texto
                
                self.lbl_info.configure(text=os.path.basename(ruta))
                self.caja_texto.configure(state="normal")
                self.caja_texto.delete("0.0", "end")
                self.caja_texto.insert("0.0", texto[:600] + "\n\n[...Vista previa...]")
                self.caja_texto.configure(state="disabled")
                
                self.btn_transformar.configure(state="normal", fg_color=self.color_principal)

            except Exception as e:
                messagebox.showerror("Error ReAudio", str(e))
                self.lbl_info.configure(text="Fallo en la importación")

    def comando_transformar(self):
        ruta_salida = filedialog.asksaveasfilename(defaultextension=".mp3", filetypes=[("MP3 Audio", "*.mp3")])
        if ruta_salida:
            threading.Thread(target=self.tarea_conversion, args=(ruta_salida,)).start()

    def tarea_conversion(self, ruta_salida):
        self.btn_transformar.configure(state="disabled", text="Renderizando...", fg_color="gray")
        velocidad = self.slider_ritmo.get()
        
        try:
            self.core.generar_audio(self.texto_actual, ruta_salida, velocidad)
            messagebox.showinfo("ReAudio", "¡Exportación finalizada!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            self.btn_transformar.configure(state="normal", text="EXPORTAR AUDIO", fg_color=self.color_principal)

if __name__ == "__main__":
    app = InterfazReaudio()
    app.mainloop()