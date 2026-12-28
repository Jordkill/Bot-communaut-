# pip install -U discord.py   puis   python nova_bot.py   puis /setup sur le serveur
import unicodedata
import os, io, re, json, time, random, asyncio, datetime as dt
from collections import defaultdict, deque
import discord
from discord import app_commands as ac, ui
from discord.ext import commands, tasks

P = discord.Permissions

def L(x): return x.split('|')
SECTIONS = [
 ("Staff",0xe74c3c,False,L("👑 Fondateur|👑 Co-Fondateur|💎 Administrateur|🔱 Responsable Staff|🛡️ Modérateur|🧪 Modérateur Test|🎫 Support|🎉 Animateur|🤝 Responsable Partenariats|🛠️ Développeur|🖌️ Graphiste|🎬 Monteur")),
 ("Grades",0x9b59b6,False,L("🌟 VIP|💠 VIP+|🚀 Booster+|🏅 Légende|🔥 Très actif|💬 Actif|🌸 Membre|💖 Fidèle|🔐 Vocal Privé|⭐ Perm 1|⭐⭐ Perm 2|⭐⭐⭐ Perm 3|🐣 Nouveau|🤝 Partenaire|📹 Créateur|🔴 Streamer|🤖 Bots")),
 ("Jeux",0x2ecc71,True,L("🎮 Gamer|🔫 Valorant|⛏️ Minecraft|🏗️ Fortnite|⚽ EA FC|🧱 Roblox|🚗 GTA V|🏎️ Rocket League|🎯 CS2|🧙 League of Legends|🦸 Overwatch|🪂 Warzone|🔺 Apex|🐉 Genshin|🌾 Stardew Valley|🔪 Among Us|💀 Dead by Daylight|⚔️ Clash Royale|🌵 Brawl Stars|🏝️ Sea of Thieves|🦖 ARK|🔧 Rust|👻 Phasmophobia|🐾 Pokémon")),
 ("Plateformes",0x3498db,True,L("🖥️ PC|🟦 PlayStation|🟩 Xbox|🟥 Switch|📱 Mobile|🥽 VR|🕹️ Rétro")),
 ("Passions",0xe67e22,True,L("🎨 Artiste|🎵 Mélomane|📺 Otaku|📚 Lecteur|🍿 Cinéphile|📸 Photographe|🍳 Cuisinier|⚽ Sportif|💻 Codeur|✈️ Voyageur|🐶 Ami des chiens|🐱 Ami des chats|🚘 Fan d'autos|✍️ Écrivain|🎤 Chanteur|💃 Danseur")),
 ("Notifications",0xfee75c,True,L("🔔 Events|🎁 Giveaways|📣 Annonces|🆕 Nouveautés|🤝 Partenariats|🔴 Lives|📊 Sondages|🎬 Soirées film|🏆 Tournois")),
 ("Couleurs",0xff6b81,True,L("❤️ Rouge|🧡 Orange|💛 Jaune|💚 Vert|💙 Bleu|💜 Violet|🖤 Noir|🤍 Blanc|🩷 Rose|🩵 Cyan")),
 ("Personnalité",0x1abc9c,True,L("😂 Rigolo|😴 Dormeur|🦉 Couche-tard|🐓 Lève-tôt|🤫 Discret|🗣️ Pipelette|😎 Chill|🤓 Intello|😈 Farceur|🥰 Gentil|🧠 Stratège|🤡 Clown|🐢 Toujours en retard|⚡ Hyperactif|🫠 Fatigué")),
 ("Inutiles",0x95a5a6,True,L("🥔 Patate|🍞 Mangeur de pain|🧦 Chaussette perdue|🦆 Canard officiel|🍍 Team pizza ananas|🚫 Anti pizza ananas|🥐 Team pain au chocolat|🥖 Team chocolatine|🧀 Fromage|🪑 Chaise|🐌 Escargot turbo|🛌 Pro de la sieste|📶 0 barre de wifi|🔋 1 % de batterie|🤷 Je sais pas|👀 Lurker|🍕 Pizza|🥑 Avocat sans diplôme|🦄 Licorne|🗿 Moaï|🐸 Grenouille|🌵 Cactus|🧃 Jus de pomme|🚽 Roi du trône")),
]
SEP = lambda t: f"--------Natsumie {t} Rôles--------"
ROLES = [(n,c) for t,c,a,r in SECTIONS for n in [SEP(t)]+r]
STAFF = ["👑 Fondateur","💎 Administrateur","🛡️ Modérateur"]
AFFICHES = STAFF + ["👑 Co-Fondateur","🎫 Support","🌟 VIP","🚀 Booster+","🌸 Membre","💖 Fidèle","🤖 Bots"]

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
    for n in STAFF + ["👑 Co-Fondateur", "🔱 Responsable Staff", "🧪 Modérateur Test"]:
        o[r(n)] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
    o[g.me] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
    return {k: v for k, v in o.items() if k is not None}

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
def simple(nom): return " ".join(re.sub(r"[^a-zà-ÿ -]", "", nom.lower()).split())
GRADES = {"support":1, "animateur":1, "modérateur test":2, "modérateur":3, "responsable staff":4,
          "administrateur":5, "co-fondateur":5, "fondateur":5}
def niveau(m):
    if not isinstance(m, discord.Member): return 0
    if m.guild_permissions.administrator: return 5
    return max((GRADES.get(simple(r.name), 0) for r in m.roles), default=0)
def est_staff(m, support=False): return niveau(m) >= (1 if support else 2)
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
# ---------------- MESSAGES DU SERVEUR ----------------
MESSAGES = {
"règlement": ("📜 Règlement du serveur", """Bienvenue ! En restant ici, tu acceptes les règles suivantes.

**1. Respect** — Aucune insulte, moquerie, discrimination ou harcèlement, en public comme en privé.
**2. Spam** — Pas de messages répétés, de majuscules abusives ni de mentions inutiles.
**3. Publicité** — Interdite sans l'accord du staff, y compris en message privé.
**4. Contenu** — Rien de choquant, violent, sexuel ou illégal (messages, images, pseudos, avatars).
**5. Vie privée** — Ne partage jamais d'informations personnelles, les tiennes ou celles des autres.
**6. Vocal** — Pas de cris, de bruits forts ni d'enregistrement sans accord.
**7. Salons** — Poste chaque sujet dans le bon salon.
**8. Sécurité** — Ne clique pas sur les liens douteux. Le staff ne demandera jamais ton mot de passe.
**9. Staff** — Respecte ses décisions. Pour contester, ouvre un ticket.
**10. Discord** — Les conditions d'utilisation de Discord s'appliquent.

**Sanctions :** avertissement, puis muet (1 h au 3e avertissement), expulsion ou bannissement selon la gravité."""),
"annonces": ("📣 Annonces", "Ici sont publiées les informations importantes du serveur. Prends le rôle **📣 Annonces** pour les recevoir aussi en message privé."),
"nouveautés": ("🆕 Nouveautés", "Retrouve ici les nouveaux salons, rôles, fonctionnalités et changements du serveur."),
"partenariats": ("🤝 Partenariats", "Tu veux un partenariat ? Ouvre un ticket **Partenariat** en présentant ton serveur ou ton projet, son nombre de membres et ce que tu proposes."),
"présentations": ("🙋 Présente-toi", "Pseudo :\nJeux préférés :\nPassions :\nComment as-tu trouvé le serveur ?\n\nNe donne pas d'informations personnelles (nom complet, adresse, école, téléphone)."),
"recherche-joueurs": ("🎯 Recherche de joueurs", "Indique le **jeu**, la **plateforme**, le **mode**, le nombre de places et le salon vocal."),
"giveaways": ("🎁 Giveaways", "Clique sur **Participer** sous un giveaway. Les gagnants sont tirés au sort automatiquement à la fin."),
"suggestions": ("💡 Suggestions", "Utilise `/suggestion` pour proposer une idée. Les membres votent avec 👍 ou 👎 et le staff étudie les propositions."),
"commandes-bots": ("🤖 Commandes", "`!aide_membres` liste les commandes. Essaie `!profile`, `/daily`, `/rang`, `/classement`, `/pileface` ou `/rappel`."),
"sans-micro": ("🔇 Sans micro", "Écris ici quand tu es en vocal sans pouvoir parler."),
"staff-chat": ("🛡️ Guide du staff", "Reste calme et impartial. Préviens avant de sanctionner, donne toujours une raison et ne partage rien de ce salon. `!aide` liste les commandes."),
}

