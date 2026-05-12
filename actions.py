import subprocess


def open_notepad() -> str:
    subprocess.Popen(["notepad.exe"])
    return "Opened Notepad."


def open_calculator() -> str:
    subprocess.Popen(["calc.exe"])
    return "Opened Calculator."


ALLOWED_ACTIONS = {
    "open_notepad": open_notepad,
    "open_calculator": open_calculator,
}


def run_action(action_name: str) -> str:
    action = ALLOWED_ACTIONS.get(action_name)
    if not action:
        return f"Action '{action_name}' is not allowed."
    try:
        return action()
    except Exception as exc:
        return f"Action failed: {exc}"
