import asyncio
import sys
from core.observer import StateObserver
from core.database import LogitDatabase
from core.input_monitor import InputMonitor
from core.ui_service import UIService

async def main():
    # 1. Inicializar Persistencia (SQLite)
    db = LogitDatabase()
    await db.setup()
    
    # 2. Inicializar Interfaz de Usuario
    ui = UIService()
    ui.clear_screen()
    print("🚀 [LogicState] Orquestador de Telemetría Iniciado...")

    # 3. Bus de eventos (Cola asíncrona)
    event_queue = asyncio.Queue()
    
    # 4. Inicializar Productores (Observador de ventanas e Inputs)
    observer = StateObserver(event_queue)
    inputs = InputMonitor(event_queue)
    inputs.start() # Activa Hooks de Teclado, Clics, Scroll y Move

    async def worker():
        """Consumidor: Procesa eventos de la cola, los guarda y los muestra."""
        # Estado local del worker para mantener el contexto
        cur_app = "System"
        cur_title = "Iniciando..."

        while True:
            event = await event_queue.get()
            e_type = event.get('type')
            
            # Clasificación de eventos de Contexto (Ventanas)
            context_events = [
                "focus_change", "job_search", "high_impact_work", 
                "recovery_interval", "neutral_activity"
            ]
            
            if e_type in context_events:
                cur_app = event.get('app', 'System')
                cur_title = event.get('title', 'Unknown')
                content = ""
            else:
                # Eventos de Input (raw_key, mouse_click, mouse_scroll, mouse_move)
                content = event.get('content', '')

            # A. Persistencia: Guardar en DB vinculando al contexto actual
            try:
                # El meta guarda la tecla, coordenada o dirección de scroll
                await db.log_event(
                    app=cur_app, 
                    title=cur_title, 
                    event_type=e_type, 
                    meta=content
                )
            except Exception as db_err:
                # Error silencioso en consola para no interrumpir el flujo
                # Pero podrías loguearlo en un archivo externo
                pass

            # B. Visualización: Delegar al UI Service
            # El UI Service ya sabe qué imprimir (teclas) y qué ignorar (movimiento excesivo)
            ui.render_event(e_type, cur_app, cur_title, content)
            
            event_queue.task_done()

    # Ejecución paralela de los servicios
    try:
        await asyncio.gather(
            observer.run(), 
            worker()
        )
    except Exception as e:
        print(f"\n⚠️ Error crítico en el núcleo de LogicState: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 LogicState: Deteniendo sensores y guardando sesión...")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        sys.exit(1)