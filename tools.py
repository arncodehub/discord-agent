import discord
from typing import Any

def _parse_snowflake(s: str) -> int | None:
    raw = str(s).strip().replace("<@", "").replace(">", "").replace("!", "").replace("&", "")
    return int(raw) if raw.isdigit() else None

def _parse_color(hex_str: str) -> discord.Color:
    try:
        clean_hex = str(hex_str).strip().lstrip('#')
        return discord.Color(int(clean_hex, 16))
    except:
        return discord.Color.default()

async def execute_tool(guild: discord.Guild, name: str, args: dict[str, Any]) -> str:
    reason = "v0.1.0 Agent Action"
    try:
        mid = _parse_snowflake(str(args.get("user_id", args.get("member_id", ""))))
        rid = _parse_snowflake(str(args.get("role_id", "")))

        if name == "KICK_MEMBER":
            member = guild.get_member(mid) or (await guild.fetch_member(mid))
            await member.kick(reason=reason)
            return "ok"

        if name == "UPDATE_MEMBER_ROLES":
            member = guild.get_member(mid) or (await guild.fetch_member(mid))
            role = guild.get_role(rid)
            if args.get("action") == "grant":
                await member.add_roles(role, reason=reason)
            else:
                await member.remove_roles(role, reason=reason)
            return "ok"

        if name == "UPDATE_MEMBER":
            member = guild.get_member(mid) or (await guild.fetch_member(mid))
            new_nick = args.get("nick", "")
            # Safety block: Stop the AI from renaming people to 'Agent'
            if new_nick.lower() == "agent" or new_nick == guild.me.display_name:
                return "ERROR: Cannot rename user to the Agent's identity."
            if "nick" in args: 
                await member.edit(nick=new_nick)
            return "ok"

        if name == "CREATE_ROLE":
            color_val = _parse_color(args.get("color", "000000"))
            await guild.create_role(name=args.get("name", "new-role"), color=color_val)
            return "ok"

        if name == "UPDATE_ROLE":
            role = guild.get_role(rid)
            if not role: return "ERROR: Role not found."
            edit_kwargs = {}
            
            # Change this: only update if the name is NOT an empty string
            if args.get("name"): 
                edit_kwargs["name"] = args["name"]
                
            if "color" in args: 
                edit_kwargs["color"] = _parse_color(args["color"])
                
            if edit_kwargs:
                await role.edit(**edit_kwargs)
                return "ok"
            return "ERROR: No valid changes provided."

        return f"ERROR: Unknown Tool {name}"
    except discord.Forbidden:
        return "ERROR: 403 Forbidden"
    except Exception as e:
        return f"ERROR: {str(e)}"
        