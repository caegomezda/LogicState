import os
from colorama import init, Fore, Style

# Inicializa colorama para soporte en Windows Terminal
init(autoreset=True)

class UIService:
    def __init__(self):
        self.current_app = ""
        # Contador para no saturar con indicadores de movimiento
        self.move_count = 0 

    def clear_screen(self):
        """Limpia la consola para un inicio fresco."""
        os.system('cls' if os.name == 'nt' else 'clear')

    def render_event(self, event_type, app, title, content):
        """Gestiona la salida visual de LogicState de forma organizada."""
        
        # 1. Cabecera de cambio de contexto
        if app != self.current_app:
            print(f"\n\n{Fore.CYAN}{'='*65}")
            print(f"{Fore.YELLOW}📍 APP:   {Fore.WHITE}{app}")
            print(f"{Fore.YELLOW}🖼️  TITLE: {Fore.WHITE}{title[:65]}...")
            print(f"{Fore.CYAN}{'='*65}\n")
            self.current_app = app
            self.move_count = 0

        # 2. Renderizado basado en el tipo de evento
        if event_type == "raw_key":
            # Si es una tecla especial [ENTER], la ponemos en verde
            if "[" in content:
                print(f"{Fore.GREEN}{content}{Style.RESET_ALL}", end="", flush=True)
            else:
                print(f"{Fore.WHITE}{content}", end="", flush=True)

        elif event_type == "mouse_click":
            # Los clics aparecen en una línea nueva para no romper el texto
            print(f"\n{Fore.MAGENTA}🖱️  {content}{Style.RESET_ALL}")

        elif event_type == "mouse_scroll":
            # Indicador discreto de scroll
            print(f"{Fore.BLUE}↕️{Style.RESET_ALL}", end="", flush=True)

        elif event_type == "mouse_move":
            # Para no llenar la pantalla, mostramos un punto diminuto cada 5 movimientos registrados
            self.move_count += 1
            if self.move_count % 5 == 0:
                print(f"{Fore.BLACK + Style.BRIGHT}·", end="", flush=True)

        # Eventos de Clasificación (Tagging)
        elif event_type in ["high_impact_work", "job_search"]:
            print(f"\n{Fore.GREEN}[SISTEMA] Estado detectado: {event_type.upper()}{Style.RESET_ALL}")
            
        elif event_type == "recovery_interval":
            print(f"\n{Fore.RED}[SISTEMA] Estado detectado: RECOVERY (Ocio){Style.RESET_ALL}")