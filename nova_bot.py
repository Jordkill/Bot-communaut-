# pip install -U discord.py   puis   python nova_bot.py   puis /setup sur le serveur
import os, io, re, json, time, random, asyncio, datetime as dt
from collections import defaultdict, deque
import discord
from discord import app_commands as ac, ui
from discord.ext import commands, tasks

P = discord.Permissions

def L(x): return x.split('|')
SECTIONS = [
 ("Staff",0xe74c3c,False,L("👑 Fondateur|👑 Co-Fondateur|💎 Administrateur|🔱 Responsable Staff|🛡️ Modérateur|🧪 Modérateur Test|🎫 Support|🎉 Animateur|🤝 Responsable Partenariats|🛠️ Développeur|🖌️ Graphiste|🎬 Monteur")),
 ("Grades",0x9b59b6,False,L("🌟 VIP|💠 VIP+|🚀 Booster+|🏅 Légende|🔥 Très actif|💬 Actif|🌸 Membre|🐣 Nouveau|🤝 Partenaire|📹 Créateur|🔴 Streamer|🤖 Bots")),
 ("Jeux",0x2ecc71,True,L("🎮 Gamer|🔫 Valorant|⛏️ Minecraft|🏗️ Fortnite|⚽ EA FC|🧱 Roblox|🚗 GTA V|🏎️ Rocket League|🎯 CS2|🧙 League of Legends|🦸 Overwatch|🪂 Warzone|🔺 Apex|🐉 Genshin|🌾 Stardew Valley|🔪 Among Us|💀 Dead by Daylight|⚔️ Clash Royale|🌵 Brawl Stars|🏝️ Sea of Thieves|🦖 ARK|🔧 Rust|👻 Phasmophobia|🐾 Pokémon")),
 ("Plateformes",0x3498db,True,L("🖥️ PC|🟦 PlayStation|🟩 Xbox|🟥 Switch|📱 Mobile|🥽 VR|🕹️ Rétro")),
 ("Passions",0xe67e22,True,L("🎨 Artiste|🎵 Mélomane|📺 Otaku|📚 Lecteur|🍿 Cinéphile|📸 Photographe|🍳 Cuisinier|⚽ Sportif|💻 Codeur|✈️ Voyageur|🐶 Ami des chiens|🐱 Ami des chats|🚘 Fan d'autos|✍️ Écrivain|🎤 Chanteur|💃 Danseur")),
 ("Notifications",0xfee75c,True,L("🔔 Events|🎁 Giveaways|📣 Annonces|🆕 Nouveautés|🤝 Partenariats|🔴 Lives|📊 Sondages|🎬 Soirées film|🏆 Tournois")),
 ("Couleurs",0xff6b81,True,L("❤️ Rouge|🧡 Orange|💛 Jaune|💚 Vert|💙 Bleu|💜 Violet|🖤 Noir|🤍 Blanc|🩷 Rose|🩵 Cyan")),
 ("Personnalité",0x1abc9c,True,L("😂 Rigolo|😴 Dormeur|🦉 Couche-tard|🐓 Lève-tôt|🤫 Discret|🗣️ Pipelette|😎 Chill|🤓 Intello|😈 Farceur|🥰 Gentil|🧠 Stratège|🤡 Clown|🐢 Toujours en retard|⚡ Hyperactif|🫠 Fatigué")),
 ("Inutiles",0x95a5a6,True,L("🥔 Patate|🍞 Mangeur de pain|🧦 Chaussette perdue|🦆 Canard officiel|🍍 Team pizza ananas|🚫 Anti pizza ananas|🥐 Team pain au chocolat|🥖 Team chocolatine|🧀 Fromage|🪑 Chaise|🐌 Escargot turbo|🛌 Pro de la sieste|📶 0 barre de wifi|🔋 1 % de batterie|🤷 Je sais pas|👀 Lurker|🍕 Pizza|🥑 Avocat sans diplôme|🦄 Licorne|🗿 Moaï|🐸 Grenouille|🌵 Cactus|🧃 Jus de pomme|🚽 Roi du trône")),
]
SEP = lambda t: f"--------Nova {t} Rôles--------"
ROLES = [(n,c) for t,c,a,r in SECTIONS for n in [SEP(t)]+r]
STAFF = ["👑 Fondateur","💎 Administrateur","🛡️ Modérateur"]
AFFICHES = STAFF + ["👑 Co-Fondateur","🎫 Support","🌟 VIP","🚀 Booster+","🌸 Membre","🤖 Bots"]

NB_VOCAUX = 50  # 50 = maximum par catégorie Discord

# (catégorie, accès, salons texte, salons vocaux)
PLAN = [
 ("⛩️ ACCUEIL","entree",["📜・règlement","✅・vérification"],[]),
 ("📢 INFORMATIONS","lecture",["📣・annonces","👋・bienvenue","🆕・nouveautés","🤝・partenariats","🎭・rôles"],[]),
 ("💬 DISCUSSIONS","membre",["💬・général","🙋・présentations","😂・memes","📸・photos","🐾・animaux","🍜・cuisine","🌙・nuit"],[]),
 ("🎮 GAMING","membre",["🎯・recherche-joueurs","🔫・valorant","⛏️・minecraft","🏗️・fortnite","⚽・ea-fc","🧱・roblox"],["🎮・Gaming 1","🎮・Gaming 2","🏆・Ranked"]),
 ("🎨 CRÉATIONS","membre",["🖌️・dessins","🎬・vidéos","🎵・musique","📺・animes-mangas","🍿・films-séries"],[]),
 ("🎉 ÉVÉNEMENTS","membre",["📅・events","🎁・giveaways","🧮・comptage","🤖・commandes-bots"],["🎤・Scène events","🍿・Cinéma"]),
 ("🔊 VOCAUX","membre",["🔇・sans-micro"],["➕ Créer ton vocal","☕・Chill 1","☕・Chill 2","🎧・Musique","👥・Duo"]),
 ("🎫 SUPPORT","membre",["🎫・tickets","💡・suggestions"],[]),
 ("🛡️ STAFF","staff",["📋・staff-chat","🚨・logs","📂・dossiers"],["🔒・Réunion staff"]),
 ("🔢 VOCAUX NUMÉROTÉS","membre",[],[f"🔊・Vocal {n}" for n in range(1, NB_VOCAUX+1)]),
 ("💤 AFK","membre",[],["💤・AFK"]),
]

