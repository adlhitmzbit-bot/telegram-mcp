import os
import httpx
from mcp.server.fastmcp import FastMCP

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

mcp = FastMCP(
    "Telegram Trading Assistant",
    host="0.0.0.0",
    port=int(os.getenv("PORT", "8000"))
)

def telegram_url(method):
    if not TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN is not configured")
    return f"https://api.telegram.org/bot{TOKEN}/{method}"


@mcp.tool()
async def check_bot():
    """Check Telegram bot connection and identity."""
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(telegram_url("getMe"))
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def get_channel_info():
    """Get information about the configured Telegram channel."""
    if not CHAT_ID:
        return "TELEGRAM_CHAT_ID is not configured"

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(
            telegram_url("getChat"),
            json={"chat_id": CHAT_ID}
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def send_channel_message(message: str):
    """Send a text message to the configured Telegram channel."""
    if not CHAT_ID:
        return "TELEGRAM_CHAT_ID is not configured"

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(
            telegram_url("sendMessage"),
            json={
                "chat_id": CHAT_ID,
                "text": message
            }
        )
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def get_new_channel_posts():
    """Retrieve pending new channel posts received by the bot."""
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(
            telegram_url("getUpdates"),
            params={
                "allowed_updates": '["channel_post","edited_channel_post"]',
                "limit": 50,
                "timeout": 10
            }
        )
        response.raise_for_status()
        data = response.json()

        if not data.get("ok"):
            return data

        posts = []
        for update in data.get("result", []):
            post = (
                update.get("channel_post")
                or update.get("edited_channel_post")
            )
            if post:
                posts.append(post)

        return posts


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
              
