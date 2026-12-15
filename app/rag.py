import json

from openai import OpenAI

from app.vector_store import search

RAG_MODEL = "gpt-4o-mini"
ABSTAIN_THRESHOLD = 0.6
IDK_MESSAGE = "I dont know based on our policies. Let me connect with a support agent."

RAG_SYSTEM_PROMPT = """ You are QuickCart's customer support assistant.
Answer ONLY using the policy context given to you. Do not use outside knowledge.
If the context does not contain the answer, reply "I dont know" and set needs_human to true.
List the label of every context block you used, exactly as written inside the [].
Reply in JSON with these keys:
"answer" (string), "Citations" (list of strings), "needs_human" (true or false)."""

def make_label(hit):
    return hit["source"] + " --> " + hit["section"]

def call_rag_llm(user_message):
    client = OpenAI()
    response = client.chat.completions.create(
        model= RAG_MODEL,
        temperature= 0,
        response_format= {"type": "json_object"},
        messages= [
            {"role": "system", "content": RAG_SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
    )
    raw_text = response.choices[0].message.content
    return json.loads(raw_text)

def build_context(hits):
    context = ""
    for hit in hits:
        label = make_label(hit)
    context = context + "[" + label + "]\n" + hit["text"] + "\n\n"
    return context

def should_abstain(hits, threshold):
    if not hits == []:
        top = hits[0]["distance"] 

        if top > threshold:
            return True
        else:
            return False
    return True

def answer_question(question):
    hits = search(question)

    if should_abstain(hits, ABSTAIN_THRESHOLD):
        return {"answer": IDK_MESSAGE, "citations": [], "needs_human": True, "abstained": True}
    context = build_context(hits)
    user_message = "Context:\n" + context + "Question: " + question
    reply = call_rag_llm(user_message)
    return {"answer": reply.get("answer", IDK_MESSAGE), "citations": reply.get("citations", []), "needs_human": reply.get("needs_human", True), "abstained": False}