def droits(g, acces):
    r = lambda n: discord.utils.get(g.roles, name=n)
    o = {g.default_role: discord.PermissionOverwrite(view_channel=acces=="entree", send_messages=False if acces in ("entree","lecture") else None)}
    if acces in ("membre","lecture"):
        o[r("🌸 Membre")] = discord.PermissionOverwrite(view_channel=True)
    for n in STAFF:
        o[r(n)] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
    o[g.me] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
    return o

class Verif(ui.View):
    def __init__(self): super().__init__(timeout=None)
    @ui.button(label="Je valide le règlement", emoji="✅", style=discord.ButtonStyle.success, custom_id="verif")
    async def ok(self, i, b):
        await i.response.defer(ephemeral=True)
        noms = ["🌸 Membre"] + [SEP(x[0]) for x in SECTIONS if x[0] != "Staff"]
        await i.user.add_roles(*[r for n in noms if (r := discord.utils.get(i.guild.roles, name=n))])
        await i.followup.send("Bienvenue ! 🌸", ephemeral=True)

# ---------------- RÔLES (boutons) ----------------
def au_choix(): return [(t, r) for t, c, a, r in SECTIONS if a]

class Choix(ui.View):
    def __init__(self, membre, titre, noms):
        super().__init__(timeout=180)
        a = {r.name for r in membre.roles}
        s = ui.Select(placeholder=f"Rôles {titre}", min_values=0, max_values=len(noms),
                      options=[discord.SelectOption(label=x, default=x in a) for x in noms])
        async def valider(i):
            await i.response.defer()
            for x in noms:
                r = discord.utils.get(i.guild.roles, name=x)
                if r: await (i.user.add_roles if x in s.values else i.user.remove_roles)(r)
            await i.edit_original_response(embed=emb("✅ Rôles mis à jour", ", ".join(s.values) or "Aucun rôle"))
        s.callback = valider; self.add_item(s)

class Categories(ui.View):
    def __init__(self):
        super().__init__(timeout=180)
        for titre, noms in au_choix():
            bouton = ui.Button(label=titre, style=discord.ButtonStyle.secondary)
            async def ouvrir(i, titre=titre, noms=noms):
                await i.response.edit_message(embed=emb(f"🎭 {titre}", "Coche ou décoche tes rôles."), view=Choix(i.user, titre, noms))
            bouton.callback = ouvrir; self.add_item(bouton)

class PanneauRoles(ui.View):
    def __init__(self): super().__init__(timeout=None)
    @ui.button(label="Choisir mes rôles", emoji="🎭", custom_id="p_roles", style=discord.ButtonStyle.primary)
    async def go(self, i, b):
        await i.response.send_message(embed=emb("🎭 Tes rôles", "Choisis une catégorie."), view=Categories(), ephemeral=True)

FICHIER = "/data/nova_data.json" if os.path.isdir("/data") else "nova_data.json"  # /data : conservé chez l'hébergeur
D = defaultdict(dict)
if os.path.exists(FICHIER):
    with open(FICHIER, encoding="utf-8") as f: D.update(json.load(f))
def save():
    with open(FICHIER, "w", encoding="utf-8") as f: json.dump(D, f, ensure_ascii=False)
def cle(g, u): return f"{g.id}-{u.id}"
def emb(t, d="", c=0xffb7c5): return discord.Embed(title=t, description=d, color=c)
def est_staff(m, support=False):
    noms = STAFF + (["🎫 Support"] if support else [])
    return m.guild_permissions.administrator or any(r.name in noms for r in m.roles)
def salon(g, cfg, nom):
    return g.get_channel(D["cfg"].get(f"{g.id}-{cfg}", 0)) or discord.utils.get(g.text_channels, name=nom)
async def log(g, titre, texte, fichier=None):
    c = salon(g, "logs", "🚨・logs")
    if c: await c.send(embed=emb(titre, texte[:4000], 0x5865f2), **({"file": fichier} if fichier else {}))

async def vocal_temp(m, avant, apres):
    if apres.channel and apres.channel.name == "➕ Créer ton vocal":
        c = await m.guild.create_voice_channel(f"🔊 Salon de {m.display_name}", category=apres.channel.category, overwrites=apres.channel.overwrites)
        await m.move_to(c)
    if avant.channel and avant.channel.name.startswith("🔊 Salon de ") and not avant.channel.members:
        await avant.channel.delete()

