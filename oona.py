import comics
import datetime
import discord
from discord.ext import commands
import io
import os
from random import randint, choice
from asyncio import sleep
import requests

DISCORD_KEY = os.environ.get("DISCORD_KEY")

with open("lcj_withurls.txt", "r") as f:
    lcjpics = [x.strip().split("\t") for x in f.readlines()]

all_comics = comics.directory.listall()

nancy_start = comics.directory.get_start_date("nancy")

bot = commands.Bot()

# bot.load_extension("cogs.cache")

commandnames = [
    ("calvin", "calvinandhobbes", "Calvin and Hobbes"),
    ("nancy", "nancy", "Nancy"),
    ("foxtrot", "foxtrot", "FoxTrot"),
]


def style_comic(name, date, url, image_url):
    dateparts = date.split("-")
    d = datetime.datetime(int(dateparts[0]), int(dateparts[1]), int(dateparts[2]))
    return discord.Embed(
        title=name,
        description=d.strftime("%A, %B %d, %Y"),
        image=image_url,
        color=discord.Colour.blue(),
        url=url,
        footer=discord.EmbedFooter(text="gocomics.com"),
    )


async def get_comic(ctx, endpoint, date, daterange=None):
    await ctx.defer()
    i = 0
    while True:
        i += 1
        try:
            effectivedate = None
            if daterange is not None:
                start = datetime.datetime.strptime(daterange[0], "%Y-%m-%d")
                end = datetime.datetime.strptime(daterange[1], "%Y-%m-%d")
                rand_days = randint(0, (end - start).days)
                effectivedate = (start + datetime.timedelta(days=rand_days)).strftime(
                    "%Y-%m-%d"
                )
            elif date is not None:
                effectivedate = date
            r = comics.search(
                endpoint,
                date="random" if effectivedate is None else effectivedate,
                force_playwright=True,
            )
            image_url = await r.image_url
            break
        except comics.exceptions.InvalidEndpointError:
            await ctx.respond(f"`{endpoint}` is not a valid GoComics endpoint.")
            return
        except ValueError:
            await ctx.respond(f"Invalid date {date}. Format: YYYY-MM-DD")
            return
        except comics.exceptions.InvalidDateError as e:
            if "Search for dates" in str(e):
                await ctx.respond(e)
                return
            elif date is not None or i > 50:
                await ctx.respond(
                    f"Could not find {r.title} for {r.date}."
                    if date is not None
                    else f"Unable to find {r.title} on random date in 50 attempts. Try again."
                )
                return
        except Exception as e:
            print("exception in comics.search:")
            print(e)
            await ctx.respond(f"Error fetching `{endpoint}`.\n```{e}```")
            return
    styled = style_comic(r.title, r.date, r.url, image_url)
    response_msg = await ctx.respond(embed=styled)
    await sleep(3)
    await response_msg.edit(embed=styled)


# for com, endpoint, title in commandnames:
#
#    def make_f(ctx, date, k=endpoint):
#        async def f():
#            print(date, k)
#            await get_random(ctx, date, k)
#
#        return f
#
#    @bot.slash_command(
#        name=com,
#        description=f"pull up a {title} strip",
#        options=[
#            discord.Option(
#                input_type=discord.SlashCommandOptionType.string,
#                name="date",
#                description="[yyyy-mm-dd] pull a specific date (random if omitted)",
#                required=False,
#            ),
#        ],
#    )
#    async def get_comic(ctx, date):
#        await make_f(ctx, date)()


@bot.slash_command(
    name="lcj", description="pull up a random Lights Camera Jackson celeb photo"
)
async def lcj(ctx):
    photo = choice(lcjpics)
    embed = discord.Embed(
        title=photo[0],
        author=discord.EmbedAuthor(f"{photo[4]} By Jackson Murphy"),
        description=photo[3],
        # image=photo[2],
        color=discord.Colour.green(),
        url=photo[1].replace("http://", "https://"),
        footer=discord.EmbedFooter(text="lights-camera-jackson.com"),
    )

    file = None

    if embed.image is None or embed.image.height is None or embed.image.height == 0:
        img = requests.get(photo[2]).content
        file = discord.File(io.BytesIO(img), filename="lcj.jpg", description=photo[3])
        pass

    response_msg = await ctx.respond(
        embed=embed,
        file=file,
    )
    # await sleep(3)
    # await response_msg.edit(embed=embed)


@bot.slash_command(
    name="pearls",
    description=f"pull up a Pearls Before Swine strip",
    options=[
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="date",
            description="[yyyy-mm-dd] pull a specific date (random if omitted)",
            required=False,
        ),
    ],
)
async def pearls(ctx, date):
    await get_comic(ctx, "pearlsbeforeswine", date)


