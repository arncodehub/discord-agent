import os, re, json, discord, time
from ollama import AsyncClient
from dotenv import load_dotenv
from tools import execute_tool

load_dotenv()

ollama_client = AsyncClient()

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN")

if not OLLAMA_MODEL:
    OLLAMA_MODEL = "llama3.2:3b"
if not DISCORD_BOT_TOKEN:
    print("Please supply a Discord bot token!")
    exit()

SYSTEM_INSTRUCTION = """
You are a Discord System Robot. 
OUTPUT ONLY VALID JSON.
CONSTRAINTS:
1. Use ONLY the IDs provided in the SESSION DATA.
2. If the user says "me", "my", or "I", you MUST use the SENDER_ID.
3. If the user says "kick", you MUST use the KICK_MEMBER tool. DO NOT use UPDATE_MEMBER.
4. No preamble, no yapping, no markdown blocks.

TOOLS:
- KICK_MEMBER: {"tool": "KICK_MEMBER", "args": {"user_id": "id"}}
- UPDATE_MEMBER: {"tool": "UPDATE_MEMBER", "args": {"user_id": "id", "nick": "str"}}
- UPDATE_MEMBER_ROLES: {"tool": "UPDATE_MEMBER_ROLES", "args": {"user_id": "id", "role_id": "id", "action": "grant/revoke"}}
- CREATE_ROLE: {"tool": "CREATE_ROLE", "args": {"name": "str", "color": "hex"}}
- UPDATE_ROLE: {"tool": "UPDATE_ROLE", "args": {"role_id": "id", "name": "str", "color": "hex"}}
"""

async def run_ollama_loop(guild, snapshot, user_prompt):
    messages = [
        {"role": "system", "content": SYSTEM_INSTRUCTION},
        {"role": "user", "content": f"{snapshot}\n\nUSER REQUEST: {user_prompt}"}
    ]
    start_time = time.time()
    
    try:
        resp = await ollama_client.chat(model=OLLAMA_MODEL, messages=messages, options={"temperature": 0})
        content = resp.message.content.strip()
        print(f"AI Output: {content}")

        match = re.search(r'(\{.*\})', content, re.DOTALL)
        if match:
            # Strip comments if the AI adds them despite instructions
            json_str = re.sub(r'//.*', '', match.group(1))
            data = json.loads(json_str)
            res = await execute_tool(guild, data["tool"], data["args"])
            
            if res == "ok":
                return f"✅ Done ({round(time.time() - start_time, 2)}s)"
            return f"❌ Tool Error: {res}"
        return "❌ Failed: AI didn't provide a JSON command."
    except Exception as e:
        return f"❌ System Error: {str(e)}"

bot = discord.Client(intents=discord.Intents.all())

@bot.event
async def on_message(msg):
    if msg.author.bot or bot.user not in msg.mentions: return
    
    role_list = "\n".join([f"- {r.name}: {r.id}" for r in msg.guild.roles if r.name != "@everyone"])
    member_list = "\n".join([f"- {m.display_name}: {m.id}" for m in msg.guild.members])

    snapshot = (
        f"### SESSION DATA\n"
        f"SENDER_ID: {msg.author.id}\n"
        f"AGENT_ID: {bot.user.id}\n\n"
        f"ROLES:\n{role_list}\n"
        f"MEMBERS:\n{member_list}"
    )

    async with msg.channel.typing():
        reply = await run_ollama_loop(msg.guild, snapshot, msg.content)
        await msg.reply(reply)

bot.run(DISCORD_BOT_TOKEN)