# ---------------- INSTALLATION ----------------
@ac.command(name="setup", description="Construit tout le serveur")
@ac.guild_only()
@ac.default_permissions(administrator=True)
async def setup(i: discord.Interaction):
    g = i.guild
    if i.user.id != g.owner_id:
        return await i.response.send_message("Réservé au propriétaire.", ephemeral=True)
    await i.response.send_message("Construction en cours…", ephemeral=True)
    for nom, couleur in ROLES:
        if not discord.utils.get(g.roles, name=nom):
            perms = P(administrator=True) if nom in STAFF[:2] else P(kick_members=True, ban_members=True, moderate_members=True, manage_messages=True) if nom == STAFF[2] else P.none()
            await g.create_role(name=nom, colour=discord.Colour(couleur), permissions=perms, hoist=nom in AFFICHES)
    for cat, acces, textes, vocaux in PLAN:
        c = discord.utils.get(g.categories, name=cat) or await g.create_category(cat, overwrites=droits(g, acces))
        for n in textes:
            if discord.utils.get(c.text_channels, name=n): continue
            s = await g.create_text_channel(n, category=c, overwrites=c.overwrites)
            if "règlement" in n: await s.send(embed=emb("📜 Règlement", "**1.** Respect de tous\n**2.** Pas de spam ni de pub\n**3.** Pas de contenu choquant\n**4.** Écoute le staff"))
            if "vérification" in n: await poster(s, "verification")
            if "rôles" in n: await poster(s, "roles")
            if "tickets" in n: await poster(s, "tickets")
        for n in vocaux:
            if not discord.utils.get(c.voice_channels, name=n):
                await g.create_voice_channel(n, category=c, overwrites=c.overwrites)
    await g.edit(afk_channel=discord.utils.get(g.voice_channels, name="💤・AFK"), afk_timeout=300)
    await i.channel.send("✅ Serveur prêt !")

# ---------------- TICKETS ----------------
TYPES = {"Aide":"🙋", "Signalement":"🚨", "Partenariat":"🤝", "Candidature":"📝", "Autre":"❓"}
def proprio(c):
    m = re.match(r"owner:(\d+)", c.topic or "")
    return int(m[1]) if m else None

async def transcript(c):
    lignes = [f"[{m.created_at:%d/%m %H:%M}] {m.author}: {m.clean_content} {' '.join(a.url for a in m.attachments)}"
              async for m in c.history(limit=None, oldest_first=True)]
    return discord.File(io.BytesIO("\n".join(lignes).encode()), f"{c.name}.txt")

async def fermer(c, par):
    uid = proprio(c)
    if not uid or c.name.startswith("ferme-"): return
    u = c.guild.get_member(uid)
    if u: await c.set_permissions(u, view_channel=False)
    await c.edit(name=c.name.replace("ticket-", "ferme-"))
    await c.send(embed=emb("🔒 Ticket fermé", f"Par {par.mention}"), view=Ferme())
    await log(c.guild, "🔒 Ticket fermé", f"{c.name} par {par}", await transcript(c))

class Motif(ui.Modal):
    raison = ui.TextInput(label="Explique ta demande", style=discord.TextStyle.paragraph, max_length=1000)
    def __init__(self, genre):
        super().__init__(title=f"Ticket {genre}"); self.genre = genre
    async def on_submit(self, i):
        await i.response.defer(ephemeral=True)
        g = i.guild
        for c in g.text_channels:
            if proprio(c) == i.user.id and c.name.startswith("ticket-"):
                return await i.followup.send(f"Tu as déjà un ticket : {c.mention}", ephemeral=True)
        n = D["tickets"].get(str(g.id), 0) + 1; D["tickets"][str(g.id)] = n; save()
        o = droits(g, "staff")
        sup = discord.utils.get(g.roles, name="🎫 Support")
        for x in (i.user, sup):
            if x: o[x] = discord.PermissionOverwrite(view_channel=True, send_messages=True, attach_files=True)
        cat = discord.utils.get(g.categories, name="🎫 SUPPORT")
        c = await g.create_text_channel(f"ticket-{n:04}", category=cat, overwrites=o, topic=f"owner:{i.user.id}")
        e = emb(f"{TYPES[self.genre]} {self.genre}", self.raison.value)
        await c.send(f"{i.user.mention} {sup.mention if sup else ''}", embed=e, view=Actions())
        await log(g, "🎫 Ticket ouvert", f"{c.mention} par {i.user} ({self.genre})")
        await i.followup.send(f"Ton ticket : {c.mention}", ephemeral=True)

class TypeTicket(ui.View):
    def __init__(self): super().__init__(timeout=180)
    @ui.select(placeholder="Type de demande", options=[discord.SelectOption(label=k, emoji=v) for k, v in TYPES.items()])
    async def choix(self, i, s): await i.response.send_modal(Motif(s.values[0]))

class Panneau(ui.View):
    def __init__(self): super().__init__(timeout=None)
    @ui.button(label="Ouvrir un ticket", emoji="🎫", custom_id="p_ticket", style=discord.ButtonStyle.primary)
    async def go(self, i, b):
        await i.response.send_message("Quel est le sujet ?", view=TypeTicket(), ephemeral=True)

PANNEAUX = {
    "tickets": ("🎫 Support", "Besoin d'aide ? Clique sur le bouton, un salon privé sera créé pour toi.", Panneau),
    "roles": ("🎭 Rôles", "Personnalise ton profil en quelques clics.", PanneauRoles),
    "verification": ("✅ Vérification", "Lis le règlement puis clique pour accéder au serveur.", Verif),
}
async def poster(salon_, nom):
    titre, texte, vue = PANNEAUX[nom]
    await salon_.send(embed=emb(titre, texte), view=vue())

class Actions(ui.View):
    def __init__(self): super().__init__(timeout=None)
    @ui.button(label="Prendre en charge", emoji="🙋", custom_id="t_claim", style=discord.ButtonStyle.success)
    async def claim(self, i, b):
        if not est_staff(i.user, True): return await i.response.send_message("Réservé au staff.", ephemeral=True)
        await i.response.send_message(f"🙋 Ticket pris en charge par {i.user.mention}")
    @ui.button(label="Fermer", emoji="🔒", custom_id="t_close", style=discord.ButtonStyle.danger)
    async def close(self, i, b):
        await i.response.send_message("Fermeture…", ephemeral=True); await fermer(i.channel, i.user)