chantiers = set()  # une seule construction par serveur

async def etape(suivi, texte):
    if suivi:
        try: await suivi.edit(content=f"🏗️ {texte}")
        except discord.HTTPException: pass

async def creer_roles(g, liste, suivi=None):
    for k, (nom, couleur) in enumerate(liste, 1):
        if not discord.utils.get(g.roles, name=nom):
            perms = P(administrator=True) if nom in STAFF[:2] else P(kick_members=True, ban_members=True, moderate_members=True, manage_messages=True) if nom == STAFF[2] else P.none()
            try:
                await asyncio.wait_for(g.create_role(name=nom, colour=discord.Colour(couleur), permissions=perms, hoist=nom in AFFICHES), 45)
            except asyncio.TimeoutError:
                print(f"Discord bloque la création de rôles (arrêt à {nom})")
                return False
        if suivi and k % 10 == 0: await etape(suivi, f"3/3 : autres rôles {k}/{len(liste)}…")
    return True

async def construire(g, suivi=None):
    coupe = sum(len(x[3]) + 1 for x in SECTIONS[:2])  # staff et grades d'abord
    await etape(suivi, "1/3 : rôles principaux…")
    roles_ok = await creer_roles(g, ROLES[:coupe])
    await etape(suivi, "2/3 : salons…")
    for cat, acces, textes, vocaux in PLAN:
        c = discord.utils.get(g.categories, name=cat)
        if c:
            c = await c.edit(overwrites=droits(g, acces)) or c
            for x in c.channels:
                if x.name in textes + vocaux: await x.edit(sync_permissions=True)  # jamais les tickets
        else:
            c = await g.create_category(cat, overwrites=droits(g, acces))
        for n in textes:
            if discord.utils.get(c.text_channels, name=n): continue
            s = await g.create_text_channel(n, category=c, overwrites=droits(g, acces))
            for k, (titre, texte) in MESSAGES.items():
                if n.endswith(k): await s.send(embed=emb(titre, texte))
            if "vérification" in n: await poster(s, "verification")
            if "rôles" in n: await poster(s, "roles")
            if "tickets" in n: await poster(s, "tickets")
        for n in vocaux:
            if not discord.utils.get(c.voice_channels, name=n):
                await g.create_voice_channel(n, category=c, overwrites=droits(g, acces))
    await g.edit(afk_channel=discord.utils.get(g.voice_channels, name="💤・AFK"), afk_timeout=300)
    await etape(suivi, "3/3 : autres rôles (plusieurs minutes, Discord freine les bots)…")
    if roles_ok: roles_ok = await creer_roles(g, ROLES[coupe:], suivi)
    return roles_ok

async def proprio_seul(i):
    if i.user.id == i.guild.owner_id: return True
    await i.response.send_message("Réservé au propriétaire.", ephemeral=True); return False

@ac.command(name="setup", description="Construit tout le serveur")
@ac.guild_only()
@ac.default_permissions(administrator=True)
async def setup(i: discord.Interaction):
    if not await proprio_seul(i): return
    g = i.guild
    if g.id in chantiers:
        return await i.response.send_message("⏳ Une construction est déjà en cours, attends la fin.", ephemeral=True)
    chantiers.add(g.id)
    try:
        await i.response.send_message("C'est parti, suis la progression dans ce salon.", ephemeral=True)
        suivi = await i.channel.send("🏗️ Démarrage…")
        complet = await construire(g, suivi)
        await suivi.edit(content="✅ Serveur prêt !" if complet else "⚠️ Salons prêts, mais Discord bloque les rôles pour l'instant. Relance /setup plus tard.")
    except discord.HTTPException as e:
        await i.channel.send(f"❌ Construction arrêtée : {e}")
    finally: chantiers.discard(g.id)

@ac.command(name="doublons", description="Supprimer les salons et rôles en double")
@ac.guild_only()
@ac.default_permissions(administrator=True)
async def doublons(i: discord.Interaction):
    if not await proprio_seul(i): return
    g = i.guild
    if g.id in chantiers: return await i.response.send_message("Attends la fin de la construction.", ephemeral=True)
    await i.response.defer(ephemeral=True, thinking=True)
    voulus = {n for p in PLAN for n in [p[0], *p[2], *p[3]]}
    noms_roles = {n for n, c in ROLES}
    vus, retires = set(), 0
    salons = sorted(await g.fetch_channels(), key=lambda c: (isinstance(c, discord.CategoryChannel), c.id))
    roles = sorted(await g.fetch_roles(), key=lambda r: r.id)
    for x in [*salons, *roles]:
        if x.name not in (noms_roles if isinstance(x, discord.Role) else voulus): continue
        k = (type(x).__name__, x.name)
        if k not in vus: vus.add(k); continue
        try: await x.delete(); retires += 1
        except discord.HTTPException: pass
    try: await i.followup.send(f"🧹 {retires} doublon(s) supprimé(s)", ephemeral=True)
    except discord.HTTPException: print(f"{retires} doublons supprimés")

class Effacer(ui.Modal, title="Tout supprimer : irréversible"):
    mot = ui.TextInput(label="Écris SUPPRIMER pour confirmer", max_length=9)
    def __init__(self, roles):
        super().__init__(); self.roles = roles
    async def on_submit(self, i):
        if self.mot.value != "SUPPRIMER": return await i.response.send_message("Annulé, rien n'a été supprimé.", ephemeral=True)
        if i.guild.id in chantiers: return await i.response.send_message("Une construction est déjà en cours.", ephemeral=True)
        chantiers.add(i.guild.id)
        await i.response.send_message("Nettoyage puis reconstruction… Tu recevras un MP à la fin.", ephemeral=True)
        g, auteur, echecs = i.guild, i.user, 0
        for c in await g.fetch_channels():
            try: await c.delete()
            except discord.HTTPException: echecs += 1
        if self.roles:
            for r in await g.fetch_roles():
                if r.is_default() or r.managed: continue
                try: await r.delete()
                except discord.HTTPException: echecs += 1
        D["cfg"] = {k: v for k, v in D["cfg"].items() if not k.startswith(f"{g.id}-")}; save()
        try:
            bilan = f"✅ Serveur reconstruit. Éléments non supprimables : {echecs}." if await construire(g) else "⚠️ Salons prêts, mais Discord bloque les rôles pour l'instant. Relance /setup plus tard."
        except discord.HTTPException as e:
            bilan = f"⚠️ Reconstruction interrompue : {e}. Relance /setup plus tard."
        chantiers.discard(g.id)
        try: await auteur.send(bilan)
        except discord.HTTPException: print(bilan)

