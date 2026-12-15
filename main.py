import os
import discord
from discord.ext import commands
import json
import discord
from discord.ext import commands
import aiohttp
from flask import Flask
from threading import Thread
app = Flask('')
@app.route('/')
def home():
    return "Bot online!"

def run():
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 8080)))

def keep_alive():
    t = Thread(target=run)
    t.start()
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Online como {bot.user}")

def carregar():
    try:
        with open("config_premium.json", "r") as f:
            return json.load(f)
    except:
        return {}

def salvar(dados):
    with open("config_premium.json", "w") as f:
        json.dump(dados, f, indent=4)
def is_staff(member, guild=None):
    if guild is not None:
        real = guild.get_member(member.id)
        if real is not None:
            member = real
    if guild is not None and member.id == guild.owner_id:
        return True
    try:
        if member.guild_permissions.administrator:
            return True
        if member.guild_permissions.manage_guild:
            return True
    except:
        pass
    try:
        for role in member.roles:
            if role.name.lower() in ["staff", "admin", "adm", "mod", "suporte", "dono"]:
                return True
    except:
        pass
    return False
# --- MODAIS (janelinhas que abrem) ---

class TituloModal(discord.ui.Modal, title="Mudar Título"):
    titulo = discord.ui.TextInput(label="Novo título do painel", max_length=100)
    async def on_submit(self, interaction):
        cfg = carregar()
        g = str(interaction.guild.id)
        cfg.setdefault(g, {})["titulo"] = self.titulo.value
        salvar(cfg)
        await interaction.response.send_message(f"✅ Título mudado para: **{self.titulo.value}**", ephemeral=True)

class DescModal(discord.ui.Modal, title="Mudar Descrição"):
    desc = discord.ui.TextInput(label="Nova descrição", style=discord.TextStyle.paragraph, max_length=500)
    async def on_submit(self, interaction):
        cfg = carregar()
        g = str(interaction.guild.id)
        cfg.setdefault(g, {})["descricao"] = self.desc.value
        salvar(cfg)
        await interaction.response.send_message("✅ Descrição atualizada!", ephemeral=True)

class EmbedModal(discord.ui.Modal, title="Add Imagem / Gif"):
    link = discord.ui.TextInput(label="Link da imagem ou gif", placeholder="https://...")
    async def on_submit(self, interaction):
        cfg = carregar()
        g = str(interaction.guild.id)
        cfg.setdefault(g, {})["imagem"] = self.link.value
        salvar(cfg)
        await interaction.response.send_message("✅ Imagem salva! Vai aparecer no painel.", ephemeral=True)
        
class NomeBotModal(discord.ui.Modal, title="Mudar Nome do Bot"):
    nome = discord.ui.TextInput(label="Novo nome do bot", placeholder="Ex: AP STORE Premium", max_length=32)
    async def on_submit(self, interaction):
        try:
            await interaction.guild.me.edit(nick=self.nome.value)
            await interaction.response.send_message(f"✅ Nome do bot mudado para **{self.nome.value}**!", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"❌ Não consegui. O Discord só deixa 2 trocas por hora.\nErro: {e}", ephemeral=True)
            
class FotoBotModal(discord.ui.Modal, title="Mudar Foto do Bot"):
    link = discord.ui.TextInput(label="Link da nova foto", placeholder="https://... .png ou .jpg")
    async def on_submit(self, interaction):
        await interaction.response.defer(ephemeral=True)
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.link.value) as resp:
                    if resp.status != 200:
                        return await interaction.followup.send("❌ Não consegui baixar essa imagem. Vê se o link tá certinho.", ephemeral=True)
                    dados = await resp.read()
            await interaction.guild.me.edit(avatar=dados)
            await interaction.followup.send("✅ Foto do bot mudada!", ephemeral=True)
        except Exception as e:
            await interaction.followup.send(f"❌ Erro: {e}", ephemeral=True)

# --- PAINEL DE CONFIG ---