class Ferme(ui.View):
    def __init__(self): super().__init__(timeout=None)
    async def interaction_check(self, i):
        if est_staff(i.user, True): return True
        await i.response.send_message("Réservé au staff.", ephemeral=True); return False
    @ui.button(label="Rouvrir", emoji="🔓", custom_id="t_open")
    async def rouvrir(self, i, b):
        await i.response.defer()
        u = i.guild.get_member(proprio(i.channel))
        if u: await i.channel.set_permissions(u, view_channel=True, send_messages=True)
        await i.channel.edit(name=i.channel.name.replace("ferme-", "ticket-"))
        await i.followup.send("🔓 Ticket rouvert", view=Actions())
    @ui.button(label="Transcript", emoji="📄", custom_id="t_trans")
    async def trans(self, i, b):
        await i.response.defer(ephemeral=True)
        await i.followup.send(file=await transcript(i.channel), ephemeral=True)
    @ui.button(label="Supprimer", emoji="🗑️", custom_id="t_del", style=discord.ButtonStyle.danger)
    async def suppr(self, i, b):
        await i.response.send_message("Suppression…")
        await log(i.guild, "🗑️ Ticket supprimé", f"{i.channel.name} par {i.user}", await transcript(i.channel))
        await i.channel.delete()

# ---------------- GIVEAWAYS ----------------
class Participer(ui.View):
    def __init__(self): super().__init__(timeout=None)
    @ui.button(label="Participer", emoji="🎉", custom_id="gw", style=discord.ButtonStyle.primary)
    async def go(self, i, b):
        g = D["gw"].get(str(i.message.id))
        if not g or g["fini"]: return await i.response.send_message("Terminé.", ephemeral=True)
        if i.user.id not in g["p"]: g["p"].append(i.user.id); save()
        await i.response.send_message(f"Tu participes ! ({len(g['p'])} inscrits)", ephemeral=True)

async def tirer(mid):
    g = D["gw"][mid]; c = bot.get_channel(g["salon"])
    gagnants = random.sample(g["p"], min(g["n"], len(g["p"])))
    g["fini"] = True; save()
    if c: await c.send(f"🎉 **{g['lot']}** : " + (", ".join(f"<@{x}>" for x in gagnants) or "aucun participant"))

@tasks.loop(seconds=15)
async def horloge():
    for mid, g in list(D["gw"].items()):
        if not g["fini"] and time.time() >= g["fin"]: await tirer(mid)

@horloge.before_loop
async def attendre(): await bot.wait_until_ready()

# ---------------- BOT ----------------
class Nova(commands.Bot):
    async def setup_hook(self):
        for v in [Verif(), PanneauRoles(), Panneau(), Actions(), Ferme(), Participer()]: self.add_view(v)
        horloge.start()
    async def on_ready(self):
        for g in self.guilds:
            self.tree.copy_global_to(guild=g); await self.tree.sync(guild=g)
        print("Nova est prêt")

intents = discord.Intents.default(); intents.members = True; intents.message_content = True
bot = Nova(command_prefix="!", intents=intents, help_command=None,
           allowed_mentions=discord.AllowedMentions(everyone=False, roles=True))
bot.tree.add_command(setup)

# ---------------- COMMANDES STAFF (!) ----------------
def staff(support=False):
    return commands.check(lambda ctx: ctx.guild is not None and est_staff(ctx.author, support))
def duree(t):
    m = re.fullmatch(r"(\d+)([smhj])", t)
    if not m: raise commands.BadArgument("Durée : 30s, 10m, 2h ou 1j")
    return int(m[1]) * {"s":1, "m":60, "h":3600, "j":86400}[m[2]]
def verifier(ctx, m):
    if m == ctx.guild.owner or m == ctx.guild.me or (ctx.author != ctx.guild.owner and m.top_role >= ctx.author.top_role):
        raise commands.BadArgument("Tu ne peux pas agir sur ce membre.")
async def ok(ctx, texte, journal=True):
    await ctx.send(embed=emb("✅ Fait", texte, 0x2ecc71))
    if journal: await log(ctx.guild, f"🛡️ !{ctx.command}", f"{ctx.author} : {texte}")

@bot.hybrid_command()
@staff()
async def ban(ctx, m: discord.Member, *, raison="Aucune"):
    verifier(ctx, m); await m.ban(reason=raison); await ok(ctx, f"{m} banni. Raison : {raison}")
@bot.hybrid_command()
@staff()
async def unban(ctx, user_id: str):
    if not user_id.isdigit(): raise commands.BadArgument("ID invalide.")
    await ctx.guild.unban(discord.Object(int(user_id))); await ok(ctx, f"{user_id} débanni")
@bot.hybrid_command()
@staff()
async def kick(ctx, m: discord.Member, *, raison="Aucune"):
    verifier(ctx, m); await m.kick(reason=raison); await ok(ctx, f"{m} expulsé. Raison : {raison}")
@bot.hybrid_command()
@staff()
async def mute(ctx, m: discord.Member, temps="10m", *, raison="Aucune"):
    verifier(ctx, m); s = min(duree(temps), 28*86400)
    await m.timeout(dt.timedelta(seconds=s), reason=raison); await ok(ctx, f"{m.mention} muet {temps}. Raison : {raison}")
@bot.hybrid_command()
@staff()
async def unmute(ctx, m: discord.Member):
    verifier(ctx, m); await m.timeout(None); await ok(ctx, f"{m.mention} peut reparler")
@bot.hybrid_command()
@staff()
async def warn(ctx, m: discord.Member, *, raison="Aucune"):
    verifier(ctx, m); l = D["warns"].setdefault(cle(ctx.guild, m), []); l.append(raison); save()
    await ok(ctx, f"{m.mention} averti ({len(l)}) : {raison}")
    if len(l) == 3: await m.timeout(dt.timedelta(hours=1)); await ctx.send("⏳ 3 avertissements : muet 1 h")
@bot.hybrid_command()
@staff()
async def warns(ctx, m: discord.Member):
    l = D["warns"].get(cle(ctx.guild, m), [])
    await ctx.send(embed=emb(f"⚠️ Avertissements de {m}", "\n".join(f"{n}. {r}" for n, r in enumerate(l, 1)) or "Aucun"))