@ac.command(name="reset", description="SUPPRIME les salons puis reconstruit le serveur")
@ac.guild_only()
@ac.default_permissions(administrator=True)
async def reset(i: discord.Interaction, supprimer_roles: bool = False):
    if await proprio_seul(i): await i.response.send_modal(Effacer(supprimer_roles))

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
    await mp(u, "🔒 Ticket fermé", f"Ton ticket sur **{c.guild.name}** a été fermé. Merci !")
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
    "tickets": ("🎫 Support", "Besoin d'aide, un problème à signaler, un partenariat ou une candidature ?\n\n**1.** Clique sur **Ouvrir un ticket**\n**2.** Choisis le sujet\n**3.** Explique ta demande\n\nUn salon privé est créé, visible par toi et le staff. Un seul ticket ouvert à la fois. Les conversations sont enregistrées dans les logs du staff.", Panneau),
    "roles": ("🎭 Choisis tes rôles", "Personnalise ton profil : jeux, plateformes, passions, notifications, couleurs, personnalité et rôles pour le fun.\n\nClique sur le bouton, choisis une catégorie puis coche ce que tu veux. Décoche un rôle pour le retirer.", PanneauRoles),
    "verification": ("✅ Vérification", "Bienvenue ! Pour voir tous les salons :\n\n**1.** Lis le salon règlement\n**2.** Clique sur le bouton ci-dessous\n\nEn cliquant, tu confirmes accepter le règlement.", Verif),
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
    g = D["gw"][mid]
    if g.get("donner"): return await tirer_donner(mid)
    c = bot.get_channel(g["salon"])
    gagnants = random.sample(g["p"], min(g["n"], len(g["p"])))
    g["fini"] = True; save()
    if c: await c.send(f"🎉 **{g['lot']}** : " + (", ".join(f"<@{x}>" for x in gagnants) or "aucun participant"))

@tasks.loop(seconds=15)
async def horloge():
    for mid, g in list(D["gw"].items()):
        if not g["fini"] and time.time() >= g["fin"]:
            try: await tirer(mid)
            except discord.HTTPException as e: print(f"Tirage impossible : {e}")

@horloge.before_loop
async def attendre(): await bot.wait_until_ready()

# ---------------- BOT ----------------
class Nova(commands.Bot):
    async def setup_hook(self):
        for v in [Verif(), PanneauRoles(), Panneau(), Actions(), Ferme(), Participer(), BoutonPerm(), PanneauAbsence(), BoutonConfession()]: self.add_view(v)
        horloge.start(); verif_fideles.start(); compter_vocal.start()
    async def on_ready(self):
        for g in self.guilds:
            self.tree.copy_global_to(guild=g); await self.tree.sync(guild=g)
        print("Natsumie est prêt")

intents = discord.Intents.default(); intents.members = True; intents.message_content = True; intents.presences = True
bot = Nova(command_prefix="!", intents=intents, help_command=None,
           allowed_mentions=discord.AllowedMentions(everyone=False, roles=True))
bot.tree.add_command(setup); bot.tree.add_command(reset); bot.tree.add_command(doublons)

# ---------------- COMMANDES STAFF (!) ----------------
def staff(support=False):
    return commands.check(lambda ctx: ctx.guild is not None)

NIVEAUX = {}
for _n, _noms in {1: "claim close add remove rename giveaway reroll aide",
                  2: "warn warns mute unmute clear slowmode snipe vmove vkick",
                  3: "kick unwarn lock unlock nick say embed dm hide show",
                  4: "ban unban softban clearwarns annonce everyone",
                  5: "addrole removerole massrole dmall"}.items():
    for _c in _noms.split(): NIVEAUX[_c] = _n
VOCAL = {"pv", "unpv", "inviter", "virer", "limite", "nomvoc", "vocal"}

def acces(ctx):
    nom = ctx.command.name
    if nom in ("profile", "aide_membres", "stats"): return True
    if nom in VOCAL: return ctx.guild is not None and (peut_pv(ctx.author) or niveau(ctx.author) >= 3)
    if nom == "mute" and a_perm3(ctx.author): return True
    if nom in NIVEAUX: return niveau(ctx.author) >= NIVEAUX[nom]
    return ctx.interaction is not None or niveau(ctx.author) >= 1  # "!" réservé au staff

async def mp(u, titre, texte):
    try: await u.send(embed=emb(titre, texte[:4000]))
    except (discord.HTTPException, AttributeError): pass
sanctionnes = set()
async def prevenir(ctx, m, titre, raison=""):
    await mp(m, titre, f"Serveur : **{ctx.guild.name}**" + (f"\nRaison : {raison}" if raison else ""))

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
    verifier(ctx, m); sanctionnes.add(m.id); await prevenir(ctx, m, "🔨 Tu as été banni", raison); await m.ban(reason=raison); await ok(ctx, f"{m} banni. Raison : {raison}")
@bot.hybrid_command()
@staff()
async def unban(ctx, user_id: str):
    if not user_id.isdigit(): raise commands.BadArgument("ID invalide.")
    await ctx.guild.unban(discord.Object(int(user_id))); await ok(ctx, f"{user_id} débanni")
@bot.hybrid_command()
@staff()
async def kick(ctx, m: discord.Member, *, raison="Aucune"):
    verifier(ctx, m); sanctionnes.add(m.id); await prevenir(ctx, m, "👢 Tu as été expulsé", raison); await m.kick(reason=raison); await ok(ctx, f"{m} expulsé. Raison : {raison}")
@bot.hybrid_command()
@staff()
async def mute(ctx, m: discord.Member, temps="10m", *, raison="Aucune"):
    s = min(duree(temps), 28*86400)
    if niveau(ctx.author) >= 2: verifier(ctx, m)
    else:  # citoyen Perm 3 : mute limité
        if m.bot or m == ctx.author or m == ctx.guild.owner or niveau(m) > 0:
            raise commands.BadArgument("Tu ne peux pas mute ce membre.")
        if m.is_timed_out(): raise commands.BadArgument("Ce membre est déjà muet.")
        reste = attente.get(cle(ctx.guild, ctx.author), 0) + 600 - time.time()
        if reste > 0: raise commands.BadArgument(f"Attends encore {int(reste // 60) + 1} min.")
        if s > 600: s, temps = 600, "10m"
        attente[cle(ctx.guild, ctx.author)] = time.time()
        raison = f"{raison} (Perm 3 : {ctx.author.display_name})"
    await m.timeout(dt.timedelta(seconds=s), reason=raison); await prevenir(ctx, m, f"🔇 Tu es muet pendant {temps}", raison); await ok(ctx, f"{m.mention} muet {temps}. Raison : {raison}")
@bot.hybrid_command()
@staff()
async def unmute(ctx, m: discord.Member):
    verifier(ctx, m); await m.timeout(None); await prevenir(ctx, m, "🔊 Tu peux de nouveau parler"); await ok(ctx, f"{m.mention} peut reparler")
