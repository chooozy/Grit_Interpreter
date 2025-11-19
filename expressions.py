from .values import GrinValue

class Literal:
    def __init__(self, value: GrinValue):
        self.value = value
    def evaluate(self, state):
        return self.value

class VarRef:
    def __init__(self, name: str):
        self.name = name
    def evaluate(self, state):
        return state.get_var(self.name)
