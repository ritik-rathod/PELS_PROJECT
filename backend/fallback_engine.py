import re
from typing import Dict, Tuple

FILLER_WORDS = {
    "just", "maybe", "sort of", "kind of", "like", "basically", "generally",
    "pretty much", "somewhat", "quite", "fairly", "rather", "somehow"
}

CONSTRAINT_KEYWORDS = [
    "must", "should", "only", "do not", "don't", "avoid", "ensure", "limit",
    "maximum", "minimum", "strictly", "always", "never", "required", "format",
    "tone", "length", "style", "language", "audience"
]

CONTEXT_KEYWORDS = [
    "because", "since", "given that", "in the context of", "background",
    "as a", "acting as", "you are", "imagine", "suppose", "assume",
    "scenario", "situation", "for", "goal", "objective", "purpose"
]

STRUCTURE_MARKERS = [
    "\n", "step", "first", "second", "third", "finally", "then",
    "1.", "2.", "3.", "-", "•", ":", "output", "input", "task", "result"
]

VAGUE_PHRASES = [
    "something", "stuff", "things", "etc", "and so on", "whatever",
    "any", "somehow", "some kind", "make it good", "help me"
]

SPECIFICITY_SIGNALS = [
    "specifically", "in particular", "exactly", "precise", "detailed",
    "number", "percentage", "list of", "bullet", "include", "exclude",
    "format:", "output:", "example:", "e.g.", "i.e."
]

TASK_VERBS = [
    "write", "create", "generate", "explain", "analyze", "summarize",
    "compare", "describe", "list", "provide", "build", "design",
    "suggest", "recommend", "evaluate", "review", "translate", "convert",
    "identify", "extract", "classify", "draft", "outline", "develop"
]


def score_clarity(prompt: str) -> Tuple[float, str]:
    score = 10.0
    reasons = []
    p = prompt.lower()

    filler_count = sum(1 for w in FILLER_WORDS if w in p)
    if filler_count >= 3:
        score -= 2.5
        reasons.append("contains multiple filler/vague words")
    elif filler_count >= 1:
        score -= 1.0
        reasons.append("uses some vague language")

    vague_count = sum(1 for v in VAGUE_PHRASES if v in p)
    if vague_count >= 2:
        score -= 2.0
        reasons.append("vague phrases reduce clarity")
    elif vague_count == 1:
        score -= 0.8

    sentences = re.split(r'[.!?]', prompt)
    long_sentences = [s for s in sentences if len(s.split()) > 30]
    if len(long_sentences) >= 2:
        score -= 1.5
        reasons.append("overly long sentences reduce readability")
    elif len(long_sentences) == 1:
        score -= 0.5

    word_count = len(prompt.split())
    if word_count < 5:
        score -= 4.0
        reasons.append("prompt is too short to be clear")
    elif word_count < 10:
        score -= 1.5
        reasons.append("prompt is brief; more clarity would help")

    if prompt == prompt.lower() and len(prompt) > 40:
        score -= 0.5

    reason_str = "; ".join(reasons) if reasons else "generally clear phrasing"
    return max(0.0, min(10.0, round(score, 1))), reason_str


def score_specificity(prompt: str) -> Tuple[float, str]:
    score = 4.0
    reasons = []
    p = prompt.lower()

    specific_count = sum(1 for s in SPECIFICITY_SIGNALS if s in p)
    score += min(specific_count * 1.2, 4.0)
    if specific_count >= 3:
        reasons.append("uses specific formatting and detail signals")
    elif specific_count >= 1:
        reasons.append("some specificity signals present")
    else:
        reasons.append("lacks specific instructions or format signals")

    if re.search(r'\d+', prompt):
        score += 1.0
        reasons.append("includes numerical values")

    if any(ex in p for ex in ["example:", "e.g.", "for instance", "such as"]):
        score += 1.0
        reasons.append("provides examples")

    reason_str = "; ".join(reasons) if reasons else "no notable specificity"
    return max(0.0, min(10.0, round(score, 1))), reason_str