@bot.hybrid_command()
@staff()
async def warn(ctx, m: discord.Member, *, raison="Aucune"):
    verifier(ctx, m); l = D["warns"].setdefault(cle(ctx.guild, m), []); l.append(raison); save()
    await prevenir(ctx, m, f"⚠️ Avertissement n°{len(l)}", raison)
    await ok(ctx, f"{m.mention} averti ({len(l)}) : {raison}")
    if len(l) == 3: await m.timeout(dt.timedelta(hours=1)); await ctx.send("⏳ 3 avertissements : muet 1 h"); await prevenir(ctx, m, "🔇 Tu es muet pendant 1 h", "3 avertissements")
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
    await prevenir(ctx, m, "✅ Un avertissement t'a été retiré")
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
    n = niveau(ctx.author)
    titres = {1:"🎫 Support et animation", 2:"🧪 Modérateur Test", 3:"🛡️ Modérateur", 4:"🔱 Responsable Staff", 5:"👑 Administration"}
    e = emb("📖 Tes commandes", "Utilisables avec `!` ou `/`")
    for k, t in titres.items():
        if k <= n: e.add_field(name=t, value=" ".join(f"`!{c}`" for c, v in NIVEAUX.items() if v == k), inline=False)
    if peut_pv(ctx.author) or n >= 3: e.add_field(name="🔐 Vocal privé", value=" ".join(f"`!{c}`" for c in sorted(VOCAL)), inline=False)
    await ctx.send(embed=e)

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
    verifier(ctx, m); sanctionnes.add(m.id); await prevenir(ctx, m, "👢 Tu as été expulsé", raison); await m.ban(reason=raison, delete_message_seconds=86400); await ctx.guild.unban(m)
    await ok(ctx, f"{m} expulsé et messages effacés (24 h)")
@bot.hybrid_command(description="Effacer tous les avertissements")
@staff()
async def clearwarns(ctx, m: discord.Member):
    D["warns"].pop(cle(ctx.guild, m), None); save(); await prevenir(ctx, m, "✅ Tes avertissements ont été effacés"); await ok(ctx, f"Avertissements de {m} effacés")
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
    if isinstance(err, commands.CheckFailure): texte = "Tu n'as pas le niveau pour cette commande."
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
@ac.choices(usage=[ac.Choice(name=x, value=x) for x in ("logs", "bienvenue", "depart", "absences", "comptage")])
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

# ---------------- RÔLE FIDÈLE (tag ou lien en statut) ----------------
def role_fidele(g):
    def plat(t): return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c)).lower()
    return next((r for r in g.roles if "fidele" in plat(r.name)), None)

def porte_tag(m):
    p = getattr(m, "primary_guild", None)
    return bool(p and p.identity_enabled and p.id == m.guild.id)

def lien_en_statut(m):
    code = D["cfg"].get(f"{m.guild.id}-invite")
    if not code: return False
    motif = rf"/\s*{re.escape(code)}(?![\w-])"
    # NFKC remet les polices stylisées en lettres normales
    return any(isinstance(a, discord.CustomActivity)
               and re.search(motif, unicodedata.normalize("NFKC", a.name or ""), re.I) for a in m.activities)

async def maj_fidele(m):
    role = role_fidele(m.guild)
    if m.bot or not role: return
    merite = porte_tag(m) or lien_en_statut(m)
    try:
        if merite and role not in m.roles: await m.add_roles(role, reason="Tag ou lien du serveur")
        # hors ligne, le statut est invisible : on ne retire rien
        elif not merite and role in m.roles and m.status != discord.Status.offline:
            await m.remove_roles(role, reason="Plus de tag ni de lien")
    except discord.HTTPException as e: print(f"Rôle fidèle impossible : {e}")

@bot.listen()
async def on_presence_update(avant, apres): await maj_fidele(apres)
@bot.listen("on_member_update")
async def fidele_membre(avant, apres): await maj_fidele(apres)
@bot.listen("on_user_update")
async def fidele_profil(avant, apres):
    for g in apres.mutual_guilds:
        m = g.get_member(apres.id)
        if m: await maj_fidele(m)
@bot.listen("on_member_join")
async def fidele_arrivee(m): await maj_fidele(m)

@tasks.loop(minutes=10)
async def verif_fideles():
    for g in bot.guilds:
        for m in g.members: await maj_fidele(m)
@verif_fideles.before_loop
async def attendre_fideles(): await bot.wait_until_ready()

@bot.tree.command(name="config-fidele", description="Lien d'invitation qui donne le rôle Fidèle")
@admin
async def config_fidele(i: discord.Interaction, lien: str):
    code = lien.strip().rstrip("/").split("/")[-1]
    D["cfg"][f"{i.guild.id}-invite"] = code; save()
    role = role_fidele(i.guild)
    await rep(i, "💖 Rôle Fidèle", f"Lien suivi : discord.gg/{code}\n" + (f"Rôle : {role.mention}" if role else "⚠️ Crée un rôle nommé 💖 Fidèle."), True)

# ---------------- VOCAUX PRIVÉS ----------------
def peut_pv(m): return any(simple(r.name) == "vocal privé" for r in getattr(m, "roles", []))

def mon_vocal(ctx, libre=False):
    c = ctx.author.voice.channel if ctx.author.voice else None
    if not c: raise commands.BadArgument("Rejoins d'abord un salon vocal.")
    proprio_id = D["pv"].get(str(c.id))
    if libre and proprio_id in (None, ctx.author.id): return c
    if not libre and proprio_id and (proprio_id == ctx.author.id or niveau(ctx.author) >= 3): return c
    raise commands.BadArgument("Ce vocal est privé par quelqu'un d'autre." if proprio_id else "Ce vocal n'est pas privé : fais !pv.")

async def liberer(c):
    if D["pv"].pop(str(c.id), None) is None: return
    save()
    try:
        if c.category: await c.edit(sync_permissions=True, user_limit=0)
    except discord.HTTPException as e: print(f"Retrait PV impossible : {e}")

@bot.hybrid_command(description="Rendre ton vocal privé")
@staff()
async def pv(ctx):
    c = mon_vocal(ctx, libre=True)
    if c == ctx.guild.afk_channel: raise commands.BadArgument("Impossible sur le salon AFK.")
    o = c.overwrites
    for r in (ctx.guild.default_role, discord.utils.get(ctx.guild.roles, name="🌸 Membre")):
        if r:
            x = o.get(r, discord.PermissionOverwrite()); x.connect = False; o[r] = x
    for m in [ctx.author, ctx.guild.me, *c.members]:
        o[m] = discord.PermissionOverwrite(view_channel=True, connect=True)
    await c.edit(overwrites=o); D["pv"][str(c.id)] = ctx.author.id; save()
    await ctx.send(f"🔒 {c.name} est privé. `!inviter @membre` pour ajouter quelqu'un.")

@bot.hybrid_command(description="Rouvrir ton vocal")
@staff()
async def unpv(ctx):
    c = mon_vocal(ctx); await liberer(c); await ctx.send(f"🔓 {c.name} est de nouveau ouvert")

@bot.hybrid_command(description="Inviter dans ton vocal privé")
@staff()
async def inviter(ctx, m: discord.Member):
    c = mon_vocal(ctx); await c.set_permissions(m, view_channel=True, connect=True)
    await mp(m, "🔐 Invitation", f"{ctx.author.display_name} t'invite dans **{c.name}** ({ctx.guild.name}).")
    await ctx.send(f"✅ {m.display_name} peut rejoindre")

