import asyncio
from pynput import keyboard, mouse

class InputMonitor:
    def __init__(self, queue: asyncio.Queue):
        self.queue = queue
        # Variables para controlar el flujo de datos del movimiento
        self.last_x = 0
        self.last_y = 0
        self.move_threshold = 50  # Sensibilidad: Solo reporta cada 50px de movimiento
        
        try:
            self.loop = asyncio.get_running_loop()
        except RuntimeError:
            self.loop = asyncio.get_event_loop()

    def on_press(self, key):
        """Captura cada tecla de forma individual."""
        try:
            content = key.char if key.char is not None else str(key)
        except AttributeError:
            content = f"[{str(key).replace('Key.', '').upper()}]"

        self.loop.call_soon_threadsafe(
            self.queue.put_nowait, 
            {"type": "raw_key", "content": content}
        )

    def on_move(self, x, y):
        """Captura el movimiento del mouse con limitador de distancia."""
        # Calculamos la distancia movida para evitar saturación
        if abs(x - self.last_x) > self.move_threshold or abs(y - self.last_y) > self.move_threshold:
            self.last_x, self.last_y = x, y
            self.loop.call_soon_threadsafe(
                self.queue.put_nowait,
                {
                    "type": "mouse_move",
                    "content": f"MOVE @ ({int(x)}, {int(y)})"
                }
            )

    def on_click(self, x, y, button, pressed):
        """Captura clics del mouse."""
        if pressed:
            btn_name = str(button).replace('Button.', '').upper()
            self.loop.call_soon_threadsafe(
                self.queue.put_nowait,
                {
                    "type": "mouse_click", 
                    "content": f"CLICK_{btn_name} @ ({x}, {y})"
                }
            )

    def on_scroll(self, x, y, dx, dy):
        """Captura el desplazamiento (scroll)."""
        direction = "DOWN" if dy < 0 else "UP"
        self.loop.call_soon_threadsafe(
            self.queue.put_nowait,
            {
                "type": "mouse_scroll", 
                "content": f"SCROLL_{direction}"
            }
        )

    def start(self):
        """Inicia los hilos de escucha nativos."""
        self.key_listener = keyboard.Listener(on_press=self.on_press)
        # Añadimos on_move a la configuración del mouse
        self.mouse_listener = mouse.Listener(
            on_move=self.on_move,
            on_click=self.on_click, 
            on_scroll=self.on_scroll
        )
        
        self.key_listener.start()
        self.mouse_listener.start()
        print("🖱️⌨️ [LogicState] Monitoreo TOTAL (Teclado + Clics + Scroll + Move) activo.")