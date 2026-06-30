import requests
import os
from dotenv import load_dotenv

load_dotenv()

def get_commits(owner:str, repo:str,max_commits: int = 100 ):
    # headers = {"Authorization":f"token{os.getenv('GITHUB_TOKEN')}"}
    headers={}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers={"Authorization": f"token {token}"}
    url = f"https://api.github.com/repos/{owner}/{repo}/commits"

    commits =[]
    page = 1

    while len(commits) < max_commits:
        res = requests.get(url,headers=headers,params={"page":page,"per_page":30})
        data = res.json()

        if not data or isinstance(data,dict):
            break
        for item in data:
            commit_message = item["commit"]["message"]
            commits.append({
                "sha":item["sha"][:7],
                "message":commit_message,
                "author":item["commit"]["author"]["name"],
                "date":item["commit"]["author"]["date"],
                "url":item["html_url"]
            })

        page+= 1

        if len(data) < 30:
               break

    return commits[:max_commits]
            
       
    
       
        
                                           
    
    