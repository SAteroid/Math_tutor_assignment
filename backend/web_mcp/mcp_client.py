from typing import List, Dict

def mcp_web_search(query: str) -> List[Dict]:
    """
    Simulated MCP search tool that returns math snippets.
    In reality:
    - MCP exposes a tool like web_search_math.
    - Router agent asks the LLM to call this tool.
    - We filter content to math/education domains only.

    We'll hardcode some known math facts for demo.
    """
    # Example: known classical integral
    if "ln(sin x)" in query or "ln(sin(x))" in query or "ln(sin x) dx" in query:
        return [
            {
                "text": (
                    "A known result in calculus: "
                    "∫[0, π/2] ln(sin x) dx = -π/2 * ln(2). "
                    "Derivation uses symmetry and Fourier series."
                ),
                "source_url": "https://example.com/integral_ln_sin"
            }
        ]

    # Generic fallback for a system of equations
    if "x^2 + y^2 = 25" in query or "x² + y² = 25" in query:
        return [
            {
                "text": (
                    "Solve system: x - y = 1, x^2 + y^2 = 25. "
                    "From x - y = 1 => x = y + 1. "
                    "Plug in: (y+1)^2 + y^2 = 25 -> 2y^2 + 2y + 1 = 25 -> "
                    "2y^2 + 2y -24 =0 -> y^2 + y -12=0 -> (y+4)(y-3)=0. "
                    "So y=3 or y=-4. "
                    "If y=3, x=4. If y=-4, x=-3."
                ),
                "source_url": "https://example.com/circle_system"
            }
        ]

    # If nothing found, return empty -> triggers uncertainty
    return []