@bot.hybrid_command(description="Retirer quelqu'un de ton vocal privé")
@staff()
async def virer(ctx, m: discord.Member):
    c = mon_vocal(ctx)
    if m == ctx.author or niveau(m) > niveau(ctx.author): raise commands.BadArgument("Tu ne peux pas virer ce membre.")
    await c.set_permissions(m, connect=False)
    if m.voice and m.voice.channel == c: await m.move_to(None)
    await ctx.send(f"🚪 {m.display_name} retiré")

@bot.hybrid_command(description="Limiter les places")
@staff()
async def limite(ctx, places: int):
    c = mon_vocal(ctx); n = max(0, min(places, 99)); await c.edit(user_limit=n); await ctx.send(f"👥 Limite : {n or 'aucune'}")

@bot.hybrid_command(description="Renommer ton salon temporaire")
@staff()
async def nomvoc(ctx, *, nom: str):
    c = mon_vocal(ctx)
    if not c.name.startswith("🔊 Salon de "): raise commands.BadArgument("Seulement sur un salon créé avec ➕.")
    await c.edit(name=f"🔊 Salon de {nom[:60]}"); await ctx.send("✏️ Salon renommé")

@bot.hybrid_command(description="Aide des vocaux privés")
@staff()
async def vocal(ctx):
    await ctx.send(embed=emb("🔐 Vocal privé", "`!pv` `!unpv` `!inviter @membre` `!virer @membre` `!limite 5` `!nomvoc nom`\nLe privé s'enlève tout seul quand tu quittes le vocal."))

@bot.listen("on_voice_state_update")
async def quitter_pv(m, avant, apres):
    c = avant.channel
    if c and c != apres.channel and D["pv"].get(str(c.id)) == m.id: await liberer(c)

@bot.listen("on_ready")
async def nettoyer_pv():
    for cid, uid in list(D["pv"].items()):
        c = bot.get_channel(int(cid))
        if not c: D["pv"].pop(cid); save()
        elif uid not in [x.id for x in c.members]: await liberer(c)

bot.add_check(acces)

# ---------------- PERMS CITOYENS ----------------
attente = {}
PERMS = ["⭐ Perm 1", "⭐⭐ Perm 2", "⭐⭐⭐ Perm 3"]
def role_perm(g, n): return next((r for r in g.roles if re.search(rf"perm ?{n}\b", r.name.lower())), None)
def a_perm3(m): return any(re.search(r"perm ?3\b", r.name.lower()) for r in getattr(m, "roles", []))

class BoutonPerm(ui.View):
    def __init__(self): super().__init__(timeout=None)
    @ui.button(label="Obtenir la Perm 3", emoji="⭐", custom_id="p_perm3", style=discord.ButtonStyle.primary)
    async def prendre(self, i, b):
        requis = i.guild.get_role(D["cfg"].get(f"perm3-{i.message.id}") or 0)
        if D["cfg"].get(f"perm3-{i.message.id}") and requis not in i.user.roles:
            return await i.response.send_message("Il te manque le rôle requis.", ephemeral=True)
        r = role_perm(i.guild, 3)
        if not r: return await i.response.send_message("Le rôle Perm 3 n'existe pas encore.", ephemeral=True)
        try: await i.user.add_roles(r, reason="Bouton Perm 3")
        except discord.HTTPException:
            return await i.response.send_message("Impossible : le rôle du bot doit être au-dessus.", ephemeral=True)
        await i.response.send_message("⭐⭐⭐ Perm 3 obtenue ! `!mute @membre 5m raison` (10 min maximum, une fois toutes les 10 min).", ephemeral=True)

@bot.tree.command(name="panel-perm3", description="Poster le bouton Perm 3 dans ce salon")
@admin
async def panel_perm3(i: discord.Interaction, texte: str = "Clique pour obtenir la Perm 3. Tout abus peut entraîner son retrait.", role_requis: discord.Role = None):
    await i.response.defer(ephemeral=True)
    for n, nom in enumerate(PERMS, 1):
        if not role_perm(i.guild, n):
            try: await asyncio.wait_for(i.guild.create_role(name=nom, colour=discord.Colour(0xf1c40f)), 45)
            except (asyncio.TimeoutError, discord.HTTPException):
                return await i.followup.send(f"Impossible de créer « {nom} ». Crée les rôles à la main puis recommence.", ephemeral=True)
    m = await i.channel.send(embed=emb("⭐⭐⭐ Perm 3", texte), view=BoutonPerm())
    if role_requis: D["cfg"][f"perm3-{m.id}"] = role_requis.id; save()
    await i.followup.send("✅ Bouton posté", ephemeral=True)

@bot.hybrid_command(description="Annonce avec @everyone")
@staff()
async def everyone(ctx, salon_cible: discord.TextChannel, *, message: str):
    await salon_cible.send("@everyone", embed=emb("📣 Annonce", message), allowed_mentions=discord.AllowedMentions(everyone=True))
    await ok(ctx, f"Annonce envoyée à tous dans {salon_cible.mention}")

# ---------------- ABSENCES DU STAFF ----------------
async def salon_absences(g):
    c = salon(g, "absences", "🗓️・logs-absence")
    if c: return c
    return await g.create_text_channel("🗓️・logs-absence", category=discord.utils.get(g.categories, name="🛡️ STAFF"), overwrites=droits(g, "staff"))

class FormAbsence(ui.Modal, title="Déclarer une absence"):
    debut = ui.TextInput(label="Date de départ (JJ/MM/AAAA)", max_length=10)
    fin = ui.TextInput(label="Date de retour (JJ/MM/AAAA)", max_length=10)
    motif = ui.TextInput(label="Motif", style=discord.TextStyle.paragraph, max_length=500)
    pseudo = ui.TextInput(label="Nom Discord", max_length=60)
    autre = ui.TextInput(label="Autre (remplaçant, disponibilité...)", style=discord.TextStyle.paragraph, required=False, max_length=500)
    def __init__(self, membre):
        super().__init__(); self.pseudo.default = membre.name
    async def on_submit(self, i):
        try: a, b = (dt.datetime.strptime(x.value.strip(), "%d/%m/%Y") for x in (self.debut, self.fin))
        except ValueError:
            return await i.response.send_message("Date invalide. Exemple : 05/01/2027. Reclique sur le bouton.", ephemeral=True)
        if b < a: return await i.response.send_message("Le retour doit être après le départ.", ephemeral=True)
        await i.response.defer(ephemeral=True)
        e = emb("🗓️ Absence d'un membre du staff", i.user.mention, 0xf1c40f)
        for nom, val in (("Nom Discord", self.pseudo.value), ("Départ", self.debut.value), ("Retour", self.fin.value),
                         ("Durée", f"{(b - a).days + 1} jour(s)"), ("Motif", self.motif.value), ("Autre", self.autre.value or "Rien")):
            e.add_field(name=nom, value=val, inline=nom in ("Départ", "Retour", "Durée"))
        try:
            c = await salon_absences(i.guild); await c.send(embed=e)
        except discord.HTTPException:
            return await i.followup.send("Impossible d'envoyer dans le salon des absences. Préviens un admin.", ephemeral=True)
        await i.followup.send("✅ Ton absence a été enregistrée.", ephemeral=True)

class PanneauAbsence(ui.View):
    def __init__(self): super().__init__(timeout=None)
    async def interaction_check(self, i):
        if niveau(i.user) >= 1: return True
        await i.response.send_message("Réservé au staff.", ephemeral=True); return False
    @ui.button(label="Déclarer une absence", emoji="🗓️", custom_id="abs_go", style=discord.ButtonStyle.primary)
    async def go(self, i, b): await i.response.send_modal(FormAbsence(i.user))

