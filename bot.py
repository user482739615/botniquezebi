import discord
from discord.ext import commands
import re

# ===== CONFIGURATION =====
TOKEN = "MTUwMDE4MTI0NjU5MDk4MDIyNg.GOFetm.bfIMQVPVZC-9MRQkPUZN3BPr-FEI7PKrkTdBY8"                # Remplace par le token de ton bot
ROLE_NAME = "Soutien"                  # Nom exact du rôle sur ton serveur
TARGET_PATTERN = r"\.gg/gnHTsUbshE"    # Le pattern à chercher dans le statut
# =========================

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.presences = True          # Indispensable pour lire les statuts personnalisés
intents.message_content = True    # Optionnel, mais utile

bot = commands.Bot(command_prefix="!", intents=intents)

def has_target_pattern(status_text: str) -> bool:
    """Vérifie si le statut contient le pattern cible."""
    if not status_text:
        return False
    return re.search(TARGET_PATTERN, status_text, re.IGNORECASE) is not None

async def add_support_role(member: discord.Member):
    """Ajoute le rôle s'il n'est pas déjà présent."""
    role = discord.utils.get(member.guild.roles, name=ROLE_NAME)
    if role is None:
        print(f"⚠️ Le rôle '{ROLE_NAME}' n'existe pas sur le serveur. Crée-le d'abord.")
        return
    if role not in member.roles:
        await member.add_roles(role, reason="Statut contient .gg/gnHTsUbshE")
        print(f"✅ Rôle '{ROLE_NAME}' ajouté à {member.name}")

async def remove_support_role(member: discord.Member):
    """Retire le rôle s'il est présent."""
    role = discord.utils.get(member.guild.roles, name=ROLE_NAME)
    if role and role in member.roles:
        await member.remove_roles(role, reason="Statut ne correspond plus")
        print(f"❌ Rôle '{ROLE_NAME}' retiré à {member.name}")

@bot.event
async def on_ready():
    print(f"✅ Bot connecté en tant que {bot.user}")
    print(f"🔍 Surveillance du pattern : {TARGET_PATTERN}")

@bot.event
async def on_presence_update(before: discord.Member, after: discord.Member):
    # Récupérer les statuts personnalisés (avant / après)
    before_status = None
    after_status = None

    for activity in before.activities:
        if isinstance(activity, discord.CustomActivity):
            before_status = activity.name
            break

    for activity in after.activities:
        if isinstance(activity, discord.CustomActivity):
            after_status = activity.name
            break

    # Pas de changement significatif
    if before_status == after_status:
        return

    # Cas 1 : le nouveau statut contient le pattern → AJOUTER le rôle
    if after_status and has_target_pattern(after_status):
        await add_support_role(after)
    # Cas 2 : l'ancien statut contenait le pattern et le nouveau non → RETIRER
    elif before_status and has_target_pattern(before_status):
        await remove_support_role(after)

# Commande manuelle (optionnelle) pour forcer la vérification
@bot.command()
async def check_status(ctx, member: discord.Member = None):
    member = member or ctx.author
    current_status = None
    for activity in member.activities:
        if isinstance(activity, discord.CustomActivity):
            current_status = activity.name
            break
    if current_status and has_target_pattern(current_status):
        await add_support_role(member)
        await ctx.send(f"✅ Rôle '{ROLE_NAME}' attribué à {member.mention}")
    else:
        # Retire le rôle si présent (au cas où)
        role = discord.utils.get(member.guild.roles, name=ROLE_NAME)
        if role and role in member.roles:
            await remove_support_role(member)
            await ctx.send(f"❌ Rôle '{ROLE_NAME}' retiré à {member.mention}")
        else:
            await ctx.send(f"ℹ️ Statut de {member.mention} ne contient pas le pattern.")

bot.run(TOKEN)
