TEMPLATES = {
    "direct": "{base_prompt}\n\nInput: {test_input}",
    "cot": (
        "{base_prompt}\n\n"
        "Think through this step-by-step before giving your final answer.\n\n"
        "Input: {test_input}"
    ),
    "few_shot": (
        "{base_prompt}\n\n"
        "Here are some examples of good responses:\n"
        "Example 1: [Provide a thorough, well-structured answer]\n"
        "Example 2: [Be specific and cite reasoning]\n\n"
        "Now respond to:\nInput: {test_input}"
    ),
    "structured": (
        "{base_prompt}\n\n"
        "Respond in this exact format:\n"
        "ANALYSIS: <your analysis>\n"
        "ANSWER: <your final answer>\n"
        "CONFIDENCE: <high/medium/low>\n\n"
        "Input: {test_input}"
    ),
}


def generate_variants(base_prompt: str, test_input: str) -> dict[str, str]:
    return {
        name: tpl.format(base_prompt=base_prompt, test_input=test_input)
        for name, tpl in TEMPLATES.items()
    }
