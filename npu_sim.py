import json
import os

DATA_FILE = "data.json"
RESULT_FILE = "result.json"

TEMPLATES = {
    "X": [
        [1, 0, 1],
        [0, 1, 0],
        [1, 0, 1],
    ],
    "+": [
        [0, 1, 0],
        [1, 1, 1],
        [0, 1, 0],
    ],
}


# --- Level 1: 3x3 Array Input ---
def parse_row(text: str) -> list[int]:
    parts = text.strip().split()
    if len(parts) != 3:
        raise ValueError("Enter exactly 3 numbers")

    row = []
    for part in parts:
        try:
            val = int(part)
        except ValueError:
            raise ValueError("Enter only 0 or 1")
        if val not in (0, 1):
            raise ValueError("Enter only 0 or 1")
        row.append(val)
    return row


def input_grid() -> list[list[int]]:
    print("Enter the 3x3 array, 3 values per row (0 or 1, separated by spaces)")
    grid = []
    for r in range(1, 4):
        while True:
            raw = input(f"Row {r}: ")
            try:
                row = parse_row(raw)
                grid.append(row)
                break
            except ValueError as err:
                print(f"  Invalid input: {err}. Please try again.")
    return grid

def draw_grid(grid: list[list[int]]) -> None:
    for row in grid:
        print(" ".join("■" if cell == 1 else "□" for cell in row))

# --- Level 2: MAC Score and Classification ---
def validate_grid(grid) -> None:
    if not isinstance(grid, list) or len(grid) != 3:
        raise ValueError("Not a 3x3 array")

    for row in grid:
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError("Not a 3x3 array")
        for val in row:
            if type(val) is not int or val not in (0, 1):
                raise ValueError("Values must be 0 or 1")


def mac_score(grid: list[list[int]], template: list[list[int]]) -> int:
    total = 0
    for i in range(3):
        for j in range(3):
            total += grid[i][j] * template[i][j]
    return total


def classify(grid: list[list[int]]) -> tuple[str, dict[str, int]]:
    validate_grid(grid)
    scores = {
        "X": mac_score(grid, TEMPLATES["X"]),
        "+": mac_score(grid, TEMPLATES["+"]),
    }

    if scores["X"] > scores["+"]:
        result = "X"
    elif scores["+"] > scores["X"]:
        result = "+"
    else:
        result = "UNKNOWN"

    return result, scores


# --- Level 3: Reading and Writing JSON ---
def load_patterns(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict) or not isinstance(data.get("patterns"), list):
        raise ValueError("Invalid JSON format: missing 'patterns' list.")
    return data["patterns"]


def save_json(path: str, data: dict) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# --- Menu Modes ---
def mode_user_input() -> None:
    grid = input_grid()
    print("\n[Pattern Preview]")
    draw_grid(grid)
    result, scores = classify(grid)

    print(f"[MAC score] X={scores['X']}, +={scores['+']}")
    print(f"[Result] {result}")

    while True:
        choice = input("Save to data.json? (y/n): ").strip().lower()
        if choice in ("y", "n"):
            break
        print("Please enter y or n.")

    if choice == "y":
        while True:
            pattern_id = input("Name to save (id): ").strip()
            if pattern_id:
                break
            print("Name cannot be empty.")

        patterns = []
        if os.path.exists(DATA_FILE):
            try:
                patterns = load_patterns(DATA_FILE)
            except (json.JSONDecodeError, ValueError, OSError):
                patterns = []

        patterns.append({"id": pattern_id, "grid": grid})
        try:
            save_json(DATA_FILE, {"patterns": patterns})
            print(f"Saved to {DATA_FILE}. ({len(patterns)} total)")
        except OSError as err:
            print(f"Failed to save {DATA_FILE}: {err}")


def mode_analyze_json() -> None:
    if not os.path.exists(DATA_FILE):
        print(f"{DATA_FILE} not found.")
        return

    try:
        patterns = load_patterns(DATA_FILE)
    except (json.JSONDecodeError, ValueError, OSError):
        print(f"Failed to read {DATA_FILE}: invalid or corrupted format.")
        return

    print(f"[Analyze {DATA_FILE}] {len(patterns)} arrays")
    results = []

    for idx, item in enumerate(patterns, start=1):
        if not isinstance(item, dict):
            item_id = f"item_{idx}"
            print(f"{item_id}: INVALID (Invalid entry format)")
            results.append({"id": item_id, "label": "INVALID", "error": "Invalid entry format"})
            continue

        item_id = str(item.get("id", f"item_{idx}"))
        grid = item.get("grid")

        try:
            label, scores = classify(grid)
            print(f"{item_id}: {label} (X={scores['X']}, +={scores['+']})")
            results.append({"id": item_id, "label": label, "scores": scores})
        except ValueError as err:
            err_msg = str(err)
            print(f"{item_id}: INVALID ({err_msg})")
            results.append({"id": item_id, "label": "INVALID", "error": err_msg})

    try:
        save_json(RESULT_FILE, {"results": results})
        print(f"Results saved to {RESULT_FILE}.")
    except OSError as err:
        print(f"Failed to save {RESULT_FILE}: {err}")


# --- Level 4: Menu ---
def main() -> None:
    try:
        while True:
            print("=== Mini NPU Simulator ===")
            print("[Select Mode]")
            print("1. User input (3x3)")
            print("2. Analyze data.json")
            print("0. Exit")
            choice = input("Select: ").strip()

            if choice == "1":
                mode_user_input()
            elif choice == "2":
                mode_analyze_json()
            elif choice == "0":
                print("Exiting the program.")
                break
            else:
                print("Please choose 0, 1, or 2.")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting the program.")


if __name__ == "__main__":
    main()