class ConfigView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Mudar Título", style=discord.ButtonStyle.primary, emoji="✏️")
    async def btn_titulo(self, interaction, button):
        await interaction.response.send_modal(TituloModal())

    @discord.ui.button(label="Mudar Descrição", style=discord.ButtonStyle.primary, emoji="📝")
    async def btn_desc(self, interaction, button):
        await interaction.response.send_modal(DescModal())

    @discord.ui.button(label="Add Embed / Imagem", style=discord.ButtonStyle.success, emoji="🖼️")
    async def btn_embed(self, interaction, button):
        await interaction.response.send_modal(EmbedModal())

    @discord.ui.button(label="Canal de Logs", style=discord.ButtonStyle.secondary, emoji="📁")
    async def btn_logs(self, interaction, button):
        await interaction.response.send_message("Marca o canal de logs aqui no chat: `#canal` e eu salvo. (Na próxima versão vai ser por menu, por enquanto digita o ID)", ephemeral=True)
    @discord.ui.button(label="Mudar Nome do Bot", style=discord.ButtonStyle.danger, emoji="🤖")
    async def btn_nome_bot(self, interaction, button):
        await interaction.response.send_modal(NomeBotModal())
        
    @discord.ui.button(label="Mudar Foto do Bot", style=discord.ButtonStyle.danger, emoji="📸")
    async def btn_foto_bot(self, interaction, button):
        await interaction.response.send_modal(FotoBotModal())

# --- PAINEL DE TICKET ---

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Abrir Ticket", style=discord.ButtonStyle.primary, emoji="🎫")
    async def abrir(self, interaction, button):
        guild = interaction.guild
        cfg = carregar().get(str(guild.id), {})
        titulo = cfg.get("titulo", "Suporte")
        # Cria o canal
        canal = await guild.create_text_channel(f"ticket-{interaction.user.name}")
        await canal.send(f"Olá {interaction.user.mention}! Aguarde atendimento.\n\n🔒 Pra fechar, clique no botão abaixo.", view=FecharView())
        await interaction.response.send_message(f"✅ Ticket criado: {canal.mention}", ephemeral=True)

    @discord.ui.button(label="Fechar Ticket", style=discord.ButtonStyle.danger, emoji="🔒")
    async def fechar(self, interaction, button):
        await interaction.channel.delete()

class FecharView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="🔒 Fechar Ticket", style=discord.ButtonStyle.danger)
    async def fechar(self, interaction, button):
        await interaction.channel.delete()

# --- COMANDOS ---

@bot.command()
async def config(ctx):
    embed = discord.Embed(title="⚙️ Painel de Configuração Premium", description="Clique em um botão para configurar o bot.\nTudo sem comando, só clicando!", color=0x00ff00)
    await ctx.send(embed=embed, view=ConfigView())

@bot.command()
async def painel(ctx):
    cfg = carregar().get(str(ctx.guild.id), {})
    embed = discord.Embed(
        title=cfg.get("titulo", "🎫 Abrir Ticket"),
        description=cfg.get("descricao", "Clique no botão abaixo para abrir um ticket!"),
        color=0x5865F2
    )
    if cfg.get("imagem"):
        embed.set_image(url=cfg.get("imagem"))
    await ctx.send(embed=embed, view=TicketView())

# ========= CONFIG PADRÃO =========
CONFIG = {
    "titulo": "🎫 AP STORE - Atendimento",
    "painel_msg": "Clique no botão abaixo para abrir um ticket e falar com nossa equipe!",
    "welcome_msg": "Olá {user}, descreva o que você quer comprar que já vamos te atender!",
    "cor": 0x8B00FF,
    "botao": "Abrir Ticket"
}
# ================================

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Abrir Ticket", style=discord.ButtonStyle.primary, emoji="🎫", custom_id="abrir_ticket")
    async def abrir_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        user = interaction.user
        for ch in guild.text_channels:
            if ch.name == f"ticket-{user.name.lower()}":
                await interaction.response.send_message(f"Tu já tem um ticket: {ch.mention}", ephemeral=True)
                return
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            user: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }
        channel = await guild.create_text_channel(f"ticket-{user.name}", overwrites=overwrites)
        msg = CONFIG["welcome_msg"].replace("{user}", user.mention)
        await channel.send(msg)
        await interaction.response.send_message(f"Ticket criado: {channel.mention}", ephemeral=True)