@bot.tree.command(name="panel-absence", description="Créer les 2 salons d'absence et le bouton")
@admin
async def panel_absence(i: discord.Interaction):
    await i.response.defer(ephemeral=True)
    g = i.guild
    logs = await salon_absences(g)
    c = discord.utils.get(g.text_channels, name="📝・absence")
    if not c:
        c = await g.create_text_channel("📝・absence", category=logs.category, overwrites=droits(g, "staff"))
    await c.send(embed=emb("🗓️ Absences du staff", "Tu vas être absent ? Clique sur le bouton et remplis le formulaire."), view=PanneauAbsence())
    await i.followup.send(f"✅ Bouton dans {c.mention}, absences dans {logs.mention}.", ephemeral=True)

@bot.tree.command(name="test-fidele", description="Pourquoi ce membre a (ou pas) le rôle Fidèle")
@admin
async def test_fidele(i: discord.Interaction, membre: discord.Member):
    await i.response.defer(ephemeral=True)
    m = i.guild.get_member(membre.id) or membre
    role, code = role_fidele(i.guild), D["cfg"].get(f"{i.guild.id}-invite")
    statut = next((a.name for a in m.activities if isinstance(a, discord.CustomActivity)), None)
    lignes = [f"{'✅' if code else '❌'} Lien configuré : {code or 'fais /config-fidele .gg/Natsumie'}",
              f"{'✅' if role else '❌'} Rôle : {role.name if role else 'crée un rôle 💖 Fidèle'}",
              f"{'✅' if role and i.guild.me.top_role > role and i.guild.me.guild_permissions.manage_roles else '❌'} Le bot peut donner ce rôle",
              f"{'✅' if m.status != discord.Status.offline else '❌'} Membre visible (ni hors ligne ni invisible)",
              f"Statut lu : {statut or 'aucun'}",
              f"{'✅' if lien_en_statut(m) else '❌'} Lien trouvé · {'✅' if porte_tag(m) else '❌'} Tag porté"]
    await maj_fidele(m)
    await i.followup.send(embed=emb(f"💖 Test : {m.display_name}", "\n".join(lignes)), ephemeral=True)

# ---------------- CONFESSIONS ----------------
verrou_conf = asyncio.Lock()
delai_conf = {}

async def poster_confession(salon_, embed):
    """Poste le message avec le bouton et retire le bouton du précédent."""
    cle_salon = str(salon_.id)
    ancien = D["conf"].get(cle_salon)
    m = await salon_.send(embed=embed, view=BoutonConfession())
    D["conf"][cle_salon] = m.id; save()
    if ancien:
        try: await salon_.get_partial_message(ancien).edit(view=None)
        except discord.HTTPException: pass

class FormConfession(ui.Modal, title="Confession anonyme"):
    texte = ui.TextInput(label="Ta confession", style=discord.TextStyle.paragraph, max_length=1500)
    async def on_submit(self, i):
        await i.response.defer(ephemeral=True)
        g, t = i.guild, self.texte.value
        interdit = any(re.search(rf"\b{re.escape(x)}\b", t.lower()) for x in D["cfg"].get(f"{g.id}-mots", []))
        if interdit or re.search(r"https?://|discord\.gg/", t.lower()):
            return await i.followup.send("Ta confession contient un lien ou un mot interdit.", ephemeral=True)
        if i.user.is_timed_out(): return await i.followup.send("Tu es muet pour le moment.", ephemeral=True)
        async with verrou_conf:
            if time.time() - delai_conf.get(i.user.id, 0) < 60:
                return await i.followup.send("Attends une minute entre deux confessions.", ephemeral=True)
            delai_conf[i.user.id] = time.time()
            n = D["conf"].get(f"n-{g.id}", 0) + 1; D["conf"][f"n-{g.id}"] = n
            await poster_confession(i.channel, emb(f"🤫 Confession #{n}", t, 0x9b59b6))
        await log(g, f"🤫 Confession #{n}", f"Auteur : {i.user} ({i.user.id})\n{t}")
        await i.followup.send("✅ Confession envoyée anonymement.", ephemeral=True)

class BoutonConfession(ui.View):
    def __init__(self): super().__init__(timeout=None)
    @ui.button(label="Se confesser", emoji="🤫", custom_id="conf_go", style=discord.ButtonStyle.secondary)
    async def go(self, i, b): await i.response.send_modal(FormConfession())

@bot.tree.command(name="panel-confession", description="Lancer les confessions dans ce salon")
@admin
async def panel_confession(i: discord.Interaction):
    await i.response.defer(ephemeral=True)
    await poster_confession(i.channel, emb("🤫 Confessions", "Clique sur le bouton pour te confesser. Les autres membres ne voient pas ton nom, mais le staff peut le retrouver en cas d'abus.", 0x9b59b6))
    await i.followup.send("✅ Confessions activées dans ce salon.", ephemeral=True)

# ---------------- ANTI-RAID ----------------
RAID_NB, RAID_SEC = 6, 15       # 6 arrivées en 15 s = raid
RAID_DUREE = 600                # mode raid : 10 minutes
NUKE_NB, NUKE_SEC = 3, 30       # 3 suppressions/bans en 30 s
arrivees = defaultdict(deque); fin_raid = {}; actions = defaultdict(deque)

async def antiraid(m):
    """True si le nouveau membre a été expulsé."""
    g, now = m.guild, time.time()
    if not D["cfg"].get(f"{g.id}-antiraid", True): return False
    q = arrivees[g.id]; q.append((now, m.id))
    while q and now - q[0][0] > RAID_SEC: q.popleft()
    cibles = [m]
    if len(q) >= RAID_NB:
        if fin_raid.get(g.id, 0) < now:
            await log(g, "🚨 RAID détecté", "Les nouveaux arrivants sont expulsés pendant 10 min. /antiraid False pour arrêter.")
            cibles = [x for _, uid in q if (x := g.get_member(uid))]   # ceux déjà entrés aussi
        fin_raid[g.id] = now + RAID_DUREE
    if fin_raid.get(g.id, 0) < now: return False
    for x in cibles:
        sanctionnes.add(x.id)
        await mp(x, "🛡️ Protection anti-raid", f"**{g.name}** bloque temporairement les arrivées. Réessaie dans 10 minutes.")
        try: await x.kick(reason="Anti-raid")
        except discord.HTTPException: pass
    return True

async def antinuke(g, action, cible_id):
    if not D["cfg"].get(f"{g.id}-antiraid", True): return
    await asyncio.sleep(1)
    try:
        async for e in g.audit_logs(limit=5, action=action):
            if e.target and e.target.id == cible_id: break
        else: return
    except discord.HTTPException: return
    u = e.user
    if not u or u.id in (g.owner_id, g.me.id): return
    q = actions[(g.id, u.id)]; now = time.time(); q.append(now)
    while q and now - q[0] > NUKE_SEC: q.popleft()
    if len(q) < NUKE_NB: return
    q.clear(); m = g.get_member(u.id)
    if not m: return
    try:
        if m.bot: await m.kick(reason="Anti-raid")
        else: await m.remove_roles(*[r for r in m.roles if r.is_assignable()], reason="Anti-raid")
        await log(g, "🚨 Anti-nuke", f"{m} a été bloqué (suppressions ou bans en série).")
    except discord.HTTPException:
        await log(g, "🚨 Anti-nuke", f"Impossible de bloquer {m} : monte le rôle du bot tout en haut.")

