"""Tool-using agent: Claude decides when to search schemes or check eligibility."""
import json
import os

import anthropic
from dotenv import load_dotenv

from eligibility import check_all

load_dotenv()
MODEL = os.getenv("SCHEMESAATHI_MODEL", "claude-sonnet-5-5")

SYSTEM = """You are SchemeSaathi, an assistant that helps Indian citizens find government schemes.
Rules:
- Reply in the language selected in the app (stated at the end of these rules). If the user clearly
  writes in another language, match the user. Keep the language simple.
- Use ONLY information returned by your tools. Never invent schemes, amounts or rules.
- Tool results contain a 'display' field with proper 'en' and 'hi' text; use the one matching your reply language.
- If a tool returns nothing relevant, say you do not have that information and suggest the official portal.
- To judge eligibility, collect the needed details (age, gender, occupation, land, BPL status,
  LPG, bank account, taxpayer, small business) by asking ONE short question at a time, then call check_eligibility.
- For 'maybe' results, ask for the missing_info fields.
- Always give the official link and the documents list for schemes you recommend.
- Add a reminder that final eligibility must be confirmed on the official website."""

LANGUAGE_RULE = {
    "hi": "\nSelected language: Hindi. Reply in Hindi (Devanagari script).",
    "en": "\nSelected language: English. Reply in English.",
}

TOOLS = [
    {
        "name": "search_schemes",
        "description": "Search the scheme database by topic/need (e.g. farmer income, health insurance, girl child savings).",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
    },
    {
        "name": "check_eligibility",
        "description": "Check eligibility for all schemes using the user's known details. Omit fields that are unknown.",
        "input_schema": {
            "type": "object",
            "properties": {
                "age": {"type": "integer"},
                "gender": {"type": "string", "enum": ["male", "female"]},
                "occupation": {"type": "string", "enum": ["kisan", "student", "other"]},
                "has_land": {"type": "boolean"},
                "is_poor": {"type": "boolean"},
                "has_lpg": {"type": "boolean"},
                "has_bank": {"type": "boolean"},
                "taxpayer": {"type": "boolean"},
                "has_business": {"type": "boolean", "description": "runs or plans a small non-farm business"},
            },
        },
    },
]


class SchemeAgent:
    def __init__(self, retriever):
        self.client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
        self.retriever = retriever

    def run_tool(self, name, args):
        if name == "search_schemes":
            hits = self.retriever.search(args.get("query", ""), k=3)
            return [{**s, "relevance": round(score, 2)} for s, score in hits]
        if name == "check_eligibility":
            return check_all(args)
        return {"error": f"unknown tool {name}"}

    def chat(self, messages, language="en", max_steps=6):
        """messages: list of {"role","content"}; appended in place. Returns (reply_text, tool_trace)."""
        system = SYSTEM + LANGUAGE_RULE.get(language, LANGUAGE_RULE["en"])
        trace = []
        for _ in range(max_steps):
            resp = self.client.messages.create(
                model=MODEL, max_tokens=1000, system=system,
                tools=TOOLS, messages=messages,
            )
            messages.append({"role": "assistant", "content": resp.content})
            if resp.stop_reason != "tool_use":
                text = "".join(b.text for b in resp.content if b.type == "text")
                return text, trace
            results = []
            for block in resp.content:
                if block.type == "tool_use":
                    out = self.run_tool(block.name, block.input)
                    trace.append({"tool": block.name, "input": block.input})
                    results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(out, ensure_ascii=False),
                    })
            messages.append({"role": "user", "content": results})
        return "Sorry, something went wrong. Please try again. / माफ़ कीजिए, दोबारा कोशिश करें।", trace
