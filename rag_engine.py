import google.generativeai as genai
from vector_store import semantic_search
import os
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-flash-latest")

def answer_question(question: str, repo_name: str):
    relevant_commits = semantic_search(question, repo_name, n_results=8)

    if not relevant_commits:
        return {
            "answer": "No commits found for this repository. Please ingest a repository first using the /ingest endpoint.",
            "sources": []
        }

    context_lines = []
    for c in relevant_commits:
        line = f"[{c['metadata']['date']}] {c['metadata']['message']} (by {c['metadata']['author']})"
        context_lines.append(line)

    context = "\n".join(context_lines)

    prompt = f"""You are a technical assistant analyzing a developer's GitHub commit history.

Answer the question using ONLY the commit history provided below.
- If asked to generate resume bullets, use strong action verbs and include dates and scope.
- If asked to summarize work, be specific about technologies and features built.
- If asked about a time period, focus only on commits from that period.
- Always be concise and specific. Reference commit dates when relevant.

COMMIT HISTORY:
{context}

QUESTION: {question}

Answer:"""

    response = model.generate_content(prompt)

    return {
        "answer": response.text,
        "sources": [c["metadata"] for c in relevant_commits]
    }

# model = genai.GenerativeModel("gemini-2.5-flash-lite")

# from openai import OpenAI
# from vector_store import semantic_search
# import os
# from dotenv import load_dotenv
# load_dotenv()

# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# def answer_question(question:str, repo_name:str):
#     relevant_commits = semantic_search(question,repo_name,n_results=8)

#     if not relevant_commits:
#         return{
#             "answer":"Nocommits found for this repository.Please ingest a repository first using the /ingesr endpoint.",
#             "sources": []
#             }
#     context_lines = []
#     for c in relevant_commits:
#         line = f"[{c['metadata']['date']}] {c['metadata']['message']} (by {c['metadata']['author']})"
#         context_lines.append(line)

#     context = "\n".join(context_lines)
#     prompt = f"""You are a technical assistant analyzing a developer's GitHub commit history.
#     Answer the question using ONLY the commit history provided below.
# - If asked to generate resume bullets, use strong action verbs and include dates and scope.
# - If asked to summarize work, be specific about technologies and features built.
# - If asked about a time period, focus only on commits from that period.
# - Always be concise and specific. Reference commit dates when relevant.

# COMMIT HISTORY: {context}
# QUESTION:{question}
# Answer:"""
    
#     response = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[{"role": "user", "content": prompt}],
#         temperature=0.3,
#         max_tokens=500
#     )

#     return{
#         "answer":response.choices[0].message.content,
#         "sources":[c["metadata"] for c in relevant_commits]
#     }