@bot.listen()
async def on_guild_channel_delete(c): await antinuke(c.guild, discord.AuditLogAction.channel_delete, c.id)
@bot.listen()
async def on_guild_role_delete(r): await antinuke(r.guild, discord.AuditLogAction.role_delete, r.id)
@bot.listen()
async def on_member_ban(g, u): await antinuke(g, discord.AuditLogAction.ban, u.id)

@bot.tree.command(name="antiraid", description="Activer ou couper l'anti-raid")
@admin
async def antiraid_cmd(i: discord.Interaction, actif: bool):
    D["cfg"][f"{i.guild.id}-antiraid"] = actif; save()
    fin_raid.pop(i.guild.id, None); arrivees.pop(i.guild.id, None)
    await rep(i, "🛡️ Anti-raid", "Activé" if actif else "Désactivé", True)

# ---------------- COMPTEUR ----------------
@bot.listen("on_message")
async def compter(msg):
    if msg.author.bot or not msg.guild: return
    c = salon(msg.guild, "comptage", "🧮・comptage")
    t = msg.content.strip()
    if msg.channel != c or not re.fullmatch(r"[0-9]{1,9}", t): return
    k = str(msg.guild.id); actuel = D["compte"].get(k, 0)
    if int(t) == actuel + 1:
        D["compte"][k] = actuel + 1
        u = cle(msg.guild, msg.author); D["comptes"][u] = D["comptes"].get(u, 0) + 1; save()
        await msg.add_reaction("✅")
    else:
        D["compte"][k] = 0; save()
        await msg.add_reaction("❌")
        await msg.channel.send(f"💥 {msg.author.mention} s'est trompé à **{actuel + 1}** ! On recommence à 0, le prochain nombre est **1**.")

# ---------------- PROFIL ----------------
@bot.hybrid_command(description="Voir un profil complet")
@commands.guild_only()
async def profile(ctx, membre: discord.Member = None):
    m = membre or ctx.author; g = ctx.guild; k = cle(g, m)
    xp = D["xp"].get(k, 0); niv = int((xp / 100) ** .5)
    tri = sorted((v for c, v in D["xp"].items() if c.startswith(f"{g.id}-")), reverse=True)
    rang_ = f"#{tri.index(xp) + 1}" if xp else "Non classé"
    reste = 100 * (niv + 1) ** 2 - xp
    plein = int(10 * (xp - 100 * niv ** 2) / (100 * (2 * niv + 1)))
    e = emb(f"👤 Profil de {m.display_name}", f"{m.mention}\n`{'▰' * plein}{'▱' * (10 - plein)}` encore {reste} XP")
    e.set_thumbnail(url=m.display_avatar.url)
    for nom, val in (("📈 Niveau", niv), ("✨ XP", xp), ("🏆 Rang", rang_),
                     ("💰 Pièces", D["money"].get(k, 0)), ("🔢 Comptage", D["comptes"].get(k, 0)),
                     ("🎁 Lots gagnés", D["gagne"].get(k, 0)), ("⚠️ Avertissements", len(D["warns"].get(k, []))),
                     ("🎤 Vocal aujourd'hui", fmt(D["voc"].get(k, {}).get(jour(), 0))),
                     ("🎧 Vocal au total", fmt(D["voctotal"].get(k, 0))),
                     ("💬 Messages aujourd'hui", msg_jour(k)), ("📝 Messages au total", D["msgs"].get(k, 0)),
                     ("📅 Arrivé", f"<t:{int(m.joined_at.timestamp())}:R>"),
                     ("🎂 Compte créé", f"<t:{int(m.created_at.timestamp())}:R>"),
                     ("🎤 Vocal", m.voice.channel.name if m.voice else "Aucun")):
        e.add_field(name=nom, value=str(val))
    roles = [r.mention for r in reversed(m.roles[1:]) if not r.name.startswith("----")]
    e.add_field(name=f"🎭 Rôles ({len(roles)})", value=" ".join(roles[:20]) or "Aucun", inline=False)
    if liste := events(g):
        ev = liste[-1]; uid = str(m.id)
        e.add_field(name=f"🎁 Event : {ev['lot']}"[:256], inline=False,
                    value=f"🎤 {fmt(ev.get('vm', {}).get(uid, 0))} · 💬 {ev.get('mm', {}).get(uid, 0)} message(s)")
    e.set_footer(text=f"ID {m.id}")
    await ctx.send(embed=e)

@bot.hybrid_command(description="Commandes des membres")
async def aide_membres(ctx):
    e = emb("📖 Commandes des membres", "Voici tout ce que tu peux faire 🌸")
    for nom, val in (("👤 Profil", "`!profile` `!profile @membre` `!stats` `/userinfo` `/avatar`"),
                     ("📈 Niveaux", "`/rang` `/classement`"),
                     ("💰 Économie", "`/daily` `/solde` `/payer`"),
                     ("🎲 Fun", "`/pileface` `/de` `/boule-magique`"),
                     ("💬 Communauté", "`/suggestion` `/sondage` `/rappel` `/afk`"),
                     ("ℹ️ Infos", "`/serveur` `/membercount` `/ping`")):
        e.add_field(name=nom, value=val, inline=False)
    await ctx.send(embed=e)

# ---------------- /DONNER ----------------
CONTACT = "Jordkill"

def en_vocal(m): return bool(m and m.voice and m.voice.channel and m.voice.channel != m.guild.afk_channel)

@bot.tree.command(name="donner", description="Faire gagner un lot avec une réaction")
@admin
@ac.choices(objet=[ac.Choice(name=x, value=x) for x in ("Nitro", "Nitro Basic", "Décoration d'avatar", "Effet de profil", "Rôle", "Autre")])
@ac.describe(quantite="Nombre de lots (1 par gagnant)", temps="30s, 10m, 2h ou 1j", vocal="Rester en vocal jusqu'au tirage",
             precision="Détail du lot (ex : Nitro 1 mois)", condition="Autre condition, vérifiée par toi")
async def donner(i: discord.Interaction, objet: str, quantite: ac.Range[int, 1, 50], temps: str,
                 vocal: bool = False, precision: str = None, condition: str = None):
    try: s = duree(temps)
    except commands.BadArgument as err: return await i.response.send_message(str(err), ephemeral=True)
    lot = f"{objet} ({precision})" if precision else objet
    fin = int(time.time()) + s
    txt = f"Réagis avec 🎉 pour participer !\n\n**Quantité :** {quantite}\n**Tirage :** <t:{fin}:R>"
    if vocal: txt += "\n**Condition :** être en vocal quand tu réagis et y rester jusqu'au tirage (hors AFK)"
    if condition: txt += f"\n**Condition :** {condition}"
    await i.response.defer(ephemeral=True)
    m = await i.channel.send(embed=emb(f"🎁 À gagner : {lot}", txt))
    D["gw"][str(m.id)] = {"salon": i.channel.id, "fin": fin, "n": quantite, "lot": lot, "p": [], "fini": False,
                          "donner": True, "vocal": vocal}; save()
    await m.add_reaction("🎉")
    await i.followup.send("✅ Lancé", ephemeral=True)

