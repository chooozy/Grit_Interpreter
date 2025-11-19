from dataclasses import dataclass, field
from typing import Dict, List

try:
    from .values import GrinValue, make_int, GrinRuntimeError
except ImportError:
    from grin.values import GrinValue, make_int, GrinRuntimeError

@dataclass
class ProgramState:
    statements: List[object]
    label_map: Dict[str, int]
    #program counter
    pc: int = 1
    variables: Dict[str, GrinValue] = field(default_factory=dict)
    call_stack: List[int] = field(default_factory=list)
    output_lines: List[str] = field(default_factory=list)

    def num_statements(self) -> int:
        return len(self.statements)

    def get_var(self, name: str) -> GrinValue:
        if name in self.variables:
            return self.variables[name]
        return make_int(0)

    def set_var(self, name: str, value: GrinValue) -> None:
        self.variables[name] = value

    def push_return(self, return_line: int) -> None:
        self.call_stack.append(return_line)

    def pop_return(self) -> int:
        if not self.call_stack:
            raise GrinRuntimeError("RETURN without GOSUB")
        return self.call_stack.pop()

    def advance(self) -> None:
        self.pc += 1

    #GOTO/GOSUB
    def jump_to(self, line_no: int) -> None:
        self.pc = line_no

    def print_value(self, v: GrinValue) -> None:
        # Use values.format_value_for_print to format
        try:
            from .values import format_value_for_print
        except Exception:
            from grin.values import format_value_for_print
        self.output_lines.append(format_value_for_print(v))