@bot.hybrid_command()
@staff()
async def unwarn(ctx, m: discord.Member):
    l = D["warns"].get(cle(ctx.guild, m), [])
    if l: l.pop(); save()
    await ok(ctx, f"Il reste {len(l)} avertissement(s) à {m}")
@bot.hybrid_command()
@staff()
async def clear(ctx, n: int = 10):
    extra = 0 if ctx.interaction else 1
    total = len(await ctx.channel.purge(limit=max(1, min(n, 100)) + extra)) - extra
    await ctx.send(f"🧹 {total} messages supprimés", delete_after=5)
    await log(ctx.guild, "🧹 clear", f"{ctx.author} : {total} dans {ctx.channel}")
async def ecrire(ctx, valeur):
    for r in (ctx.guild.default_role, discord.utils.get(ctx.guild.roles, name="🌸 Membre")):
        if r:
            o = ctx.channel.overwrites_for(r); o.send_messages = valeur
            await ctx.channel.set_permissions(r, overwrite=o)
@bot.hybrid_command()
@staff()
async def lock(ctx): await ecrire(ctx, False); await ok(ctx, "🔒 Salon verrouillé")
@bot.hybrid_command()
@staff()
async def unlock(ctx): await ecrire(ctx, None); await ok(ctx, "🔓 Salon déverrouillé")
@bot.hybrid_command()
@staff()
async def slowmode(ctx, s: int = 0):
    await ctx.channel.edit(slowmode_delay=max(0, min(s, 21600))); await ok(ctx, f"Mode lent : {s} s")
@bot.hybrid_command()
@staff()
async def nick(ctx, m: discord.Member, *, nom=None):
    verifier(ctx, m); await m.edit(nick=nom); await ok(ctx, f"Pseudo de {m} changé")
def role_permis(ctx, r):
    if ctx.author != ctx.guild.owner and r >= ctx.author.top_role: raise commands.BadArgument("Ce rôle est trop haut pour toi.")
@bot.hybrid_command()
@staff()
async def addrole(ctx, m: discord.Member, *, r: discord.Role):
    role_permis(ctx, r); await m.add_roles(r); await ok(ctx, f"{r.name} donné à {m}")
@bot.hybrid_command()
@staff()
async def removerole(ctx, m: discord.Member, *, r: discord.Role):
    role_permis(ctx, r); await m.remove_roles(r); await ok(ctx, f"{r.name} retiré à {m}")
@bot.hybrid_command()
@staff()
async def say(ctx, *, texte): await publier(ctx, content=texte, allowed_mentions=discord.AllowedMentions.none())
@bot.hybrid_command(name="embed")
@staff()
async def embed_(ctx, titre, *, texte): await publier(ctx, embed=emb(titre, texte))
@bot.hybrid_command()
@staff()
async def giveaway(ctx, temps, gagnants: int, *, lot):
    fin = int(time.time()) + duree(temps)
    m = await ctx.send(embed=emb(f"🎁 {lot}", f"Gagnants : {gagnants}\nFin <t:{fin}:R>"), view=Participer())
    D["gw"][str(m.id)] = {"salon": ctx.channel.id, "fin": fin, "n": max(1, gagnants), "lot": lot, "p": [], "fini": False}; save()
@bot.hybrid_command()
@staff()
async def reroll(ctx, message_id: str):
    g = D["gw"].get(message_id)
    if not g or bot.get_channel(g["salon"]).guild != ctx.guild: raise commands.BadArgument("Giveaway introuvable.")
    await tirer(message_id)

def en_ticket(ctx):
    if not proprio(ctx.channel): raise commands.BadArgument("À utiliser dans un ticket.")
@bot.hybrid_command()
@staff(True)
async def claim(ctx): en_ticket(ctx); await ok(ctx, f"Ticket pris en charge par {ctx.author.mention}")
@bot.hybrid_command()
@staff(True)
async def close(ctx): en_ticket(ctx); await fermer(ctx.channel, ctx.author)
@bot.hybrid_command()
@staff(True)
async def add(ctx, m: discord.Member):
    en_ticket(ctx); await ctx.channel.set_permissions(m, view_channel=True, send_messages=True); await ok(ctx, f"{m.mention} ajouté")
@bot.hybrid_command()
@staff(True)
async def remove(ctx, m: discord.Member):
    en_ticket(ctx); await ctx.channel.set_permissions(m, overwrite=None); await ok(ctx, f"{m.mention} retiré")
@bot.hybrid_command()
@staff(True)
async def rename(ctx, *, nom):
    en_ticket(ctx); prefixe = ctx.channel.name.split("-")[0]
    await ctx.channel.edit(name=f"{prefixe}-{nom}"); await ok(ctx, f"Renommé : {nom}")
@bot.hybrid_command()
@staff(True)
async def aide(ctx):
    await ctx.send(embed=emb("🛡️ Commandes staff", " ".join(f"`!{c.name}`" for c in bot.commands)))

# ---------------- COMMANDES EN PLUS (! et /) ----------------
async def publier(ctx, **contenu):
    await ctx.channel.send(**contenu)
    if ctx.interaction: await ctx.send("✅ Envoyé")
    else: await ctx.message.delete()

@bot.before_invoke
async def patienter(ctx):
    if ctx.interaction: await ctx.defer(ephemeral=ctx.command.name in ("clear", "say", "embed", "snipe", "dm", "dmall"))

class Confirmer(ui.View):
    def __init__(self, auteur):
        super().__init__(timeout=60); self.auteur = auteur; self.ok = False
    async def interaction_check(self, i): return i.user.id == self.auteur.id
    @ui.button(label="Confirmer", style=discord.ButtonStyle.success)
    async def oui(self, i, b): self.ok = True; await i.response.defer(); self.stop()
    @ui.button(label="Annuler", style=discord.ButtonStyle.danger)
    async def non(self, i, b): await i.response.defer(); self.stop()

