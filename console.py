from typing import Optional

colors = {
    # --- Reset and Styles ---
    "RESET": "\033[0m",
    "BOLD": "\033[1m",
    "FAINT": "\033[2m",
    "ITALIC": "\033[3m",
    "UNDERLINE": "\033[4m",
    "BLINK": "\033[5m", # Might not work in all terminals
    "REVERSE": "\033[7m",
    "HIDDEN": "\033[8m",
    "STRIKETHROUGH": "\033[9m",
    
    # --- Foreground Colors (Text) ---
    "BLACK": "\033[30m",
    "RED": "\033[31m",
    "GREEN": "\033[32m",
    "YELLOW": "\033[33m",
    "BLUE": "\033[34m",
    "MAGENTA": "\033[35m",
    "CYAN": "\033[36m",
    "WHITE": "\033[37m",
    "DEFAULT_FG": "\033[39m", # Resets foreground color to default

    # --- Bright Foreground Colors (Text) ---
    "BRIGHT_BLACK": "\033[90m",
    "BRIGHT_RED": "\033[91m",
    "BRIGHT_GREEN": "\033[92m",
    "BRIGHT_YELLOW": "\033[93m",
    "BRIGHT_BLUE": "\033[94m",
    "BRIGHT_MAGENTA": "\033[95m",
    "BRIGHT_CYAN": "\033[96m",
    "BRIGHT_WHITE": "\033[97m",

    # --- Background Colors ---
    "BG_BLACK": "\033[40m",
    "BG_RED": "\033[41m",
    "BG_GREEN": "\033[42m",
    "BG_YELLOW": "\033[43m",
    "BG_BLUE": "\033[44m",
    "BG_MAGENTA": "\033[45m",
    "BG_CYAN": "\033[46m",
    "BG_WHITE": "\033[47m",
    "DEFAULT_BG": "\033[49m", # Resets background color to default

    # --- Bright Background Colors ---
    "BG_BRIGHT_BLACK": "\033[100m",
    "BG_BRIGHT_RED": "\033[101m",
    "BG_BRIGHT_GREEN": "\033[102m",
    "BG_BRIGHT_YELLOW": "\033[103m",
    "BG_BRIGHT_BLUE": "\033[104m",
    "BG_BRIGHT_MAGENTA": "\033[105m",
    "BG_BRIGHT_CYAN": "\033[106m",
    "BG_BRIGHT_WHITE": "\033[107m",

    # --- Combined Examples ---
    "WHITE_ON_RED": "\033[41;37m", # White text on red background
    "BOLD_GREEN_ON_BLACK": "\033[1;32;40m", # Bold green text on black background
}


def get_color_code(color: str) -> str:
    return colors.get(color.strip().upper(), "")

def print_colored(*args, color: Optional[list]=None) -> None:
    """
    Prints text with the specified color(s) and/or style(s).
    If 'color' is a list of strings, the codes will be combined.
    """
    output = " ".join(args)
    
    if isinstance(color, list):
        # Filter out any invalid color names that don't have a corresponding code
        color_codes = [get_color_code(c) for c in color if get_color_code(c)]
        prefix = "".join(color_codes)
    elif color:
        prefix = get_color_code(color)
    else:
        prefix = "" # No color specified, so no prefix
    
    print(f"{prefix}{output}{get_color_code('RESET')}")

def example():
    print_colored("This is normal text.", color=None)
    print_colored("This is bold text.", color="BOLD")
    print_colored("This is red text.", color="RED")
    print_colored("This is bright green text.", color="BRIGHT_GREEN")
    print_colored("This is text with a blue background.", color="BG_BLUE")
    print_colored("This is yellow text on a bright magenta background.", color=["YELLOW", "BG_BRIGHT_MAGENTA"])
    print_colored("This is bold, underlined, blue text.", color=["BOLD", "UNDERLINE", "BLUE"])
    print_colored("This text might blink (if your terminal supports it).", color="BLINK")
    print_colored("This text should be reversed.", color="REVERSE")

    print("\n--- Combined Messages ---")
    print(f"Start of message. {colors['BOLD']}{colors['CYAN']}This part is bold and cyan.{colors['RESET']} And this part is normal.")
    print(f"Error: {colors['WHITE_ON_RED']}Operation failed!{colors['RESET']}")

if __name__ == "__main__":
    example()