@bot.event
async def on_ready():
    print(f"Bot online como {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Sincronizado {len(synced)} comandos slash")
    except Exception as e:
        print(e)
    bot.add_view(TicketView())

# ===== PAINEL PRA CLIENTE =====
@bot.tree.command(name="painel", description="🎫 Criar painel de ticket Premium")
async def painel_slash(interaction: discord.Interaction):
    embed = discord.Embed(title=CONFIG["titulo"], description=CONFIG["painel_msg"], color=CONFIG["cor"])
    embed.set_footer(text=" AP STORE")
    await interaction.response.send_message(embed=embed, view=TicketView())

@bot.command()
async def fechar(ctx):
    await ctx.send("Fechando ticket...")
    await ctx.channel.delete()

# ===== MENU SÓ PRO STAFF =====
# ===== MENU SÓ PRO STAFF =====
@bot.tree.command(name="config", description="⚙️ Abrir painel de configuração Premium")
async def config_slash(interaction: discord.Interaction):
        if not is_staff(interaction.user, interaction.guild):
            return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)
        embed = discord.Embed(title="⚙️ Painel de Configuração", description=f"Título: {CONFIG['titulo']}\nMensagem: {CONFIG['painel_msg']}", color=CONFIG["cor"])
        await interaction.response.send_message(embed=embed, view=ConfigView(), ephemeral=True)

@bot.command()
@commands.has_permissions(administrator=True)
async def setpainel(ctx, *, nova_msg):
    CONFIG["painel_msg"] = nova_msg
    await ctx.send(f"✅ Mensagem do painel trocada pra: {nova_msg}")

@bot.command()
@commands.has_permissions(administrator=True)
async def setwelcome(ctx, *, nova_msg):
    CONFIG["welcome_msg"] = nova_msg
    await ctx.send(f"✅ Mensagem de boas-vindas do ticket trocada pra: {nova_msg}")

@bot.command()
@commands.has_permissions(administrator=True)
async def settitulo(ctx, *, novo):
    CONFIG["titulo"] = novo
    await ctx.send(f"✅ Título trocado pra: {novo}")

@bot.command()
@commands.has_permissions(administrator=True)
async def setcor(ctx, codigo: str):
    codigo = codigo.replace("#", "")
    CONFIG["cor"] = int(codigo, 16)
    await ctx.send(f"✅ Cor trocada!")

@bot.command()
@commands.has_permissions(administrator=True)
async def ban(ctx, membro: discord.Member, *, motivo="Sem motivo"):
    await membro.ban(reason=motivo)
    await ctx.send(f"{membro.mention} banido.")

@bot.command()
@commands.has_permissions(administrator=True)
async def kick(ctx, membro: discord.Member, *, motivo="Sem motivo"):
    await membro.kick(reason=motivo)
    await ctx.send(f"{membro.mention} expulso.")

@config.error
@setpainel.error
@setwelcome.error
@settitulo.error
@setcor.error
async def erro_staff(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Só STAFF pode usar esse comando!")
@bot.tree.command(name="teste", description="Ver meus cargos")
async def teste(interaction: discord.Interaction):
    m = await interaction.guild.fetch_member(interaction.user.id)
    if m is None:
        return await interaction.response.send_message(f"Bot não achou tu como membro! Teu ID: {interaction.user.id} | Dono: {interaction.guild.owner_id}", ephemeral=True)
    cargos = ", ".join([r.name for r in m.roles])
    await interaction.response.send_message(f"Teu ID: {m.id}\nDono: {interaction.guild.owner_id}\nTeus cargos: {cargos}\nADM? {m.guild_permissions.administrator}\nGerenciar? {m.guild_permissions.manage_guild}", ephemeral=True)
keep_alive()
bot.run(os.getenv("TOKEN"))