envois = set()
@bot.hybrid_command(description="MP aux membres abonnés (rôle Annonces)")
@staff()
async def dmall(ctx, *, message: str):
    if not ctx.author.guild_permissions.administrator: raise commands.BadArgument("Réservé aux administrateurs.")
    role = discord.utils.get(ctx.guild.roles, name="📣 Annonces")
    cibles = [m for m in (role.members if role else []) if not m.bot]
    if not cibles: raise commands.BadArgument("Aucun membre n'a le rôle 📣 Annonces.")
    if ctx.guild.id in envois: raise commands.BadArgument("Un envoi est déjà en cours.")
    v = Confirmer(ctx.author)
    await ctx.send(embed=emb("📨 Confirmer l'envoi", f"{len(cibles)} abonné(s)\n\n{message[:1500]}"), view=v)
    await v.wait()
    if not v.ok or ctx.guild.id in envois: return await ctx.send("Annulé.")
    envois.add(ctx.guild.id); recu = 0
    try:
        await ctx.channel.send(f"📨 Envoi en cours à {len(cibles)} membre(s)…")
        e = emb(f"📣 {ctx.guild.name}", message[:3900])
        e.set_footer(text="Pour ne plus recevoir ces messages, retire le rôle Annonces.")
        for m in cibles:
            try: await m.send(embed=e); recu += 1
            except discord.HTTPException: pass
            await asyncio.sleep(2)
    finally: envois.discard(ctx.guild.id)
    await ctx.channel.send(f"✅ {recu}/{len(cibles)} messages envoyés")
    await log(ctx.guild, "📨 dmall", f"{ctx.author} : {message}")

@bot.hybrid_command(description="MP à un membre")
@staff()
async def dm(ctx, m: discord.Member, *, message: str):
    try: await m.send(embed=emb(f"✉️ Staff de {ctx.guild.name}", message))
    except discord.Forbidden: raise commands.BadArgument("Ses MP sont fermés.")
    await ok(ctx, f"MP envoyé à {m}")

@bot.hybrid_command(description="Publier une annonce")
@staff()
async def annonce(ctx, salon_cible: discord.TextChannel, *, message: str):
    await salon_cible.send(embed=emb("📣 Annonce", message)); await ok(ctx, f"Annonce publiée dans {salon_cible.mention}")

@bot.hybrid_command(description="Donner un rôle à tous")
@staff()
async def massrole(ctx, *, r: discord.Role):
    role_permis(ctx, r); p = r.permissions
    if p.administrator or p.manage_guild or p.manage_roles or p.ban_members or p.kick_members or p.manage_channels:
        raise commands.BadArgument("Rôle trop puissant pour un don massif.")
    await ctx.send("⏳ Attribution en cours…"); total = 0
    for m in ctx.guild.members:
        if not m.bot and r not in m.roles: await m.add_roles(r); total += 1
    await ctx.channel.send(f"✅ {r.name} donné à {total} membre(s)")

@bot.hybrid_command(description="Expulser et effacer les messages récents")
@staff()
async def softban(ctx, m: discord.Member, *, raison: str = "Aucune"):
    verifier(ctx, m); await m.ban(reason=raison, delete_message_seconds=86400); await ctx.guild.unban(m)
    await ok(ctx, f"{m} expulsé et messages effacés (24 h)")
@bot.hybrid_command(description="Effacer tous les avertissements")
@staff()
async def clearwarns(ctx, m: discord.Member):
    D["warns"].pop(cle(ctx.guild, m), None); save(); await ok(ctx, f"Avertissements de {m} effacés")
async def visible(ctx, valeur):
    r = discord.utils.get(ctx.guild.roles, name="🌸 Membre") or ctx.guild.default_role
    o = ctx.channel.overwrites_for(r); o.view_channel = valeur; await ctx.channel.set_permissions(r, overwrite=o)
@bot.hybrid_command(description="Cacher ce salon")
@staff()
async def hide(ctx): await visible(ctx, False); await ok(ctx, "🙈 Salon caché")
@bot.hybrid_command(description="Réafficher ce salon")
@staff()
async def show(ctx): await visible(ctx, True); await ok(ctx, "👀 Salon visible")
@bot.hybrid_command(description="Déplacer tout un vocal")
@staff()
async def vmove(ctx, depuis: discord.VoiceChannel, vers: discord.VoiceChannel):
    l = list(depuis.members)
    for m in l: await m.move_to(vers)
    await ok(ctx, f"{len(l)} membre(s) déplacé(s) vers {vers.name}")
@bot.hybrid_command(description="Déconnecter un membre du vocal")
@staff()
async def vkick(ctx, m: discord.Member): verifier(ctx, m); await m.move_to(None); await ok(ctx, f"{m} déconnecté")

supprimes = {}
@bot.listen("on_message_delete")
async def memoriser(m):
    if m.guild and not m.author.bot: supprimes[m.channel.id] = (str(m.author), m.content)
@bot.hybrid_command(description="Dernier message supprimé")
@staff()
async def snipe(ctx):
    a, t = supprimes.get(ctx.channel.id, ("Personne", "Rien à afficher")); await ctx.send(embed=emb(f"🔎 {a}", t))

