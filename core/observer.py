import asyncio
import win32gui
import win32process
import psutil

class StateObserver:
    def __init__(self, queue: asyncio.Queue):
        self.queue = queue
        self.last_window = None
        
        # Mockup temporal - En el futuro vendrá de config/settings.yaml
        self.work_apps = ["code.exe", "cursor.exe", "terminal.exe", "powershell.exe", "devenv.exe"]
        self.work_keywords = ["stack overflow", "github", "docs", "localhost", "aws", "azure"]
        self.leisure_keywords = ["facebook", "youtube", "netflix", "twitter", "reddit", "instagram"]

    def get_active_window_info(self):
        """Captura nativa de la ventana frontal."""
        try:
            hwnd = win32gui.GetForegroundWindow()
            if not hwnd: return None, None
            
            title = win32gui.GetWindowText(hwnd)
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            app_name = psutil.Process(pid).name()
            return app_name, title
        except Exception:
            return None, None

    def _classify_event(self, app, title):
        """Motor de etiquetado contextual (Contextual Tagging Engine)."""
        app_lower = app.lower()
        title_lower = title.lower()

        # 1. Detección de Búsqueda de Empleo (Prioridad Alta para Axioma)
        if any(k in title_lower for k in ["linkedin", "indeed", "job", "hiring", "computrabajo"]):
            return "job_search"

        # 2. Detección de Trabajo de Alto Impacto
        if app_lower in self.work_apps or any(k in title_lower for k in self.work_keywords):
            return "high_impact_work"

        # 3. Detección de Intervalos de Recuperación (Leisure)
        if any(k in title_lower for k in self.leisure_keywords):
            return "recovery_interval"

        # 4. Estado por defecto
        return "neutral_activity"

    async def run(self):
        print("🕵️ Logit State: Observador de Telemetría iniciado...")
        while True:
            app, title = self.get_active_window_info()
            
            if title and title != self.last_window:
                # Clasificación inteligente
                event_type = self._classify_event(app, title)

                event = {
                    "app": app,
                    "title": title,
                    "type": event_type
                }
                
                await self.queue.put(event)
                self.last_window = title
                
                # Visualización clara en consola
                prefix = "🚀" if event_type == "high_impact_work" else "☕" if event_type == "recovery_interval" else "💼" if event_type == "job_search" else "⚪"
                print(f"{prefix} [{event_type.upper()}] {app} -> {title[:50]}...")
            
            await asyncio.sleep(1)