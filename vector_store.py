
import chromadb
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
chroma_client = chromadb.PersistentClient(path="./chroma_db")

def get_or_create_collection(repo_name: str):
    safe_name = repo_name.replace("/", "-").replace("_", "-").lower()
    safe_name = "".join(c for c in safe_name if c.isalnum() or c == "-")
    if len(safe_name) < 3:
        safe_name = "repo-" + safe_name
    return chroma_client.get_or_create_collection(name=safe_name)

def embed_text(text: str):
    result = genai.embed_content(
        model="models/gemini-embedding-001",
        content=text,
        task_type="retrieval_document"
    )
    return result["embedding"]

def embed_query(text: str):
    # Queries use a slightly different task_type than documents
    result = genai.embed_content(
        model="models/gemini-embedding-001",
        content=text,
        task_type="retrieval_query"
    )
    return result["embedding"]

def ingest_commits(commits: list, repo_name: str):
    collection = get_or_create_collection(repo_name)

    ids = []
    embeddings = []
    documents = []
    metadatas = []

    for i, commit in enumerate(commits):
        text = f"{commit['date'][:10]} — {commit['message']}"

        ids.append(commit["sha"] + str(i))
        embeddings.append(embed_text(text))
        documents.append(text)
        metadatas.append({
            "date": commit["date"][:10],
            "author": commit["author"],
            "url": commit["url"],
            "message": commit["message"][:500]
        })

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas
    )

    return len(ids)

def semantic_search(query: str, repo_name: str, n_results: int = 8):
    collection = get_or_create_collection(repo_name)
    query_embedding = embed_query(query)

    count = collection.count()
    if count == 0:
        return []

    actual_n = min(n_results, count)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=actual_n
    )

    output = []
    for i in range(len(results["documents"][0])):
        output.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i]
        })

    return output





# import chromadb
# from openai import OpenAI
# import os
# from dotenv import load_dotenv

# load_dotenv()

# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
# chroma_client = chromadb.PersistentClient(path="./chroma_db")

# def get_or_create_collection(repo_name:str):
#     safe_name = repo_name.replace("/","-").replace("_","-").lower()
#     safe_name= "".join(c for c in safe_name if c.isalnum() or c == "-")
#     if len(safe_name)<3:
#         safe_name="repo-" + safe_name
#     return chroma_client.get_or_create_collection(name=safe_name)


# def embed_text(text:str):
#     response =client.embeddings.create(
#         model="text-embedding-3-small",
#         input=text
#     )
#     return response.data[0].embedding

# def ingest_commits(commits:list, repo_name:str):
#     collection = get_or_create_collection(repo_name)
#     ids=[]
#     embeddings=[]
#     documents =[]
#     metadatas=[]

#     for i, commit in enumerate(commits):
#         text= f"{commit['date'][:10]}-{commit['message']}"

#         ids.append(commit["sha"]+str(i))
#         embeddings.append(embed_text(text))
#         documents.append(text)
#         metadatas.append({
#             "date": commit["date"][:10],
#             "author": commit["author"],
#             "url": commit["url"],
#             "message": commit["message"][:500]
#         })

#         collection.upsert(
#             ids=ids,
#         embeddings=embeddings,
#         documents=documents,
#         metadatas=metadatas
#         )
#     return len(ids)

# def semantic_search(query:str,repo_name:str,n_results:int=8):
#     collection = get_or_create_collection(repo_name)
#     query_embedding = embed_text(query)

#     count = collection.count()
#     if count == 0:
#         return []
    
#     actual_n = min(n_results,count)

#     results = collection.query(
#         query_embeddings=[query_embedding],
#         n_results=actual_n
#     )

#     output = []
#     for i in range(len(results["documents"][0])):
#         output.append({
#             "text": results["documents"][0][i],
#             "metadata":results["metadatas"][0][i]
#         })

#         return output











