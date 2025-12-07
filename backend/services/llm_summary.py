import os
def summarize_transcript(transcript: str):
    """Return (summary, decisions_list, action_items_list).
    If OPENAI_API_KEY is available, call OpenAI ChatCompletion; otherwise use simple heuristics."""
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        try:
            import openai
            openai.api_key = openai_key
            prompt = f"Summarize the following meeting transcript. Extract: 1) short summary, 2) decisions made (as a list), 3) action items with owners if present. Transcript:\n\n{transcript[:4000]}"
            res = openai.ChatCompletion.create(
                model="gpt-4o-mini" if "gpt-4o-mini" in openai.Model.list().data else "gpt-3.5-turbo",
                messages=[{"role":"user","content":prompt}],
                max_tokens=350
            )
            text = res.choices[0].message.content
            # Very simple split attempt
            summary = text
            return summary, [], []
        except Exception as e:
            print("OpenAI summary failed:", e)
            return f"[summary failed: {e}]", [], []
    # Fallback summarizer: naive
    lines = [l.strip() for l in transcript.splitlines() if l.strip()]
    first_sentences = ' '.join([l for l in lines[:3]])
    summary = f"Brief summary: {first_sentences[:800]}" if lines else "No transcript available."
    # Naive extraction: lines containing keywords
    decisions = [l for l in lines if any(k in l.lower() for k in ("decide","decision","agreed","agree"))]
    actions = [l for l in lines if any(k in l.lower() for k in ("action","todo","assign","owner","due"))]
    return summary, decisions, actions