def score_context_depth(prompt: str) -> Tuple[float, str]:
    score = 3.5
    reasons = []
    p = prompt.lower()

    context_count = sum(1 for c in CONTEXT_KEYWORDS if c in p)
    score += min(context_count * 1.0, 4.0)
    if context_count >= 4:
        reasons.append("strong contextual framing")
    elif context_count >= 2:
        reasons.append("some context provided")
    else:
        reasons.append("limited background context")

    if re.search(r'\b(for|aimed at|target|audience|user|reader)\b', p):
        score += 1.0
        reasons.append("defines target audience")

    word_count = len(prompt.split())
    if word_count > 80:
        score += 1.5
    elif word_count > 40:
        score += 0.8

    reason_str = "; ".join(reasons) if reasons else "minimal context depth"
    return max(0.0, min(10.0, round(score, 1))), reason_str


def score_task_definition(prompt: str) -> Tuple[float, str]:
    score = 3.0
    reasons = []
    p = prompt.lower()

    verb_count = sum(1 for v in TASK_VERBS if re.search(r'\b' + v + r'\b', p))
    score += min(verb_count * 2.0, 5.0)
    if verb_count >= 2:
        reasons.append("multiple clear task verbs present")
    elif verb_count == 1:
        reasons.append("one task verb identified")
    else:
        reasons.append("no clear action verb found")

    if re.search(r'\b(the goal is|objective|aim|task is|your job)\b', p):
        score += 1.5
        reasons.append("explicitly states the goal")

    if re.search(r'\b(output|result|produce|return|give me)\b', p):
        score += 1.0
        reasons.append("specifies expected output")

    reason_str = "; ".join(reasons) if reasons else "unclear task definition"
    return max(0.0, min(10.0, round(score, 1))), reason_str


def score_constraints_quality(prompt: str) -> Tuple[float, str]:
    score = 2.0
    reasons = []
    p = prompt.lower()

    constraint_count = sum(1 for c in CONSTRAINT_KEYWORDS if c in p)
    score += min(constraint_count * 1.5, 6.0)
    if constraint_count >= 4:
        reasons.append("well-constrained prompt with multiple boundaries")
    elif constraint_count >= 2:
        reasons.append("some constraints defined")
    elif constraint_count == 1:
        reasons.append("minimal constraints present")
    else:
        reasons.append("no constraints or boundaries specified")

    if re.search(r'\b(do not|don\'t|avoid|never|exclude)\b', p):
        score += 1.0
        reasons.append("includes negative constraints")

    if re.search(r'\b(in \d+ words|less than \d+|max \d+|minimum \d+)\b', p):
        score += 1.0
        reasons.append("quantified constraint present")

    reason_str = "; ".join(reasons) if reasons else "no meaningful constraints"
    return max(0.0, min(10.0, round(score, 1))), reason_str


def score_structure(prompt: str) -> Tuple[float, str]:
    score = 4.0
    reasons = []
    p = prompt.lower()

    marker_count = sum(1 for m in STRUCTURE_MARKERS if m in p)
    score += min(marker_count * 0.5, 3.5)

    if "\n" in prompt:
        score += 1.0
        reasons.append("uses line breaks for structure")

    if re.search(r'(\d+\.|[-•])', prompt):
        score += 1.0
        reasons.append("uses lists or numbered steps")

    if re.search(r'(input:|output:|task:|format:|note:|context:)', p):
        score += 1.0
        reasons.append("uses labeled sections")
    else:
        reasons.append("no section labels detected")

    reason_str = "; ".join(reasons) if reasons else "flat unstructured prompt"
    return max(0.0, min(10.0, round(score, 1))), reason_str


WEIGHTS = {
    "clarity": 0.20,
    "specificity": 0.20,
    "context_depth": 0.15,
    "task_definition": 0.20,
    "constraints_quality": 0.15,
    "structure": 0.10,
}


