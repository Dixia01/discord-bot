"""
Discord - Cheater Bot
======================
Özellikler:
  1. Mevcut rolsüz üyelere toplu "Cheater" rolü atar (başlangıçta bir kez)
  2. Sunucuya yeni katılanlara otomatik "Cheater" rolü verir
  3. Yeni katılanlara hoşgeldin mesajı gönderir

Kullanım:
  1. pip install discord.py
  2. BOT_TOKEN, GUILD_ID ve WELCOME_CHANNEL_ID değerlerini doldur
  3. python assign_role.py
"""

import discord
import asyncio
import os
BOT_TOKEN = os.environ.get("BOT_TOKEN")

# ─── AYARLAR ───────────────────────────────────────────────────────────────────
BOT_TOKEN = "MTUwODg0OTA4ODU0MjY3MDk2OQ.Gw6CG2.D2zVFM8ufwimlY2TSmR54NXpz1phcY4HDCe3rE"  # Discord Developer Portal > Bot > Token
GUILD_ID           = 1412364721029382176           # Sunucu ID (sağ tık → ID Kopyala)
WELCOME_CHANNEL_ID = 1508863719663337482         # Hoşgeldin mesajının atılacağı kanal ID'si
ROLE_NAME          = "Cheater"
# ───────────────────────────────────────────────────────────────────────────────

intents = discord.Intents.default()
intents.members = True

client = discord.Client(intents=intents)

async def get_or_create_role(guild):
    """Cheater rolünü getirir, yoksa oluşturur."""
    role = discord.utils.get(guild.roles, name=ROLE_NAME)
    if role is None:
        print(f"⚙️  '{ROLE_NAME}' rolü bulunamadı, otomatik oluşturuluyor...")
        role = await guild.create_role(
            name=ROLE_NAME,
            colour=discord.Colour.teal(),   # Yeşil-mavi ton 🟢🔵
            reason="Otomatik oluşturuldu"
        )
        print(f"✅ '{ROLE_NAME}' rolü oluşturuldu!")
    else:
        print(f"🎭 '{ROLE_NAME}' rolü zaten mevcut.")

        # Rengi güncelle (teal)
        await role.edit(colour=discord.Colour.teal())
        print(f"🎨 Rol rengi yeşil-maviye güncellendi.")

    return role

@client.event
async def on_ready():
    print(f"✅ Bot giriş yaptı: {client.user}")

    guild = client.get_guild(GUILD_ID)
    if guild is None:
        print("❌ Sunucu bulunamadı! GUILD_ID'yi kontrol et.")
        return

    print(f"🔍 Sunucu: {guild.name}")
    print(f"👥 Toplam Üye: {guild.member_count}")
    print("─" * 40)

    role = await get_or_create_role(guild)

    if role >= guild.me.top_role:
        print("❌ Bot bu rolü vermeye yetkili değil! Bot rolünü, Cheater rolünün üstüne taşı.")
        return

    print("🚀 Mevcut rolsüz üyeler taranıyor...")
    print("─" * 40)

    assigned = 0
    skipped  = 0
    failed   = 0

    async for member in guild.fetch_members(limit=None):
        if member.bot:
            continue

        user_roles = [r for r in member.roles if r.id != guild.id]

        if len(user_roles) == 0:
            try:
                await member.add_roles(role, reason="Toplu rol atama")
                assigned += 1
                print(f"  ✓ {member.display_name} → rol verildi")
                await asyncio.sleep(0.5)
            except discord.Forbidden:
                failed += 1
                print(f"  ✗ {member.display_name} → yetki hatası")
            except discord.HTTPException as e:
                failed += 1
                print(f"  ✗ {member.display_name} → hata: {e}")
        else:
            skipped += 1

    print("─" * 40)
    print(f"🎉 Toplu atama tamamlandı!")
    print(f"   Rol verilen : {assigned}")
    print(f"   Atlanan     : {skipped}  (zaten rolü var)")
    print(f"   Başarısız   : {failed}")
    print("─" * 40)
    print("👂 Yeni üyeler bekleniyor... (Botu kapatma!)")


@client.event
async def on_member_join(member):
    """Sunucuya yeni biri katıldığında çalışır."""
    guild = member.guild

    # Cheater rolünü ver
    role = discord.utils.get(guild.roles, name=ROLE_NAME)
    if role is None:
        role = await get_or_create_role(guild)

    try:
        await member.add_roles(role, reason="Yeni üye otomatik rol")
        print(f"  ✓ Yeni üye: {member.display_name} → Cheater rolü verildi")
    except discord.HTTPException as e:
        print(f"  ✗ {member.display_name} → rol verilemedi: {e}")

    # Hoşgeldin mesajı gönder
    channel = client.get_channel(WELCOME_CHANNEL_ID)
    if channel:
        await channel.send(
            f"👋 Welcome to the server, **{member.mention}**!\n"
            f"You've been tagged as a **Cheater** — you know what you did. 😏\n"
            f"Enjoy your stay... if you can. 😈"
        )


client.run(BOT_TOKEN)