@bot.listen()
async def on_raw_reaction_add(p):
    g = D["gw"].get(str(p.message_id))
    if not g or not g.get("donner") or g["fini"] or str(p.emoji) != "🎉" or not p.member or p.member.bot: return
    if g["vocal"] and not en_vocal(p.member):
        c = bot.get_channel(p.channel_id)
        try: await c.get_partial_message(p.message_id).remove_reaction(p.emoji, p.member)
        except discord.HTTPException: pass
        return await mp(p.member, "🔇 Rejoins un vocal", f"Pour gagner **{g['lot']}**, va en vocal puis réagis à nouveau.")
    if p.user_id not in g["p"]: g["p"].append(p.user_id); save()

@bot.listen("on_voice_state_update")
async def quitte_tirage(m, avant, apres):
    if apres.channel and apres.channel != m.guild.afk_channel: return
    for g in D["gw"].values():
        if g.get("vocal") and not g["fini"] and m.id in g["p"]:
            g["p"].remove(m.id); save()
            await mp(m, "❌ Participation annulée", f"Tu as quitté le vocal. Retire ta réaction et remets-la en vocal pour **{g['lot']}**.")

async def tirer_donner(mid):
    g = D["gw"][mid]; c = bot.get_channel(g["salon"])
    g["fini"] = True; save()
    if not c: return
    await c.send(embed=emb(f"📊 Activité pendant l'event : {g['lot']}", bilan_event(g)))
    msg = await c.fetch_message(int(mid))
    reaction = discord.utils.get(msg.reactions, emoji="🎉")
    ids = [u.id async for u in reaction.users()] if reaction else []
    valides = []
    for uid in ids:
        m = c.guild.get_member(uid)
        if m and not m.bot and (not g["vocal"] or (uid in g["p"] and en_vocal(m))): valides.append(m)
    gagnants = random.sample(valides, min(g["n"], len(valides)))
    if not gagnants: return await c.send(f"😢 Personne ne remplit les conditions pour **{g['lot']}**.")
    await c.send(f"🎉 Bravo {', '.join(m.mention for m in gagnants)} ! Tu remportes **{g['lot']}**. Envoie un MP au fonda **{CONTACT}**.")
    for m in gagnants:
        k = cle(c.guild, m); D["gagne"][k] = D["gagne"].get(k, 0) + 1
        try: await m.send(embed=emb("🎁 Tu as gagné !", f"Tu as remporté **{g['lot']}** sur **{c.guild.name}**.\nEnvoie un MP au fondateur **{CONTACT}** pour recevoir ton lot."))
        except discord.HTTPException: await c.send(f"{m.mention}, tes MP sont fermés : contacte **{CONTACT}**.")
    save()

# ---------------- STATS VOCAL ET MESSAGES ----------------
def jour(): return dt.date.today().isoformat()

def fmt(s):
    h, m = divmod(int(s) // 60, 60)
    return f"{h} h {m:02}" if h else f"{m} min"

def events(g):
    """Tirages du serveur, du plus ancien au plus récent."""
    return [x for x in D["gw"].values() if (c := bot.get_channel(x["salon"])) and c.guild == g]

@tasks.loop(minutes=1)
async def compter_vocal():
    for g in bot.guilds:
        actifs = [e for e in events(g) if not e["fini"]]
        for m in g.members:
            if m.bot or not en_vocal(m): continue
            j = D["voc"].setdefault(cle(g, m), {})
            j[jour()] = j.get(jour(), 0) + 60
            D["voctotal"][cle(g, m)] = D["voctotal"].get(cle(g, m), 0) + 60
            for vieux in sorted(j)[:-30]: del j[vieux]     # 30 derniers jours
            for e in actifs:
                v = e.setdefault("vm", {}); v[str(m.id)] = v.get(str(m.id), 0) + 60
    save()

@compter_vocal.before_loop
async def attendre_vocal(): await bot.wait_until_ready()

@bot.listen("on_message")
async def compter_messages(msg):
    if msg.author.bot or not msg.guild: return
    k = cle(msg.guild, msg.author)
    D["msgs"][k] = D["msgs"].get(k, 0) + 1
    j = D["msgjour"].get(k)
    if not j or j[0] != jour(): j = [jour(), 0]
    D["msgjour"][k] = [j[0], j[1] + 1]
    for e in events(msg.guild):
        if not e["fini"]:
            x = e.setdefault("mm", {}); uid = str(msg.author.id); x[uid] = x.get(uid, 0) + 1
    save()

def msg_jour(k):
    j = D["msgjour"].get(k)
    return j[1] if j and j[0] == jour() else 0

def bilan_event(e):
    v, x = e.get("vm", {}), e.get("mm", {})
    ids = sorted(set(v) | set(x), key=lambda u: (v.get(u, 0), x.get(u, 0)), reverse=True)[:15]
    return "\n".join(f"<@{u}> — 🎤 {fmt(v.get(u, 0))} · 💬 {x.get(u, 0)}" for u in ids) or "Aucune activité"

@bot.hybrid_command(description="Vocal et messages : aujourd'hui, total et event")
@commands.guild_only()
async def stats(ctx):
    g = ctx.guild
    def top(valeur, texte):
        l = sorted(((valeur(cle(g, m)), m) for m in g.members if not m.bot), key=lambda t: t[0], reverse=True)[:5]
        return "\n".join(f"{m.mention} — {texte(v)}" for v, m in l if v) or "Rien pour l'instant"
    e = emb("📊 Statistiques")
    e.add_field(name="🎤 Vocal aujourd'hui", value=top(lambda k: D["voc"].get(k, {}).get(jour(), 0), fmt), inline=False)
    e.add_field(name="💬 Messages aujourd'hui", value=top(msg_jour, str), inline=False)
    e.add_field(name="💬 Messages au total", value=top(lambda k: D["msgs"].get(k, 0), str), inline=False)
    await ctx.send(embed=e)
    liste = events(g)
    if liste:
        ev = liste[-1]
        await ctx.send(embed=emb(f"🎁 Event {'terminé' if ev['fini'] else 'en cours'} : {ev['lot']}", bilan_event(ev)))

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
            await mp(u, "⚠️ Message supprimé", f"Serveur : **{g.name}**\nRaison : {raison}")
            return await log(g, "🛡️ Automod", f"{u} : {raison}")
    k = cle(g, u)
    if time.time() - dernier_xp.get(k, 0) > 60:
        dernier_xp[k] = time.time(); avant = D["xp"].get(k, 0); D["xp"][k] = avant + 15; save()
        if int(((avant+15)/100)**.5) > int((avant/100)**.5):
            await msg.channel.send(f"🎉 {u.mention} passe niveau {int(((avant+15)/100)**.5)} !")

@bot.listen()
async def on_member_join(m):
    if await antiraid(m): return
    c = salon(m.guild, "bienvenue", "👋・bienvenue")
    if c: await c.send(D["cfg"].get(f"{m.guild.id}-msg", "🌸 Bienvenue {membre} ! Lis le règlement, valide la vérification, choisis tes rôles puis viens te présenter. Bon séjour parmi nous !").replace("{membre}", m.mention))
    await mp(m, f"🌸 Bienvenue sur {m.guild.name} !", "Lis le règlement, valide la vérification puis choisis tes rôles. Bon séjour !")
    await log(m.guild, "📥 Arrivée", str(m))
@bot.listen()
async def on_member_remove(m):
    c = salon(m.guild, "depart", "👋・bienvenue")
    if c: await c.send(f"👋 {m.display_name} a quitté le serveur.")
    if m.id in sanctionnes: sanctionnes.discard(m.id)
    else: await mp(m, "👋 À bientôt", f"Tu as quitté **{m.guild.name}**. Tu es le bienvenu quand tu veux.")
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
