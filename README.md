# Discord Agent

Discord bot using `discord.py` and **Ollama** (local) with tool calling. No cloud API keys or rate limits.

It is an agent because you talk to it in a server channel with instructions, and it uses the local model to execute tasks in your server.

ex.
You: "Make a role called Moderator."
Agent: *makes the Moderator role*

## Setup

1. **Ollama (local)**

   - Install [Ollama](https://ollama.com) and pull the model (default: `llama3.2:3b`).
     ```bash
     ollama pull llama3.2:3b
     ```
   - With `llama3.2:3b` the bot runs with tools.
   - You may use any other model, just modify `.env` as applicable.
   - Leave Ollama running (default: `http://localhost:11434`).

2. **Environment**

   - Copy `.env.example` to `.env` and set:
     - `DISCORD_BOT_TOKEN` — your Discord bot token  
     - `OLLAMA_MODEL` — default `llama3.2:3b`
   - No API key needed for Ollama.

3. **Install**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run**

   ```bash
   python bot.py
   ```

5. **Discord**

   - Make sure all privileged intents are enabled in Discord Developer Portal.
   - Add the bot to a server.
   - Make sure the bot's role is at the top of your server's hierarchy.
   - Make sure the bot's role has Administrator permissions.

## Behavior

- **Trigger:** The bot replies when @mentioned.
- **Tools:** The model can use Discord tools (kick, roles, nicknames, list roles/members). Tool results and errors are fed back until a final text reply.
- **/stfu:** Slash command. Sets a per-channel halt; the tool loop checks this before every tool call and, if set, stops and replies: "Sorry, I'll shut up."

## Commands

- `/stfu` — Halt bot tool use in this channel (replies with "Sorry, I'll shut up." when a tool would run).

## Tools

The bot currently has these tools available to it:

- CREATE_ROLE: Creates a role with a name and color.
- UPDATE_ROLE: Changes the name or color of a role.
- UPDATE_MEMBER_ROLES: Grants or revokes a role from a member.
- UPDATE_MEMBER: Changes the per-server nickname of a member.
- KICK_MEMBER: Kicks a member from the server.
