from discord_webhook import DiscordWebhook, DiscordEmbed


def format_big_number(num):
    if not isinstance(num, (int, float)):
        return num
    if abs(num) < 1000:
        return str(num)

    suffixes = ['K', 'M', 'B', 'T']
    num_abs = abs(num)
    sign = '-' if num < 0 else ''

    for i, suffix in enumerate(suffixes):
        if num_abs < 1000 ** (i + 2):
            formatted = f'{num_abs / 1000 ** (i + 1):.1f}'.rstrip('0').rstrip('.')
            return f'{sign}{formatted}{suffix}'

    return str(num)


def send_webhook_embed(webhook, embed, bot_name, bot_avatar, role_id=0):
    content = f"<@&{role_id}>" if role_id > 0 else ""
    wh = DiscordWebhook(url=webhook, username=bot_name, avatar_url=bot_avatar, content=content)
    wh.add_embed(embed)
    wh.execute()


def send_webhook_text(webhook, content, bot_name, bot_avatar):
    wh = DiscordWebhook(url=webhook, username=bot_name, avatar_url=bot_avatar, content=content)
    wh.execute()
