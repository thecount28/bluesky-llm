import google.generativeai as genai
from config import GEMINI_API_KEY, TOP_K
import re

genai.configure(api_key=GEMINI_API_KEY)
MODEL = "gemini-2.5-flash-lite"

SYSTEM_PROMPT = (
    "You are a helpful assistant that analyzes public Bluesky profiles. "
    "Answer concisely and cite which retrieved posts support your claims. "
    "If information is missing, say you don't know."
)

def _format_posts_with_timestamps(posts):
    formatted = ""
    for i, p in enumerate(posts, 1):
        if isinstance(p, dict):
            ts = p.get("created_at", "Unknown date")
            text = p.get("text", "")
        else:  # fallback if post is just a string
            ts = "Unknown date"
            text = str(p)
        formatted += f"[{i}] ({ts}) {text}\n"
    return formatted

def _extract_cited_posts(text, max_post_number):
    cited = set()
    for match in re.findall(r"\[(\d+)(?:-(\d+))?\]", text):
        start = int(match[0])
        end = int(match[1]) if match[1] else start
        for n in range(start, end + 1):
            if 1 <= n <= max_post_number:
                cited.add(n)
    for match in re.findall(r"posts? ([\d,\sand-]+)", text, flags=re.IGNORECASE):
        nums = re.split(r"[,\sand-]+", match)
        for n in nums:
            if n.isdigit():
                n = int(n)
                if 1 <= n <= max_post_number:
                    cited.add(n)
    return sorted(cited)

def summarize(profile, posts):
    """Posts must be a list of dicts with 'text' and optionally 'created_at'"""
    prompt = SYSTEM_PROMPT + "\n\nSummarize this profile and the recent posts. Be concise and factual.\n"
    prompt += f"Profile: {profile}\n\nRecent posts:\n"
    prompt += _format_posts_with_timestamps(posts)

    try:
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=500,
                temperature=0.1,
                top_k=TOP_K
            )
        )
        text = response.text if response.text else "No text returned"
        cited_posts = _extract_cited_posts(text, len(posts))
        return {"text": text, "cited_posts": cited_posts}
    except Exception as e:
        return {"text": "Summary failed: " + str(e), "cited_posts": []}

def chat_with_context(user_message, retrieved_texts, history=[], system_context=[]):
    prompt = SYSTEM_PROMPT + "\n\nContext from all posts:\n"
    prompt += _format_posts_with_timestamps(system_context)

    if retrieved_texts:
        prompt += "\nTop relevant posts for your query:\n"
        for i, t in enumerate(retrieved_texts, 1):
            prompt += f"[{i}] {t}\n"

    if history:
        prompt += "\nConversation history:\n"
        for h in history:
            prompt += f"User: {h.get('user','')}\nAssistant: {h.get('assistant','')}\n"

    prompt += f"\nUser: {user_message}\nAssistant:"

    try:
        model = genai.GenerativeModel(MODEL)
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=5000,
                temperature=0.1,
                top_k=TOP_K
            )
        )
        text = response.text if response.text else "No text returned"
        cited_posts = _extract_cited_posts(text, len(system_context))
        return {"text": text, "cited_posts": cited_posts}
    except Exception as e:
        return {"text": "LLM call failed: " + str(e), "cited_posts": []}
