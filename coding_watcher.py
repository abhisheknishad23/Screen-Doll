"""Code error & success detect karne wala lightweight helper."""

import re

ERROR_PATTERNS = re.compile(
    r"(traceback \(most recent call last\)|syntaxerror|typeerror|nameerror|"
    r"indentationerror|modulenotfounderror|keyerror|valueerror|attributeerror|"
    r"zerodivisionerror|filenotfounderror|importerror|runtimeerror|"
    r"exception:|build failed|compilation failed|error \[|errno \d+)",
    re.IGNORECASE,
)

SUCCESS_PATTERNS = re.compile(
    r"(successfully|0 errors|all tests passed|build succeeded|"
    r"compiled successfully|server running|listening on|running on http|"
    r"exited with code 0|finished in)",
    re.IGNORECASE,
)


def classify_clipboard_text(text: str):
    if not text or len(text) < 4 or len(text) > 4000:
        return None
    if ERROR_PATTERNS.search(text):
        return "error"
    if SUCCESS_PATTERNS.search(text):
        return "success"
    return None
