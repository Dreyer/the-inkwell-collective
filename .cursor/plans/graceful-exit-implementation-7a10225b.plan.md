<!-- 7a10225b-93cc-4ea9-a483-0528f71dd1e8 12685e95-5b85-4709-98b6-f32bf03956dc -->
# Graceful Exit Implementation

## Goal

Refactor `main.py` to ensure the application handles `KeyboardInterrupt` (Ctrl+C) gracefully at any point during execution, including initial configuration and user input.

## Proposed Changes

### [main.py](main.py)

1.  **Wrap Main Logic**: Enclose the entire body of the `main()` function within a `try...except` block.
2.  **Global Handler**: Move the `KeyboardInterrupt` and generic `Exception` handlers to the end of the `main()` function.

    -   Ensure `KeyboardInterrupt` prints a friendly message and calls `sys.exit(0)`.

3.  **Cleanup**: Remove the nested `try...except` block that currently only surrounds `app.invoke`.

## Verification

- Run `newsroom` and press Ctrl+C during the initial "What topic?" prompt.
- Verify the application exits cleanly without a traceback.

### To-dos

- [ ] Refactor main.py to use global try/except block