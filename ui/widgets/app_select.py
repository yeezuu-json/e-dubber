class AppSelect:
    def __init__(self, options: list[str], on_select: callable):
        self.options = options
        self.on_select = on_select