@bot.hybrid_command(description="Latence du bot")
async def ping(ctx): await ctx.send(f"🏓 {round(bot.latency*1000)} ms")
@bot.hybrid_command(description="Nombre de membres")
@commands.guild_only()
async def membercount(ctx): await ctx.send(f"👥 {ctx.guild.member_count} membres")
@bot.hybrid_command(description="Infos d'un rôle")
@commands.guild_only()
async def roleinfo(ctx, *, r: discord.Role): await ctx.send(embed=emb(r.name, f"{len(r.members)} membre(s)\nCouleur {r.colour}\nID {r.id}"))
@bot.hybrid_command(description="Infos du salon")
@commands.guild_only()
async def saloninfo(ctx): await ctx.send(embed=emb(f"#{ctx.channel.name}", f"ID {ctx.channel.id}\nCréé <t:{int(ctx.channel.created_at.timestamp())}:R>"))
@bot.hybrid_command(description="Me le rappeler (ex : 10m)")
async def rappel(ctx, temps: str, *, texte: str):
    s = duree(temps)
    if s > 86400: raise commands.BadArgument("24 h maximum.")
    await ctx.send(f"⏰ Rappel dans {temps}"); await asyncio.sleep(s)
    await ctx.channel.send(f"⏰ {ctx.author.mention} : {texte}", allowed_mentions=discord.AllowedMentions(users=True, roles=False, everyone=False))

absents = {}
@bot.hybrid_command(description="Signaler une absence")
async def afk(ctx, *, raison: str = "Absent"):
    absents[ctx.author.id] = (raison, time.time()); await ctx.send(f"💤 AFK : {raison}", allowed_mentions=discord.AllowedMentions.none())
@bot.listen("on_message")
async def retour(msg):
    if msg.author.bot: return
    a = absents.get(msg.author.id)
    if a and time.time() - a[1] > 5:
        del absents[msg.author.id]; await msg.channel.send(f"👋 Bon retour {msg.author.mention}", delete_after=8)
    for m in msg.mentions:
        if m.id in absents: await msg.channel.send(f"💤 {m.display_name} est AFK : {absents[m.id][0]}", delete_after=10, allowed_mentions=discord.AllowedMentions.none())

@bot.event
async def on_command_error(ctx, err):
    if isinstance(err, commands.CommandNotFound): return
    if isinstance(err, commands.CheckFailure): texte = "Réservé au staff."
    elif isinstance(err, commands.MissingRequiredArgument): texte = f"Il manque : {err.param.name}"
    elif isinstance(err, commands.BadArgument): texte = str(err)
    else: texte = "Impossible (vérifie les permissions et la position du rôle du bot)."; print(repr(err))
    await ctx.send(embed=emb("❌ Erreur", texte, 0xe74c3c))

# ---------------- COMMANDES / ----------------
def admin(f): return ac.default_permissions(administrator=True)(ac.guild_only()(f))
async def rep(i, titre, texte="", prive=False): await i.response.send_message(embed=emb(titre, texte), ephemeral=prive)

@bot.tree.command(name="panel", description="Poster un panneau dans ce salon")
@admin
@ac.choices(nom=[ac.Choice(name=x, value=x) for x in ("tickets", "roles", "verification")])
async def panel(i: discord.Interaction, nom: str):
    await i.response.defer(ephemeral=True); await poster(i.channel, nom)
    await i.followup.send("✅ Panneau posté", ephemeral=True)
@bot.tree.command(name="config-salon", description="Choisir les salons logs, bienvenue ou départ")
@admin
@ac.choices(usage=[ac.Choice(name=x, value=x) for x in ("logs", "bienvenue", "depart")])
async def config_salon(i: discord.Interaction, usage: str, cible: discord.TextChannel):
    D["cfg"][f"{i.guild.id}-{usage}"] = cible.id; save(); await rep(i, "⚙️ Configuré", f"{usage} → {cible.mention}", True)
@bot.tree.command(name="config-bienvenue", description="Message d'accueil ({membre} = mention)")
@admin
async def config_msg(i: discord.Interaction, message: str):
    D["cfg"][f"{i.guild.id}-msg"] = message; save(); await rep(i, "⚙️ Message enregistré", message, True)
@bot.tree.command(description="Activer la protection liens et spam")
@admin
async def automod(i: discord.Interaction, liens: bool, spam: bool):
    D["cfg"][f"{i.guild.id}-liens"] = liens; D["cfg"][f"{i.guild.id}-spam"] = spam; save()
    await rep(i, "🛡️ Automod", f"Anti-liens : {'oui' if liens else 'non'}\nAnti-spam : {'oui' if spam else 'non'}", True)
@bot.tree.command(name="mot-interdit", description="Ajouter ou retirer un mot interdit")
@admin
async def mot(i: discord.Interaction, mot: str):
    l = D["cfg"].setdefault(f"{i.guild.id}-mots", []); m = mot.lower()
    l.remove(m) if m in l else l.append(m); save()
    await rep(i, "🚫 Liste mise à jour", f"{len(l)} mot(s) interdit(s)", True)

@bot.tree.command(description="Liste des commandes")
async def aide_membres(i: discord.Interaction):
    await rep(i, "📖 Commandes", " ".join(f"`/{c.name}`" for c in bot.tree.get_commands()), True)
@bot.tree.command(description="Ton niveau")
@ac.guild_only()
async def rang(i: discord.Interaction, membre: discord.Member = None):
    m = membre or i.user; x = D["xp"].get(cle(i.guild, m), 0)
    await rep(i, f"📈 {m.display_name}", f"Niveau {int((x/100)**.5)} • {x} XP")
@bot.tree.command(description="Top 10 XP")
@ac.guild_only()
async def classement(i: discord.Interaction):
    l = sorted(((v, k) for k, v in D["xp"].items() if k.startswith(f"{i.guild.id}-")), reverse=True)[:10]
    await rep(i, "🏆 Classement", "\n".join(f"{n}. <@{k.split('-')[1]}> — {v} XP" for n, (v, k) in enumerate(l, 1)) or "Vide")
@bot.tree.command(description="Ton argent")
@ac.guild_only()
async def solde(i: discord.Interaction): await rep(i, "💰 Solde", f"{D['money'].get(cle(i.guild, i.user), 0)} pièces")
@bot.tree.command(description="Récompense quotidienne")
@ac.guild_only()
async def daily(i: discord.Interaction):
    k = cle(i.guild, i.user); reste = D["daily"].get(k, 0) + 86400 - time.time()
    if reste > 0: return await rep(i, "⏳ Patience", f"Reviens dans {int(reste//3600)} h", True)
    D["daily"][k] = time.time(); D["money"][k] = D["money"].get(k, 0) + 100; save(); await rep(i, "🎁 Daily", "+100 pièces")