def generate_improved_prompt(prompt: str, scores: Dict[str, float]) -> str:
    p = prompt.strip()
    improvements = []

    if scores["task_definition"] < 6:
        improvements.append("Start with a clear action verb that defines the exact task.")

    if scores["context_depth"] < 5:
        improvements.append("Add context: who you are, what this is for, and why it matters.")

    if scores["constraints_quality"] < 5:
        improvements.append("Add constraints: tone, format, length, or audience restrictions.")

    if scores["specificity"] < 5:
        improvements.append("Be more specific: include examples, numbers, or explicit formatting instructions.")

    if scores["structure"] < 5:
        improvements.append("Use structured formatting: labeled sections (Task:, Context:, Output:) or bullet points.")

    if scores["clarity"] < 6:
        improvements.append("Remove vague or filler language; use precise, direct wording.")

    hint_block = "\n".join(f"- {h}" for h in improvements) if improvements else "- Maintain current quality while adding more constraints."

    improved = f"""[IMPROVED VERSION]

Context:
You are assisting with the following task. The original prompt has been enhanced for clarity and precision.

Original Prompt Intent:
{p}

Rewritten Prompt:
Act as an expert assistant. {p.rstrip('.')}. 
Ensure the output is well-structured, detailed, and formatted for clarity.
Avoid unnecessary filler. Be concise yet thorough.
If applicable, provide a step-by-step response or use bullet points.

Improvements Applied:
{hint_block}
"""
    return improved.strip()


def generate_feedback(scores: Dict[str, float], final_score: float) -> str:
    if final_score >= 8.5:
        quality = "excellent"
        summary = "This prompt is highly effective and well-crafted."
    elif final_score >= 7.0:
        quality = "good"
        summary = "This prompt is above average with minor areas to improve."
    elif final_score >= 5.5:
        quality = "average"
        summary = "This prompt is functional but lacks depth and precision."
    elif final_score >= 4.0:
        quality = "weak"
        summary = "This prompt needs significant improvement in multiple areas."
    else:
        quality = "poor"
        summary = "This prompt is too vague or incomplete to be reliably useful."

    weak_dims = [k for k, v in scores.items() if v < 5.0]
    strong_dims = [k for k, v in scores.items() if v >= 7.5]

    parts = [summary]
    if strong_dims:
        parts.append(f"Strengths: {', '.join(d.replace('_', ' ') for d in strong_dims)}.")
    if weak_dims:
        parts.append(f"Needs work: {', '.join(d.replace('_', ' ') for d in weak_dims)}.")

    return " ".join(parts)


def evaluate_prompt_fallback(prompt: str) -> dict:
    clarity, clarity_reason = score_clarity(prompt)
    specificity, spec_reason = score_specificity(prompt)
    context_depth, ctx_reason = score_context_depth(prompt)
    task_definition, task_reason = score_task_definition(prompt)
    constraints_quality, const_reason = score_constraints_quality(prompt)
    structure, struct_reason = score_structure(prompt)

    scores = {
        "clarity": clarity,
        "specificity": specificity,
        "context_depth": context_depth,
        "task_definition": task_definition,
        "constraints_quality": constraints_quality,
        "structure": structure,
    }

    final_score = round(
        sum(scores[k] * WEIGHTS[k] for k in scores), 2
    )

    reasoning = {
        "clarity": clarity_reason,
        "specificity": spec_reason,
        "context_depth": ctx_reason,
        "task_definition": task_reason,
        "constraints_quality": const_reason,
        "structure": struct_reason,
    }

    feedback = generate_feedback(scores, final_score)
    improved = generate_improved_prompt(prompt, scores)

    return {
        "mode": "FALLBACK",
        "scores": scores,
        "final_score": final_score,
        "feedback": feedback,
        "improved_prompt": improved,
        "reasoning": reasoning,
    }
