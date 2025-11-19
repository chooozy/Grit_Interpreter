# project3.py
#
# ICS 33 Fall 2025
# Project 3: Why Not Smile?
#
# The main module that executes your Grin interpreter.
#
# WHAT YOU NEED TO DO: You'll need to implement the outermost shell of your
# program here, but consider how you can keep this part as simple as possible,
# offloading as much of the complexity as you can into additional modules in
# the 'grin' package, isolated in a way that allows you to unit test them.

import grin
import sys
from grin.parsing import parse, GrinParseError
from grin.parser import build_program
from grin.state import ProgramState
from grin.values import GrinRuntimeError

def main() -> None:
    lines = []
    for line in sys.stdin:
        lines.append(line.rstrip('\n'))
        if line.strip() == '.':
            break

    try:
        token_lines = list(parse(lines))
    except GrinParseError as e:
        print(str(e))
        return

    try:
        stmts, label_map = build_program(token_lines)
    except Exception as e:
        print(f"Parse error: {e}")
        return

    state = ProgramState(stmts, label_map)

    try:
        while 1 <= state.pc <= state.num_statements():
            stmt = state.statements[state.pc - 1]
            old_pc = state.pc
            stmt.execute(state)
            if state.pc == old_pc:
                state.pc += 1
    except GrinRuntimeError as e:
        print(str(e))
        return

    for out in state.output_lines:
        print(out)
if __name__ == "__main__":
    main()