@bot.tree.command(description="Donner des pièces")
@ac.guild_only()
async def payer(i: discord.Interaction, membre: discord.Member, montant: ac.Range[int, 1]):
    a, b = cle(i.guild, i.user), cle(i.guild, membre)
    if membre.bot or D["money"].get(a, 0) < montant: return await rep(i, "❌ Impossible", "Solde insuffisant ou bot", True)
    D["money"][a] -= montant; D["money"][b] = D["money"].get(b, 0) + montant; save()
    await rep(i, "💸 Paiement", f"{montant} pièces pour {membre.mention}")
@bot.tree.command(description="Proposer une idée")
@ac.guild_only()
async def suggestion(i: discord.Interaction, idee: str):
    c = discord.utils.get(i.guild.text_channels, name="💡・suggestions") or i.channel
    m = await c.send(embed=emb(f"💡 Idée de {i.user.display_name}", idee))
    for e in "👍👎": await m.add_reaction(e)
    await rep(i, "✅ Envoyée", prive=True)
@bot.tree.command(description="Créer un sondage")
async def sondage(i: discord.Interaction, question: str):
    await rep(i, "📊 Sondage", question); m = await i.original_response()
    for e in "✅❌": await m.add_reaction(e)
@bot.tree.command(description="Infos d'un membre")
@ac.guild_only()
async def userinfo(i: discord.Interaction, membre: discord.Member = None):
    m = membre or i.user
    await rep(i, f"👤 {m}", f"Arrivé <t:{int(m.joined_at.timestamp())}:R>\nCompte créé <t:{int(m.created_at.timestamp())}:R>\n{len(m.roles)-1} rôles")
@bot.tree.command(description="Infos du serveur")
@ac.guild_only()
async def serveur(i: discord.Interaction):
    g = i.guild; await rep(i, f"🏯 {g.name}", f"{g.member_count} membres\n{len(g.channels)} salons\n{len(g.roles)} rôles")
@bot.tree.command(description="Voir un avatar")
async def avatar(i: discord.Interaction, membre: discord.User = None):
    m = membre or i.user
    await i.response.send_message(embed=emb(f"🖼️ {m.display_name}").set_image(url=m.display_avatar.url))
@bot.tree.command(description="Pile ou face")
async def pileface(i: discord.Interaction): await rep(i, "🪙 " + random.choice(["Pile", "Face"]))
@bot.tree.command(description="Lancer un dé")
async def de(i: discord.Interaction, faces: ac.Range[int, 2, 1000] = 6): await rep(i, f"🎲 {random.randint(1, faces)}")
@bot.tree.command(name="boule-magique", description="Pose une question")
async def boule(i: discord.Interaction, question: str):
    await rep(i, "🎱 " + random.choice(["Oui", "Non", "Peut-être", "Redemande plus tard"]), question)

# ---------------- ÉVÉNEMENTS ----------------
recents = defaultdict(lambda: deque(maxlen=5)); dernier_xp = {}
@bot.listen("on_message")
async def surveiller(msg):
    if msg.author.bot or not msg.guild: return
    g, u = msg.guild, msg.author; cfg = D["cfg"]
    if not est_staff(u, True):
        t = msg.content.lower(); raison = None
        if cfg.get(f"{g.id}-liens") and re.search(r"https?://|discord\.gg/", t): raison = "les liens sont interdits"
        if any(re.search(rf"\b{re.escape(x)}\b", t) for x in cfg.get(f"{g.id}-mots", [])): raison = "mot interdit"
        q = recents[cle(g, u)]; q.append(time.time())
        if cfg.get(f"{g.id}-spam") and len(q) == 5 and q[-1] - q[0] < 5: raison = "pas de spam"
        if raison:
            await msg.delete(); await msg.channel.send(f"⚠️ {u.mention}, {raison}.", delete_after=5)
            return await log(g, "🛡️ Automod", f"{u} : {raison}")
    k = cle(g, u)
    if time.time() - dernier_xp.get(k, 0) > 60:
        dernier_xp[k] = time.time(); avant = D["xp"].get(k, 0); D["xp"][k] = avant + 15; save()
        if int(((avant+15)/100)**.5) > int((avant/100)**.5):
            await msg.channel.send(f"🎉 {u.mention} passe niveau {int(((avant+15)/100)**.5)} !")

@bot.listen()
async def on_member_join(m):
    c = salon(m.guild, "bienvenue", "👋・bienvenue")
    if c: await c.send(D["cfg"].get(f"{m.guild.id}-msg", "🌸 Bienvenue {membre} !").replace("{membre}", m.mention))
    await log(m.guild, "📥 Arrivée", str(m))
@bot.listen()
async def on_member_remove(m):
    c = salon(m.guild, "depart", "👋・bienvenue")
    if c: await c.send(f"👋 {m.display_name} a quitté le serveur.")
    await log(m.guild, "📤 Départ", str(m))
@bot.listen()
async def on_message_delete(m):
    if m.guild and not m.author.bot: await log(m.guild, "🗑️ Message supprimé", f"{m.author} dans {m.channel} : {m.content}")
@bot.listen()
async def on_message_edit(a, b):
    if a.guild and not a.author.bot and a.content != b.content:
        await log(a.guild, "✏️ Message modifié", f"{a.author} : {a.content} → {b.content}")
@bot.listen()
async def on_voice_state_update(m, a, b): await vocal_temp(m, a, b)

bot.run(os.getenv("DISCORD_TOKEN") or input("Token du bot : ").strip())