@bot.slash_command(
    name="heathcliff",
    description=f"pull up a Heathcliff strip",
    options=[
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="date",
            description="[yyyy-mm-dd] pull a specific date (random if omitted)",
            required=False,
        ),
    ],
)
async def heathcliff(ctx, date):
    await get_comic(ctx, "heathcliff", date)


@bot.slash_command(
    name="cathy",
    description=f"pull up a Cathy strip",
    options=[
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="date",
            description="[yyyy-mm-dd] pull a specific date (random if omitted)",
            required=False,
        ),
    ],
)
async def cathy(ctx, date):
    await get_comic(ctx, "cathy", date)


@bot.slash_command(
    name="calvin",
    description=f"pull up a Calvin and Hobbes strip",
    options=[
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="date",
            description="[yyyy-mm-dd] pull a specific date (random if omitted)",
            required=False,
        ),
    ],
)
async def calvin(ctx, date):
    await get_comic(ctx, "calvinandhobbes", date)


@bot.slash_command(
    name="foxtrot",
    description=f"pull up a Foxtrot strip",
    options=[
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="date",
            description="[yyyy-mm-dd] pull a specific date (random if omitted)",
            required=False,
        ),
    ],
)
async def foxtrot(ctx, date):
    await get_comic(ctx, "foxtrot", date)


@bot.slash_command(
    name="nancyclassic",
    description=f"pull up a Nancy Classics strip",
    options=[
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="date",
            description="[yyyy-mm-dd] pull a specific date (random if omitted)",
            required=False,
        ),
    ],
)
async def nancyclassic(ctx, date):
    await get_comic(ctx, "nancy-classics", date)


@bot.slash_command(
    name="nancy",
    description=f"pull up a Nancy strip",
    options=[
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="date",
            description="[yyyy-mm-dd] pull a specific date (random if omitted)",
            required=False,
        ),
    ],
)
async def nancy(ctx, date):
    await get_comic(ctx, "nancy", date)


@bot.slash_command(
    name="garfield",
    description=f"pull up a Garfield strip",
    options=[
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="date",
            description="[yyyy-mm-dd] pull a specific date (random if omitted)",
            required=False,
        ),
    ],
)
async def garfield(ctx, date):
    await get_comic(ctx, "garfield", date)


@bot.slash_command(
    name="nancyartist",
    description=f"pull up a Nancy strip by a specified artist",
    options=[
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="artist",
            description="artist to pull (probably not 100% accurate)",
            required=True,
            choices=["bushmiller", "gilchrist", "jaimes", "cash"],
        ),
    ],
)
async def nancyartist(ctx, artist):
    daterange = {
        "bushmiller": (nancy_start, "1995-09-02"),
        "gilchrist": ("1995-09-04", "2018-02-18"),
        "jaimes": ("2018-04-09", "2025-12-31"),
        "cash": ("2026-01-01", datetime.datetime.now().strftime("%Y-%m-%d")),
    }[artist]
    await get_comic(ctx, "nancy", None, daterange)


@bot.slash_command(
    name="comicsearch",
    description="search any comic",
    options=[
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="comic",
            description="the comic to search for",
            required=True,
            autocomplete=discord.utils.basic_autocomplete(all_comics),
        ),
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="date",
            description="[yyyy-mm-dd] pull a specific date (random if omitted)",
            required=False,
        ),
    ],
)
async def comicsearch(ctx, endpoint, date):
    await get_comic(ctx, endpoint, date)


@bot.slash_command(
    name="randomcomic",
    description="pull a random strip of a random comic",
)
async def randomcomic(ctx):
    await get_comic(ctx, choice(all_comics), None)


@bot.slash_command(
    name="listall",
    description="list all available comics",
    options=[
        discord.Option(
            input_type=discord.SlashCommandOptionType.string,
            name="startswith",
            description="show only comics that start with this",
            required=False,
        )
    ],
)
async def listall(ctx, letter):
    with open("allcomics.txt", "w") as f:
        f.write(
            "\n".join(
                all_comics
                if letter is None
                else filter(lambda c: c.startswith(letter), all_comics)
            )
        )
    with open("allcomics.txt", "r") as f:
        await ctx.respond(
            file=discord.File(
                f,
                filename="allcomics.txt" if letter is None else f"comics-{letter}.txt",
            )
        )


@bot.listen()
async def on_connect():
    print("Oona Goosepimple online.")


bot.run(DISCORD_KEY)
