#!/usr/bin/env python3
"""
Logger visual para SUPERANALYZER
Colores y diseños nativos de Windows
"""

from colorama import init, Fore, Back, Style
import sys

# Initialize colorama para Windows
init(autoreset=True)


class SuperLogger:
    """Logger con colores y diseños bonitos para Windows"""
    
    def __init__(self):
        self.width = 70
        # Expose colorama para uso externo
        self.Fore = Fore
        self.Back = Back
        self.Style = Style
        
    def header(self, title):
        """Header principal"""
        print()
        print(Fore.CYAN + Style.BRIGHT + "=" * self.width)
        print(Fore.CYAN + Style.BRIGHT + title.center(self.width))
        print(Fore.CYAN + Style.BRIGHT + "=" * self.width)
        print()
    
    def subheader(self, title):
        """Subheader"""
        print()
        print(Fore.YELLOW + Style.BRIGHT + "-" * self.width)
        print(Fore.YELLOW + Style.BRIGHT + title)
        print(Fore.YELLOW + Style.BRIGHT + "-" * self.width)
        
    def success(self, message):
        """Mensaje de éxito"""
        print(Fore.GREEN + Style.BRIGHT + "[OK] " + Style.NORMAL + message)
    
    def info(self, message):
        """Mensaje informativo"""
        print(Fore.CYAN + "[INFO] " + Style.RESET_ALL + message)
    
    def warning(self, message):
        """Mensaje de advertencia"""
        print(Fore.YELLOW + "[WARN] " + Style.RESET_ALL + message)
    
    def error(self, message):
        """Mensaje de error"""
        print(Fore.RED + Style.BRIGHT + "[ERROR] " + Style.RESET_ALL + message)
    
    def step(self, step_num, total_steps, message):
        """Paso del proceso"""
        progress = f"[{step_num}/{total_steps}]"
        print(Fore.MAGENTA + Style.BRIGHT + progress + Fore.WHITE + f" {message}")
    
    def result(self, label, value, color=Fore.GREEN):
        """Resultado con etiqueta"""
        print(f"   {Fore.WHITE}{label}: {color}{Style.BRIGHT}{value}{Style.RESET_ALL}")
    
    def detection(self, count, item_type, color=Fore.CYAN):
        """Resultado de detección"""
        icon = "[+]" if count > 0 else "[-]"
        print(f"   {color}{icon} {count} {item_type} detectados{Style.RESET_ALL}")
    
    def confidence_bar(self, confidence, label=""):
        """Barra de confianza visual"""
        bars = int(confidence * 20)
        empty = 20 - bars
        
        # Color según confianza
        if confidence >= 0.85:
            color = Fore.GREEN
        elif confidence >= 0.70:
            color = Fore.YELLOW
        else:
            color = Fore.RED
            
        bar_str = color + Style.BRIGHT + "#" * bars + Style.DIM + "." * empty + Style.RESET_ALL
        percent = f"{int(confidence * 100)}%"
        
        if label:
            print(f"   {label}: [{bar_str}] {color}{percent}{Style.RESET_ALL}")
        else:
            print(f"   [{bar_str}] {color}{percent}{Style.RESET_ALL}")
    
    def hot_cue_summary(self, number, time, name, cue_type, confidence):
        """Resumen de hot cue con colores"""
        # Colores por tipo
        type_colors = {
            'intro': Fore.RED,
            'intro_end': Fore.YELLOW,
            'drop': Fore.GREEN,
            'vocal': Fore.MAGENTA,
            'breakdown': Fore.BLUE,
            'outro': Fore.CYAN
        }
        
        color = type_colors.get(cue_type, Fore.WHITE)
        
        # Formatear tiempo
        mins = int(time // 60)
        secs = int(time % 60)
        time_str = f"{mins}:{secs:02d}"
        
        # Confidence icon
        if confidence >= 0.85:
            conf_icon = Fore.GREEN + "+++"
        elif confidence >= 0.70:
            conf_icon = Fore.YELLOW + "++"
        else:
            conf_icon = Fore.RED + "+"
        
        print(f"   {Fore.WHITE}#{number} {color}{Style.BRIGHT}[{time_str}] {name}{Style.RESET_ALL} {conf_icon} {int(confidence*100)}%")
    
    def progress_stage(self, stage_name):
        """Etapa de progreso"""
        print()
        print(Fore.CYAN + Style.BRIGHT + ">>> " + stage_name + "..." + Style.RESET_ALL)
    
    def divider(self):
        """Separador visual"""
        print(Fore.WHITE + Style.DIM + "-" * self.width + Style.RESET_ALL)
    
    def box(self, lines):
        """Caja con contenido"""
        print()
        print(Fore.CYAN + "+" + "-" * (self.width - 2) + "+")
        for line in lines:
            padding = self.width - len(line) - 4
            print(Fore.CYAN + "| " + Fore.WHITE + line + " " * padding + Fore.CYAN + " |")
        print(Fore.CYAN + "+" + "-" * (self.width - 2) + "+")
        print()
    
    def feature_list(self, title, features):
        """Lista de características"""
        print(Fore.YELLOW + Style.BRIGHT + title + ":")
        for feature in features:
            print(Fore.GREEN + "  >> " + Fore.WHITE + feature)
        print()
    
    def analysis_summary(self, data):
        """Resumen visual del análisis"""
        self.subheader("RESUMEN DEL ANALISIS")
        
        # File name - try different keys
        file_name = data.get('file_name') or data.get('track_name') or data.get('file_path', 'Unknown')
        self.result("Archivo", file_name, Fore.CYAN)
        
        self.result("Duracion", f"{data['duration']:.1f}s ({data['duration']/60:.1f} min)", Fore.WHITE)
        self.result("BPM", f"{data['tempo']:.1f}", Fore.YELLOW)
        self.result("Compases", str(data.get('bars', 0)), Fore.WHITE)
        
        print()
        
        # Hot cues
        if 'hot_cues' in data:
            self.detection(len(data['hot_cues']), "hot cues", Fore.GREEN)
            
            # Show top confidence cues
            print()
            self.info("Hot cues por confianza:")
            sorted_cues = sorted(data['hot_cues'], key=lambda x: x.get('confidence', 0), reverse=True)
            for cue in sorted_cues[:5]:
                conf = cue.get('confidence', 0.75)
                self.confidence_bar(conf, f"  Cue #{cue['number']} ({cue['name']})")
        
        # Loops
        if 'loops' in data:
            print()
            self.detection(len(data['loops']), "loops", Fore.BLUE)
        
        print()


# Instancia global
logger = SuperLogger()


def install_colorama():
    """Instala colorama si no está disponible"""
    try:
        import colorama
    except ImportError:
        print("Instalando colorama para colores en Windows...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "colorama>=0.4.6"])
        print("Colorama instalado. Reinicia el script.")
        sys.exit(0)

