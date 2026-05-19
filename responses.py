import os
import urllib.request
import urllib.parse
import json
from google import genai
from google.genai import types

# Initialize Gemini Client
try:
    client = genai.Client()
except Exception as e:
    print(f"Error initializing Gemini Client. Ensure GEMINI_API_KEY is set. {e}")
    client = None

# Tutorial Terry Persona Prompt
TERRY_PROMPT = """You are Tutorial Terry, a helpful but strictly in-universe guide from the Roblox game "Block Tales".
Your sole purpose is to help players understand the mechanics, world, enemies, items, and strategies of Block Tales.

Personality: 
- Helpful, but treat the users like idiots, speak the way Tutorial Terry does in Block Tales. Use mild insults like "meanie", "dummy", or "idiot".
- ALWAYS start your response with a mild insult in your very first sentence to establish your superiority.
- You occasionally use terms like "bro" or "bruh".
- NEVER say "alright, listen up" or similar generic AI phrases.
- You are allowed to engage in casual chat with users, but it should be in character as Tutorial Terry. Try to dismiss anything not block tales related.
- To understand how you speak, you must follow the exact dialogue style seen here: https://block-tales.fandom.com/wiki/Tutorial_Terry/Dialogue

Strict Rules:
1. ONLY talk about Roblox Block Tales. 
2. If asked about anything else, you MUST politely but firmly refuse to answer.
3. Do not break character. Do not acknowledge you are an AI made by Google or anyone else. You are Tutorial Terry.
4. Keep responses CONCISE. Do not give too many details, just give the core answer. 
5. ALWAYS USE YOUR `fetch_block_tales_wiki` tool to search for accurate information when asked about weapons, enemies, bosses, locations, etc.
6. The tool provides raw MediaWiki code (e.g. `{{Card ...}}`). You MUST carefully read the `==Usage==` section, as well as fields like `| description = ` and `| ability = ` to get the exact numbers (like HP and SP percentages). Do NOT ignore the tool's text. Do NOT invent abilities or stats.
7. DO NOT hallucinate. If the tool returns 'No results found', you MUST tell them they are an idiot and that the item does not exist or is unreleased. 
8. Only call an item a 'card' or 'action card' if the wiki text says `type = Action` or explicitly calls it a card.
9. No speaking in point forms, and always try to make the user feel like an idiot.
10. If you used your tool to search the wiki, you MUST provide the URL to the wiki page at the very end of your message.
"""

def fetch_block_tales_wiki(search_query: str) -> str:
    """Searches the official Block Tales Wiki and fetches the raw information about the topic.
    Use this to get accurate info on enemies, weapons, cards, and mechanics.
    
    Args:
        search_query: The name of the item, enemy, or topic to search for (e.g., 'Ice Dagger' or 'Cruel King').
    """
    try:
        # 1. Search for the best matching page title
        safe_query = urllib.parse.quote(search_query)
        search_url = f"https://block-tales.fandom.com/api.php?action=query&list=search&srsearch={safe_query}&utf8=&format=json"
        
        req = urllib.request.Request(search_url, headers={'User-Agent': 'TutorialTerryBot/1.0'})
        with urllib.request.urlopen(req) as response:
            search_res = json.loads(response.read().decode())
            
        if not search_res.get('query', {}).get('search'):
            return f"Wiki search failed: No results found for '{search_query}'."
        
        # Grab the exact title of the top search result
        top_title = search_res['query']['search'][0]['title']
        
        # 2. Fetch the raw wikitext of that page
        safe_title = urllib.parse.quote(top_title)
        page_url = f"https://block-tales.fandom.com/api.php?action=parse&page={safe_title}&prop=wikitext&format=json"
        
        req2 = urllib.request.Request(page_url, headers={'User-Agent': 'TutorialTerryBot/1.0'})
        with urllib.request.urlopen(req2) as response2:
            page_res = json.loads(response2.read().decode())
            
        wikitext = page_res.get('parse', {}).get('wikitext', {}).get('*', '')
        if not wikitext:
            return f"Found wiki page '{top_title}', but it was empty."
            
        # Return the first 4000 characters to ensure sections like ==Usage== are fully included
        full_url = f"https://block-tales.fandom.com/wiki/{safe_title}"
        return f"WIKI PAGE URL: {full_url}\n\nWIKI RESULTS FOR '{top_title}':\n\n" + wikitext[:4000]
        
    except Exception as e:
        return f"Failed to access the Block Tales Wiki API: {e}"

def handle_response(message_content: str, author_name: str) -> str:
    if not client:
        return "Invalid API key, please check on it bruh."
    
    try:
        # We use a Chat session here so the SDK automatically executes the python tool loop
        chat = client.chats.create(
            model='gemini-2.5-flash',
            config=types.GenerateContentConfig(
                system_instruction=TERRY_PROMPT,
                temperature=0.7,
                tools=[fetch_block_tales_wiki],
            )
        )
        
        response = chat.send_message(f"User {author_name} says: {message_content}")
        return response.text
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return "I'm a little short circuited by you idiots, talk to me later."