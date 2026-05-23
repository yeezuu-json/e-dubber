class AppInput:
    def __init__(self, placeholder: str, on_change: callable):
        self.placeholder = placeholder
        self.on_change = on_change