#!/usr/bin/env python3
"""Builds the hand-written SEO pages: /install/, /guides/ and its guides, and each app's /faq/.
Edit the content here and run:  python3 tools/build-pages.py
The Luna Atlas category pages and sitemap come from tools/build-luna-pages.py (run on every deploy)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from site_template import page, write, article_ld, faq_ld, faq_html, esc, SITE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = ("Home", "/")
REPO = "https://ohmybahgosh.dev/repo"

def head(eyebrow, h1, lead, accent="#33e1ff"):
    return f"""<section class="doc-hero" style="--accent:{accent}">
  <div class="eyebrow">{eyebrow}</div>
  <h1 class="h2" style="margin-top:12px">{h1}</h1>
  <p class="lead">{lead}</p>
</section>"""

def doc(inner, accent="#33e1ff"):
    return f'<article class="doc" style="--accent:{accent}">\n{inner}\n</article>'

def code(s):
    lines = "\n".join(f'<span class="pr">$ </span>{esc(l)}' if not l.startswith("#") else f'<span class="c-mu">{esc(l)}</span>' for l in s.strip().split("\n"))
    return f'<div class="code"><pre>{lines}</pre></div>'

def steps(items):
    return '<div class="steps">' + "".join(f'<div class="step"><div><h3>{t}</h3><p>{p}</p></div></div>' for t, p in items) + "</div>"

def table(headers, rows):
    th = "".join(f"<th>{h}</th>" for h in headers)
    tb = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tblw"><table class="tbl"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>'

def related(links):
    cards = "".join(f'<a class="card gcard" href="{h}"><b>{t}</b><span>{d}</span></a>' for h, t, d in links)
    return f'<h2>Related</h2><div class="gcards">{cards}</div>'

def callout(html, accent=None):
    st = f' style="--accent:{accent}"' if accent else ""
    return f'<div class="callout"{st}>{html}</div>'

PAGES = []
def add(path, **kw): PAGES.append((path, kw))

# =====================================================================================  install hub
INSTALL_FAQ = [
    ("Do I need a rooted TV?",
     "For LG-USB-2-ETH0, Entware, SSH Doctor, FW Block and USB Audio, yes: they change things only root can.  TiviBro also runs in LG's Developer Mode without root, and Luna Atlas's catalog is a web page anyone can browse.  Running <code>luna-send</code> commands needs root or Developer Mode."),
    ("Can my TV still be rooted?",
     "It depends on the exact firmware, not just the model.  Check it at <a href=\"https://cani.rootmy.tv/\" target=\"_blank\" rel=\"noopener\">cani.rootmy.tv</a>.  As of November 2026, webOS 26 firmware released after October 10, 2026 can't be rooted, and a TV on patched firmware can't be rooted again, so keep firmware updates off on a rooted TV."),
    ("What is the Homebrew Channel?",
     "The open-source app store for rooted LG TVs, from the webosbrew project.  The rooting tools install it, it runs apps as root, and it can add repositories like <code>ohmybahgosh.dev/repo</code> so apps show up and update from the TV."),
    ("Will these apps void anything or change system files?",
     "None of them writes to the TV's system partitions.  They keep their files in the Homebrew Channel's folders or on app storage, and each one has a clean uninstall.  Rooting itself is your choice and your risk, as with any homebrew."),
    ("How do updates work?",
     "Once the repository is added, new versions show up in the Homebrew Channel as an update for each app.  The site rebuilds the repository from each project's GitHub releases, so an update is usually listed within minutes of a release."),
]
add("/install/",
    title="Install guide: root, Homebrew Channel and app compatibility",
    desc="How to get the ohmybahgosh.dev apps on an LG TV: check if it can be rooted, set up the Homebrew Channel, add the repo, and see which app works on which TV.",
    trail=[HOME, ("Install", "/install/")],
    og_image="/assets/og/home.png",
    ld=[article_ld("/install/", "Install guide: root, Homebrew Channel and app compatibility",
                   "Rooting status, the Homebrew Channel, adding the ohmybahgosh.dev repository and app compatibility for LG webOS TVs.",
                   keywords=["root LG TV", "webOS Homebrew Channel", "Homebrew Channel repository", "LG webOS compatibility"]),
        faq_ld(INSTALL_FAQ)],
    body=head("$ ./install --help", "Install guide.", "Everything you need to get the apps onto an LG TV: whether yours can be rooted, the Homebrew Channel, the repository, and which app works on which TV.") + doc(f"""
<nav class="toc" aria-label="On this page"><a href="#root">1. Root</a><a href="#hbc">2. Homebrew Channel</a><a href="#repo">3. Add the repo</a><a href="#compat">4. Compatibility</a><a href="#no-root">No root?</a><a href="#faq">FAQ</a></nav>

<h2 id="root">1. Check whether your TV can be rooted</h2>
<p>Five of the six TV apps need root, because they change things a normal app can't: which network port the TV uses, Linux packages on its storage, its SSH server, its firmware updates and its sound outputs.  Whether a TV can be rooted depends on its exact firmware version, so look it up first at <a href="https://cani.rootmy.tv/" target="_blank" rel="noopener">cani.rootmy.tv</a>.</p>
{callout("<b>webOS 26 and current firmware.</b>  LG has been patching the holes rooting tools use.  Per the <a href=\"https://tv.slada.sk/guides/rooting-guide\" target=\"_blank\" rel=\"noopener\">EPK archive's rooting guide</a>, webOS 26 firmware released after October 10, 2026 can't be rooted, and once a TV is on patched firmware it can't be rooted again.  On a rooted TV, keep updates off: the Homebrew Channel's <b>Block system updates</b>, plus <a href=\"/fw-block/\">FW Block</a> or LG-USB-2-ETH0's <a href=\"/lg-usb-2-eth0/#updates\">Block updates harder</a> for what that misses.", "#ff3ea5")}
<p>The common rooting tools are <a href="https://rootmy.tv" target="_blank" rel="noopener">RootMyTV</a>, <a href="https://github.com/throwaway96/faultmanager-autoroot" target="_blank" rel="noopener">faultmanager-autoroot</a> (webOS 4.0 to 4.5 and others), <a href="https://github.com/throwaway96/slopbro" target="_blank" rel="noopener">SlopBro</a> (webOS 4 to 26; on webOS 25 and 26, only firmware from before about October 10, 2026), crashd and DejaVuln.  The <a href="https://www.webosbrew.org/pages/rooting/" target="_blank" rel="noopener">webosbrew rooting page</a> lists which one fits which firmware.</p>

<h2 id="hbc">2. The Homebrew Channel</h2>
<p>Every rooting tool above installs the <a href="https://github.com/webosbrew/webos-homebrew-channel" target="_blank" rel="noopener">webOS Homebrew Channel</a>, the open-source app store for rooted LG TVs.  It runs apps as root, turns SSH and telnet on, blocks system updates, and installs apps from repositories.  If it's on your home screen, you're ready for step 3.</p>

<h2 id="repo">3. Add the ohmybahgosh.dev repository</h2>
<p>One repository gives you all six TV apps, and each new release shows up as an update.</p>
<div class="code"><pre>{REPO}</pre></div>
{steps([("Open the Homebrew Channel's settings", "Open the Homebrew Channel and select the gear icon at the top right."),
        ("Add the repository", "Scroll to <b class=\"c-wh\">Repositories</b>, choose <b class=\"c-wh\">Add repository</b>, enter <code>https://ohmybahgosh.dev/repo</code> and confirm."),
        ("Install the apps", "Go back to the app list.  TiviBro, LG-USB-2-ETH0, Entware, SSH Doctor, FW Block and USB Audio are there: install the ones you want.")])}
<p>More detail, and how to remove a repository, in <a href="/guides/homebrew-channel-repository/">How to add a repository to the Homebrew Channel</a>.</p>

<h2 id="compat">4. Which app works on which TV</h2>
{table(["app", "needs", "webOS", "notes"], [
    ['<a href="/tivibro/">TiviBro</a>', "Developer Mode or root", "4 and newer", "Tested from a 2019 webOS 4 OLED to webOS 25.  Also in its own repo, <code>tivibro.app/repo</code>."],
    ['<a href="/lg-usb-2-eth0/">LG-USB-2-ETH0</a>', "root + Homebrew Channel", "every rooted webOS", "Reports from webOS 3.5 to 26.  Whether an adapter works depends on its chip and your kernel's drivers."],
    ['<a href="/webos-entware-installer/">Entware</a>', "root + Homebrew Channel", "23 to 25 tested, 4 and up", "64-bit (aarch64) and 32-bit (armv7) kernels.  About 50 MB free."],
    ['<a href="/ssh-doctor/">SSH Doctor</a>', "root + Homebrew Channel", "every rooted webOS", "Runs through the Homebrew Channel, so it works when SSH doesn't."],
    ['<a href="/fw-block/">FW Block</a>', "root + Homebrew Channel", "4 to 26", "Run on a 2022 C2 with webOS 25.  The update path is the same in every firmware checked, 2018 to webOS 26."],
    ['<a href="/usb-audio/">USB Audio</a>', "root + Homebrew Channel", "22 to 26", "Run on a 2022 C2 with webOS 25.  The output is in every firmware checked from webOS 22 on, and in none before.  webOS 26 moved the switch to systemprofile: supported since 1.0.4, and reported working on a 2026 B6."],
    ['<a href="/luna-atlas/">Luna Atlas</a>', "nothing to browse", "any", "The catalog is a web page.  Running commands needs root or Developer Mode."],
])}

<h2 id="no-root">No root?</h2>
<p>LG's own <a href="https://webostv.developer.lge.com/develop/getting-started/developer-mode-app" target="_blank" rel="noopener">Developer Mode</a> can install apps on any webOS TV, without root.  TiviBro works that way: its <a href="https://tivibro.app" target="_blank" rel="noopener">install guide on tivibro.app</a> covers it.  Developer Mode sessions expire and need renewing, and the tools that change the system still need root.</p>

<h2 id="faq">FAQ</h2>
{faq_html(INSTALL_FAQ)}

{related([("/guides/", "All guides", "How-tos for rooted LG TVs"),
          ("/guides/ssh-into-lg-tv/", "SSH into a rooted LG TV", "Log in, add a key, fix common errors"),
          ("/guides/lg-tv-ethernet-100mbps/", "LG TV Ethernet stuck at 100 Mbps", "Why, and how to go faster")])}
"""))

# =====================================================================================  guides
GUIDES = []
def guide(slug, title, desc, card, h1, lead, body, faq=None, accent="#33e1ff", about=None, og="/assets/og/home.png", keywords=None):
    path = f"/guides/{slug}/"
    GUIDES.append((path, card[0], card[1]))
    ld = [article_ld(path, title, desc, about, image=og, keywords=keywords)]
    if faq: ld.append(faq_ld(faq))
    full = head("$ cat guides/" + slug + ".md", h1, lead, accent) + doc(body + (f'<h2 id="faq">FAQ</h2>\n{faq_html(faq)}' if faq else ""), accent)
    add(path, title=title, desc=desc, trail=[HOME, ("Guides", "/guides/"), (card[0], path)], ld=ld, body=full, og_image=og)

# --- 1. 100 Mbps
ETH_FAQ = [
    ("Is the LG TV Ethernet port really only 100 Mbit/s?",
     "On LG's TVs, yes: the built-in port is Fast Ethernet, 100 Mbit/s, which works out to about 95 Mbit/s of real traffic.  A faster router, switch or cable won't change that.  The TV's settings may still say the link is connected at 100."),
    ("Will a gigabit or 2.5G USB adapter give me gigabit?",
     "No.  Most LG TVs only have USB 2.0 ports, which top out around 300 Mbit/s in practice.  That's still about three times the built-in port.  On a TV with a USB 3.0 port (usually the blue one), use that for more."),
    ("Can I just plug in a USB Ethernet adapter without root?",
     "The TV may see it, but webOS calls it <code>eth1</code>.  The settings then show no wired connection, and some streaming apps, like Paramount+, refuse to play over it.  Making the adapter the TV's <code>eth0</code> needs root, which is what LG-USB-2-ETH0 does."),
    ("Is Wi-Fi faster than the wired port?",
     "Often, on a good Wi-Fi 5 or Wi-Fi 6 connection close to the router.  It's less steady than a cable, though, and that's what causes buffering on high-bitrate streams.  Test both with the same file or speed test."),
    ("Why does Plex or Jellyfin buffer on my LG TV over Ethernet?",
     "Often it's the 100 Mbit/s port: a 4K remux can peak above what it carries, even when the file plays fine elsewhere.  Check the file's bitrate against 95 Mbit/s.  Wi-Fi with a strong signal, or a USB adapter as <code>eth0</code> on a rooted TV, gives it room."),
    ("What needs more than 100 Mbit/s?",
     "4K Blu-ray remuxes from Plex, Jellyfin or a local server, which can peak well above 100 Mbit/s, and game streaming like Moonlight at high bitrates.  Regular streaming apps use far less."),
]
guide("lg-tv-ethernet-100mbps",
      title="LG TV Ethernet port speed: why it's 100 Mbps, how to go faster",
      keywords=["lg tv ethernet port speed", "lg tv only 100mbps", "lg tv ethernet speed slow", "lg tv ethernet vs wifi", "lg tv gigabit ethernet usb"],
      desc="LG TVs' built-in Ethernet port tops out at 100 Mbit/s.  Why it happens, what Wi-Fi and USB adapters can do, and how rooted TVs get about 300 Mbit/s wired.",
      card=("LG TV Ethernet stuck at 100 Mbps", "Why the wired port is slow, and how to get about three times faster"),
      h1="LG TV Ethernet stuck at 100 Mbps?",
      lead="It isn't your cable or your router.  LG builds its TVs' wired port as 100 Mbit/s Ethernet.  Here's what that means, and the ways around it.",
      accent="#3ddc97", og="/assets/og/lg-usb-2-eth0.png",
      about={"@type": "Thing", "name": "LG webOS TV Ethernet speed"},
      faq=ETH_FAQ, body=f"""
{callout("<b>Short answer.</b>  The built-in port is 100 Mbit/s, about 95 in practice.  On a rooted TV, a USB Ethernet adapter made into the TV's <code>eth0</code> with <a href=\"/lg-usb-2-eth0/\">LG-USB-2-ETH0</a> gets about 250 to 330 Mbit/s over USB 2.0, and settings and streaming apps treat it as the real wired connection.", "#3ddc97")}

<h2>Why it's 100 Mbit/s</h2>
<p>LG's TVs use a Fast Ethernet controller for the wired port: 100 Mbit/s, with real throughput around 95.  It's a hardware limit, so a gigabit switch, a new Cat6 cable or a faster internet plan won't move it.  For most streaming apps that's plenty.  It isn't for high-bitrate local files: 4K Blu-ray remuxes over Plex or Jellyfin, and game streaming with Moonlight, can stutter or buffer.</p>

<h2>Every model, the C2, C4 and G4 included</h2>
<p>This isn't one model's quirk.  Measured on TVs from a 2020 UN7300 to a 2024 G4 and a 2026 G6, the built-in port lands at about 95 Mbit/s.  Look up your model's Ethernet port speed and you'll find the same answer: 100 Mbit/s.</p>

<h2>Your options</h2>
<h3>1. Wi-Fi</h3>
<p><b class="c-wh">Ethernet vs Wi-Fi on an LG TV:</b> on a strong Wi-Fi 5 or Wi-Fi 6 signal, the TV's Wi-Fi can beat the wired port on paper.  It's also less steady, and steadiness is what high-bitrate playback needs.  Worth a test, especially with the router in the same room.</p>
<h3>2. A USB Ethernet adapter, on a stock TV</h3>
<p>Plug one in and the TV may detect it, but webOS names it <code>eth1</code>.  The TV's settings then show "Not Connected", and some apps, like Paramount+, refuse to play over it.  Without root there's no way to change that.</p>
<h3>3. A USB Ethernet adapter as eth0, on a rooted TV</h3>
<p><a href="/lg-usb-2-eth0/">LG-USB-2-ETH0</a> makes the adapter the TV's <code>eth0</code>, the name webOS and its apps expect, and parks the built-in port as <code>eth2</code>.  Settings show the wired connection and apps play over the faster link.  It runs at every boot, follows the adapter being plugged and unplugged, can keep Wi-Fi as a backup, and undoes cleanly.  Where your kernel's driver for the adapter is missing or slow, it can find, check and load one built for your exact kernel.</p>

<h2>Real speeds</h2>
<p>Measured on real TVs, mostly over USB 2.0 ports:</p>
{table(["setup", "speed"], [
    ["Built-in port, any model", "about 95 Mbit/s"],
    ["RTL8153 adapter, generic <code>cdc_ncm</code> driver (2024 C4)", "200 to 255 Mbit/s, with drops"],
    ["Same adapter with a Realtek <code>r8152</code> driver", "290 to 330 Mbit/s"],
    ["RTL8156 on a 2022 C2, webOS 25", "272 down, 287 up"],
    ["RTL8153 on a 2024 G4, webOS 24", "293 down, 285 up"],
    ["ASIX AX88179 on a 2020 UN7300, webOS 5", "228 down, 325 up"],
    ["RTL8153 on a 2026 G6, webOS 26", "247 down, 312 up"],
])}
<p>USB 2.0 is the ceiling, at around 300 Mbit/s.  Still about three times the built-in port, and plenty for 4K remuxes.  Sources and more results are on the <a href="/lg-usb-2-eth0/">LG-USB-2-ETH0 page</a>.</p>

<h2>What you need</h2>
<ul>
<li>A rooted LG TV with the Homebrew Channel: see the <a href="/install/">install guide</a>.</li>
<li>A USB Ethernet adapter with a chip your TV has a driver for: see <a href="/guides/usb-ethernet-adapter-lg-tv/">which adapter to buy</a>.</li>
<li>Wi-Fi connected while you set it up, as a way back in while the ports switch over.</li>
</ul>
<p>Then add <code>https://ohmybahgosh.dev/repo</code> to the Homebrew Channel, install LG-USB-2-ETH0 and choose <b class="c-wh">Run at every boot</b>.</p>

<h2>Check the link isn't 100 Mbit/s too</h2>
<p>If the adapter also shows 100 Mbit/s, it's usually the cable: flat and older cables often carry only two of their four wire pairs.  Try a Cat5e or better cable, or another port on the router or switch.  LG-USB-2-ETH0's status screen flags a 100 Mbit/s link.</p>
{related([("/guides/usb-ethernet-adapter-lg-tv/", "Best USB Ethernet adapters for LG TVs", "Chips that work, and ones to skip"),
          ("/lg-usb-2-eth0/", "LG-USB-2-ETH0", "The app and script"),
          ("/lg-usb-2-eth0/faq/", "LG-USB-2-ETH0 FAQ", "Updates, Wi-Fi, wake-on-LAN and more")])}
""")

# --- 2. adapters
ADP_FAQ = [
    ("Does the brand matter?",
     "Less than the chip.  The TV needs a driver for the adapter's chip, and that depends on its kernel.  Realtek RTL8153 or RTL8156 and ASIX AX88179 are the safe picks."),
    ("Should I buy a 2.5G adapter?",
     "Only if your TV has a USB 3.0 port.  On a USB 2.0 port, which many LG TVs have, a gigabit adapter does about as well for less.  Both land around 300 Mbit/s."),
    ("How do I know which chip an adapter has?",
     "Check the maker's datasheet or reviews, since many listings don't say.  On the TV, <code>lsusb</code> shows the ID: <code>0bda:8153</code> is Realtek RTL8153, <code>0bda:8156</code> is RTL8156, and <code>0b95:1790</code> is ASIX AX88179."),
    ("Which adapter for an LG C2, C4 or G4?",
     "All three have a Realtek or ASIX driver to use.  Tested: an RTL8156 2.5G adapter on a C2, a TP-Link UE306 (AX88179) on a C4, and RTL8153 and AX88179 adapters on G4s.  Their ports run at USB 2.0 speed, so a gigabit adapter does as well as a 2.5G one."),
    ("My adapter isn't detected.  Now what?",
     "The kernel probably has no driver for its chip.  LG-USB-2-ETH0's <code>status</code> lists adapters the kernel sees without a driver, <code>get-driver</code> offers a driver built for your kernel when one is known, and <code>test-driver</code> one waiting for testers."),
]
guide("usb-ethernet-adapter-lg-tv",
      title="USB Ethernet adapter for LG TV: what works (C2, C4, G4 and more)",
      keywords=["usb ethernet adapter lg tv", "lg tv usb ethernet adapter not working", "lg c2 usb ethernet adapter", "lg c4 usb ethernet adapter", "lg g4 usb ethernet adapter"],
      desc="Which USB Ethernet adapters work on LG webOS TVs: the chips with drivers (Realtek RTL8153, RTL8156, ASIX AX88179), ones to skip, and tested models.",
      card=("Best USB Ethernet adapters for LG TVs", "The chips with drivers, the ones to skip, and tested models"),
      h1="Which USB Ethernet adapter for an LG TV?",
      lead="Buy by chip, not by brand.  An adapter only works if the TV's kernel has a driver for its chip, and LG's kernels vary by model and firmware.",
      accent="#3ddc97", og="/assets/og/lg-usb-2-eth0.png", faq=ADP_FAQ, body=f"""
{callout("<b>Short answer.</b>  Buy by chip: a gigabit adapter with a <b>Realtek RTL8153</b> or <b>ASIX AX88179</b> chip.  A <b>Realtek RTL8156</b> 2.5G adapter is fine too, but on a USB 2.0 port it's no faster.  Plugged in, webOS treats it as a second connection, not the wired one: on a rooted TV, <a href=\"/lg-usb-2-eth0/\">LG-USB-2-ETH0</a> makes it the TV's real <code>eth0</code>, and fetches a driver if your kernel lacks one.", "#3ddc97")}

<h2>The chips</h2>
{table(["chip", "on LG TVs"], [
    ["<b>Realtek RTL8153</b> (gigabit), <code>0bda:8153</code>", "The most common.  Many kernels have Realtek's <code>r8152</code> built in.  Newer ones may only have the slower generic <code>cdc_ncm</code> driver, and a few none at all, where a driver built for that kernel can be loaded."],
    ["<b>Realtek RTL8156</b> (2.5G), <code>0bda:8156</code>", "Works on <code>cdc_ncm</code> out of the box, and faster with Realtek's newer <code>r8152_oot</code> driver where one is built for your kernel."],
    ["<b>ASIX AX88179</b> (gigabit), <code>0b95:1790</code>", "Works out of the box on many TVs with the kernel's own <code>ax88179_178a</code> driver.  Where it's missing, there's often one to get or test."],
    ["ASIX AX88179A, AX88772D", "Skip for now: newer chips older TV kernels may not handle, and untested on a TV."],
    ["Aquantia AQC111/112, Davicom DM9601, Microchip LAN78xx", "No LG kernel includes these drivers.  Builds are waiting for testers, but a Realtek or ASIX adapter is the safer buy."],
])}

<h2>Tested on real TVs</h2>
{table(["adapter", "chip", "TV", "result"], [
    ["UGREEN USB-C to 2.5G", "RTL8156BG", "2022 C2, webOS 25", "272 down, 287 up with <code>r8152_oot</code>"],
    ["TP-Link UE306", "AX88179", "2020 UN7300, webOS 5", "228 down, 325 up with a driver from <code>get-driver</code>"],
    ["TP-Link UE306", "AX88179", "2024 C4", "about 300, out of the box"],
    ["RTL8153 adapter", "RTL8153", "2024 G4, webOS 24", "293 down, 285 up"],
    ["Cable Matters USB Ethernet", "RTL8153", "2020 UN7300, webOS 5", "184 down, 229 up with a driver from <code>get-driver</code>"],
    ["ASIX AX88179 adapter", "AX88179", "2024 G4, webOS 25", "292 down, 51 up"],
    ["RTL8153 adapter", "RTL8153", "2026 G6, webOS 26", "247 down, 312 up"],
])}
<p>More models that use the same chips, with plain links and no affiliate codes, are in the <a href="https://github.com/ohmybahgosh/LG-USB-2-ETH0#choosing-an-adapter" target="_blank" rel="noopener">LG-USB-2-ETH0 README</a>.  Sellers sometimes change parts without changing the listing, so check the chip before you buy.</p>

<h2 id="not-working">USB Ethernet adapter not working on an LG TV?</h2>
<p>Three causes cover almost every case:</p>
<ul>
<li><b class="c-wh">It's working, but as eth1.</b>  The adapter has a link and an address, yet settings say "Not Connected" and some apps won't play.  webOS only treats <code>eth0</code> as the wired connection.  On a rooted TV, <a href="/lg-usb-2-eth0/">LG-USB-2-ETH0</a> fixes the name.</li>
<li><b class="c-wh">No driver for its chip.</b>  The adapter isn't detected at all, because the kernel on your model and firmware has no driver for that chip.  LG-USB-2-ETH0's <code>status</code> shows adapters the kernel sees without a driver, and <code>get-driver</code> offers one built for your kernel when one exists.</li>
<li><b class="c-wh">The slow generic driver.</b>  A Realtek adapter on <code>cdc_ncm</code> works but drops and tops out lower.  Realtek mode moves it to the TV's own <code>r8152</code> where the kernel has one.</li>
</ul>

<h2>USB 2.0 vs USB 3.0</h2>
<p>Many LG TVs, the C2 included, only have USB 2.0 ports.  There every adapter tops out around 300 Mbit/s, about three times the built-in port.  If your TV has a USB 3.0 port (usually the blue one), plug into that.  A USB-C adapter needs a USB-C to USB-A converter on most LG TVs, and those are usually USB 2.0.</p>

<h2>Check before you buy</h2>
<p>On a rooted TV, LG-USB-2-ETH0's <code>status</code> lists which USB network drivers your kernel has.  Its <a href="https://github.com/ohmybahgosh/LG-USB-2-ETH0/blob/main/docs/firmware-audit.md" target="_blank" rel="noopener">firmware audit</a> lists them model by model, read straight from LG's firmware.</p>
{related([("/guides/lg-tv-ethernet-100mbps/", "LG TV Ethernet stuck at 100 Mbps", "Why, and how to go faster"),
          ("/lg-usb-2-eth0/", "LG-USB-2-ETH0", "Make the adapter the TV's eth0"),
          ("/install/", "Install guide", "Root, Homebrew Channel, repo")])}
""")

# --- 3. SSH
SSH_FAQ = [
    ("What's the default SSH login for a rooted LG TV?",
     "User <code>root</code>, port 22, password <code>alpine</code>, once SSH is turned on in the Homebrew Channel.  Adding your first key turns the <code>alpine</code> password off at the next boot."),
    ("Why does SSH say Connection refused?",
     "The SSH server isn't running or listening on that port.  Turn on SSH in the Homebrew Channel's settings and restart the TV, or use SSH Doctor's <b>Turn SSH on now</b>, which starts it without a restart."),
    ("I added a key and now the password doesn't work.",
     "That's by design: the first key in <code>authorized_keys</code> turns <code>alpine</code> off at the next boot.  If the key itself doesn't work, often because of Windows line endings or a key pasted on several lines, SSH Doctor's <b>Fix my keys file</b> or <b>Go back to password login</b> gets you back in."),
    ("Is Developer Mode SSH the same thing?",
     "No.  Developer Mode runs its own SSH on port 9922, for LG's developer tools, with a key and passphrase from the Developer Mode app.  The Homebrew Channel's SSH is root on port 22."),
    ("How do I copy files to the TV?",
     "Over SFTP.  WinSCP, FileZilla and Cyberduck work with the Homebrew Channel's <code>sftp-server</code>, using the same login as SSH."),
]
guide("ssh-into-lg-tv",
      title="LG TV SSH: default password, setup and common errors",
      keywords=["lg tv ssh password", "webos ssh default password", "webos ssh connection refused", "lg tv developer mode ssh", "ssh into lg webos tv"],
      desc="Turn on SSH on a rooted LG TV, log in as root, add a key, copy files over SFTP, and fix Connection refused, Permission denied and host key errors.",
      card=("SSH into a rooted LG TV", "Log in, add a key, copy files, and fix the common errors"),
      h1="SSH into a rooted LG TV.",
      lead="How to turn SSH on, log in as root, switch to a key, copy files, and get back in when it breaks.",
      accent="#2dd4bf", og="/assets/og/ssh-doctor.png", faq=SSH_FAQ, body=f"""
{callout("<b>Short answer.</b>  On a rooted TV, turn on <b>SSH Server</b> in the Homebrew Channel, then log in as <code>root</code> with the password <code>alpine</code>.  When it won't let you in, <a href=\"/ssh-doctor/\">SSH Doctor</a> fixes it from the TV with just the remote: keys, password, port and host key errors.", "#2dd4bf")}

<h2>1. Turn SSH on</h2>
<p>You need a rooted TV with the <a href="/install/">Homebrew Channel</a>.  Open it, select the gear icon, turn on <b class="c-wh">SSH Server</b>, and restart the TV.  While you're there, keeping <b class="c-wh">Telnet</b> on too gives you a way back in if SSH ever breaks.</p>

<h2>2. Log in</h2>
<p>Find the TV's IP address in its network settings, then from a computer on the same network:</p>
{code("ssh root@192.168.1.50")}
<p><b class="c-wh">The webOS SSH default password:</b> user <code>root</code>, port 22, password <code>alpine</code>.  On Windows, the built-in <code>ssh</code> in PowerShell or Windows Terminal works the same, or use PuTTY.</p>

<h2>3. Switch to a key</h2>
<p>Keys go in <code>/home/root/.ssh/authorized_keys</code>, one per line.  The first key you add turns password login off at the next boot, so check the key works before you restart.  The common ways this goes wrong: Windows line endings in the file, a key wrapped across lines, a private key pasted instead of the <code>.pub</code> half, or the wrong owner or permissions.</p>
<p><a href="/ssh-doctor/">SSH Doctor</a> skips all of that: on the TV, choose <b class="c-wh">Set up a key</b>, scan the QR code or open the address on your computer or phone, enter the short pairing code, and upload a key or let the browser make one.  It also gives you a ready-made <code>~/.ssh/config</code> entry, so <code>ssh lgtv</code> just works.</p>

<h2 id="devmode">Developer Mode SSH is different</h2>
<p>LG's Developer Mode runs its own SSH server on port 9922, as user <code>prisoner</code>, with a key and passphrase the Developer Mode app gives you.  It's meant for LG's developer tools (<code>ares</code> and webOS Dev Manager), it isn't root, and it can't change the system.  Everything else on this page is the Homebrew Channel's root SSH on a rooted TV.</p>

<h2>4. Copy files</h2>
<p>SFTP uses the same login.  WinSCP, FileZilla and Cyberduck work with the Homebrew Channel's <code>sftp-server</code>, or from a terminal:</p>
{code("scp movie.mkv root@192.168.1.50:/media/internal/")}

<h2>When it breaks</h2>
{table(["error", "what it usually means"], [
    ["<code>Connection refused</code>", "SSH is off, didn't start, or something else took port 22."],
    ["<code>Permission denied (publickey)</code>", "A key was added, so <code>alpine</code> is off, and the key doesn't match or the keys file is broken."],
    ["<code>No supported authentication methods available</code> (PuTTY)", "The same, seen from PuTTY."],
    ["<code>REMOTE HOST IDENTIFICATION HAS CHANGED</code>", "The TV's host key changed, usually after a reset.  Check its fingerprint, then remove the old line from <code>known_hosts</code>."],
    ["<code>no matching host key type found</code>", "A newer SSH client refusing the TV's older key type."],
])}
<p>None of these needs a factory reset.  <a href="/ssh-doctor/">SSH Doctor</a> runs through the Homebrew Channel rather than over SSH, so it works even when SSH is completely broken: it shows which of these it is, in plain words, and fixes it with one button, with a backup and an undo.</p>
{related([("/ssh-doctor/", "SSH Doctor", "Check and fix SSH from the TV"),
          ("/ssh-doctor/faq/", "SSH Doctor FAQ", "Passwords, ports, keys only"),
          ("/webos-entware-installer/", "Entware", "A bash shell and Linux packages")])}
""")

# --- 4. repo
REPO_FAQ = [
    ("What is a Homebrew Channel repository?",
     "A web address that serves a list of apps with their versions and download links.  The Homebrew Channel reads it, shows those apps in its list, and offers updates when the list changes."),
    ("Is it safe to add a repository?",
     "Apps from it run as root, so only add ones you trust.  Every app in <code>ohmybahgosh.dev/repo</code> is open source, built from its GitHub releases, and checked by SHA-256 when it downloads."),
    ("Which apps does ohmybahgosh.dev/repo add?",
     "TiviBro, LG-USB-2-ETH0, Entware, SSH Doctor, FW Block and USB Audio."),
    ("How do I remove a repository?",
     "In the Homebrew Channel's settings, under Repositories, select it and remove it.  Apps you already installed stay installed."),
]
guide("homebrew-channel-repository",
      title="Homebrew Channel on LG TV: install it and add a repository",
      keywords=["homebrew channel lg tv", "install homebrew channel lg tv", "homebrew channel lg repository", "webos homebrew ipk"],
      desc="Add a repository to the webOS Homebrew Channel on a rooted LG TV, step by step, plus what a repository is, how updates work and how to remove one.",
      card=("Add a Homebrew Channel repository", "Step by step, with updates and removal"),
      h1="Add a repository to the Homebrew Channel.",
      lead="Repositories are how apps that aren't in the default list get onto a rooted LG TV, and how they update from the TV.",
      faq=REPO_FAQ, body=f"""
{callout("<b>Short answer.</b>  Open the Homebrew Channel, select the gear icon, add the repository's address, and its apps show up in the list.  For TiviBro, LG-USB-2-ETH0, Entware, SSH Doctor, FW Block and USB Audio, the address is <code>https://ohmybahgosh.dev/repo</code>.", "#33e1ff")}

<h2 id="install-hbc">Installing the Homebrew Channel</h2>
<p>The Homebrew Channel isn't in LG's store.  The rooting tool installs it: <a href="https://rootmy.tv" target="_blank" rel="noopener">RootMyTV</a>, faultmanager-autoroot, <a href="https://github.com/throwaway96/slopbro" target="_blank" rel="noopener">SlopBro</a>, crashd or DejaVuln, depending on your firmware.  Check yours at <a href="https://cani.rootmy.tv/" target="_blank" rel="noopener">cani.rootmy.tv</a>, and see <a href="/guides/root-lg-tv-2026/">rooting an LG TV in 2026</a>.</p>

<h2>Add a repository: steps</h2>
{steps([("Open the settings", "Open the Homebrew Channel on the TV and select the gear icon at the top right."),
        ("Add the repository", "Scroll to <b class=\"c-wh\">Repositories</b> and choose <b class=\"c-wh\">Add repository</b>.  Type the address, for example <code>https://ohmybahgosh.dev/repo</code>, and confirm."),
        ("Find the apps", "Go back to the app list.  The repository's apps are listed with the rest: open one and choose <b class=\"c-wh\">Install</b>."),
        ("Updates", "New versions show up as an update on the app's page in the Homebrew Channel.")])}

<h2>Repositories worth adding</h2>
{table(["address", "what's in it"], [
    ["<code>https://ohmybahgosh.dev/repo</code>", "TiviBro, LG-USB-2-ETH0, Entware, SSH Doctor, FW Block and USB Audio"],
    ["<code>https://tivibro.app/repo</code>", "TiviBro on its own"],
    ["<code>https://tivibro.app/testing</code>", "Every TiviBro test build as soon as it's out"],
])}

<h2>Typing it with the remote</h2>
<p>The on-screen keyboard is slow, so type carefully: <code>https://</code> included, no trailing spaces.  If the app list doesn't change, check the TV is online and the address has no typos, then reopen the Homebrew Channel.</p>

<h2>Prefer the command line?</h2>
<p>Every app here can also be installed over SSH: see each app's page.  TiviBro, for example, installs with one line on a rooted TV:</p>
{code("curl -fsSL https://tivibro.app/install | sh")}
{related([("/install/", "Install guide", "Root, Homebrew Channel and compatibility"),
          ("/guides/ssh-into-lg-tv/", "SSH into a rooted LG TV", "For installs from the command line"),
          ("/#homebrew", "The repository", "What's in ohmybahgosh.dev/repo")])}
""")

# --- 5. IPTV
IPTV_FAQ = [
    ("Is TiviMate available on LG TVs?",
     "No.  TiviMate is an Android app, for Android TV and Fire TV.  LG TVs run webOS, so it doesn't install there."),
    ("What is TiviBro?",
     "A free, open-source IPTV player for LG webOS TVs, built in the style of TiviMate: the guide is the home screen.  It plays your own Xtream Codes, M3U or Stalker portal subscription, or your Tvheadend server.  It doesn't come with channels."),
    ("Do I need a rooted TV for TiviBro?",
     "No.  It installs in LG's Developer Mode too.  On a rooted TV, the Homebrew Channel installs and updates it from the TV."),
    ("Is TiviBro free?",
     "Yes, every feature, MIT licensed, with no account, ads or tracking.  It counts installs by version once a day, anonymously, and that can be switched off."),
    ("Which LG TVs does TiviBro run on?",
     "webOS 4 and newer.  It's tested every day on real TVs from a 2019 webOS 4 OLED to webOS 25.  It's in alpha testing, so expect some rough edges."),
]
guide("iptv-player-lg-tv",
      title="TiviMate for LG TV? The free webOS alternative with a real guide",
      keywords=["tivimate for lg tv", "tivimate alternative for lg webos", "lg webos iptv player free", "xtream iptv lg tv", "m3u player lg tv"],
      desc="TiviMate doesn't run on LG webOS TVs.  TiviBro is a free, open-source IPTV player for webOS 4 and newer with a TiviMate-style guide, catch-up and a web editor.",
      card=("An IPTV player for LG TVs", "Looking for TiviMate on webOS? Here's the alternative"),
      h1="Looking for TiviMate on an LG TV?",
      lead="TiviMate is Android-only, so it won't install on webOS.  TiviBro is a free, open-source IPTV player built for LG TVs, with the same guide-first layout.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=IPTV_FAQ,
      about={"@type": "SoftwareApplication", "name": "TiviBro", "url": "https://tivibro.app", "operatingSystem": "LG webOS"}, body=f"""
{callout("<b>Short answer.</b>  No, TiviMate is Android-only and won't install on webOS.  On the TV itself, <a href=\"/tivibro/\">TiviBro</a> is a free player in TiviMate's style for webOS 4 and newer, rooted or not.  See how it ranks in the <a href=\"/guides/best-iptv-player-lg-tv/\">top 5 IPTV players for LG</a>.", "#5b8cff")}

{callout("<b>TiviBro's home is <a href=\"https://tivibro.app\" target=\"_blank\" rel=\"noopener\">tivibro.app</a>.</b>  Install steps, the full feature list, the Android phone app and the user guide are all there.  This page is the short version.", "#5b8cff")}

<h2>What it does</h2>
<ul>
<li><b class="c-wh">Guide first.</b>  Live preview top left, details top right, groups one press away.  OK previews, OK again goes fullscreen.</li>
<li><b class="c-wh">Your own subscription.</b>  An Xtream Codes IPTV login, or an M3U playlist with an XMLTV guide.  Paste your provider's whole link and it fills in the rest.</li>
<li><b class="c-wh">Set up from your phone.</b>  Scan the QR code on the first screen and type your login with a real keyboard.</li>
<li><b class="c-wh">Catch-up, movies and shows, search.</b>  Rewind the guide, your provider's VOD with posters and resume, and one search across everything.</li>
<li><b class="c-wh">Sports and PPV, readable.</b>  Events crammed into channel names show with the game in the guide at its real time.  <b class="c-wh">My teams</b> gathers your teams' games from every channel.</li>
<li><b class="c-wh">A web editor and an Android app.</b>  Clean up thousands of channels from any browser, with drafts and undo.  The phone app is a remote that can also play channels on the TV and turn it on.</li>
</ul>

<h2>TiviBro and TiviMate</h2>
{table(["", "TiviBro", "TiviMate"], [
    ["Runs on LG webOS TVs", "Yes", "No, Android TV and Fire TV"],
    ["Runs on Android TV, Google TV and Fire TV", "Yes, free", "Yes, Premium for most features"],
    ["Price", "Free, every feature", "Free version, Premium paid"],
    ["Open source", "Yes, MIT", "No"],
    ["Edit your playlist from a computer", "Yes, with autosaved drafts", "On the TV only"],
    ["Set up by scanning a QR code", "Yes", "Type it with the remote"],
    ["Recording, pause and rewind live TV", "Free", "Premium"],
    ["Multiview", "Free, two on LG, up to four on a box", "Premium"],
])}
<p class="dim" style="font-size:14px">TiviMate column from its own site and public guides, October 2026.  TiviMate is a great app; this is what TiviBro adds on an LG TV.</p>

<h2>Install</h2>
<p>On a rooted TV, add <code>https://tivibro.app/repo</code> (or <code>https://ohmybahgosh.dev/repo</code>) to the Homebrew Channel and install it from the app list.  Without root, use LG's Developer Mode.  Both are covered on <a href="https://tivibro.app" target="_blank" rel="noopener">tivibro.app</a>.</p>
{related([("https://tivibro.app", "tivibro.app", "TiviBro's own site and install guide"),
          ("/tivibro/", "TiviBro project page", "Source, builds and releases"),
          ("/tivibro/faq/", "TiviBro FAQ", "Root, providers, backups, privacy")])}
""")

# --- 6. root in 2026
ROOT_FAQ = [
    ("Can you still root an LG TV in 2026?",
     "Some, yes.  It depends on the exact firmware, not just the model or year.  Check yours at <a href=\"https://cani.rootmy.tv/\" target=\"_blank\" rel=\"noopener\">cani.rootmy.tv</a>.  webOS 26 firmware released after October 10, 2026 is patched, and so is most current firmware on older models."),
    ("Can webOS 26 be rooted?",
     "Only on webOS 26 firmware released before October 10, 2026, per the EPK archive's rooting guide.  The table on this page lists which builds for which models."),
    ("If my TV updates to patched firmware, can I root it again?",
     "No.  Once it's on patched firmware there's no known way back in, so on a rooted TV, keep updates blocked."),
    ("Does rooting void the warranty?",
     "That's between you and LG, and it can vary by country.  Rooting changes the TV's software, it's done at your own risk, and nothing on this site can undo LG's terms."),
    ("What do I get from rooting?",
     "The Homebrew Channel, SSH as root, and apps that need it: a faster wired connection with LG-USB-2-ETH0, Linux packages and add-ons with Entware, and SSH Doctor.  TiviBro runs without root."),
]
guide("root-lg-tv-2026",
      title="Can you root an LG TV in 2026? webOS 26 status by model",
      desc="Which LG TVs can still be rooted in 2026: the webOS 26 cutoff, rootable firmware by model, the tools, and how to keep a rooted TV from updating.",
      card=("Rooting an LG TV in 2026", "The webOS 26 cutoff and which firmware still works"),
      h1="Rooting an LG TV in 2026.",
      lead="Whether an LG TV can be rooted comes down to its exact firmware build.  Here's where things stand, model by model, as of November 2026.",
      accent="#ff3ea5", keywords=["root lg tv 2026", "webos 26 root", "lg tv root check", "root lg tv webos 25", "can i root my tv lg"],
      faq=ROOT_FAQ, body=f"""
{callout("<b>Short answer.</b>  Some can.  It comes down to the exact firmware: webOS 26 builds from before October 10, 2026 still root, later ones don't.  Once you're rooted, turn on <a href=\"/fw-block/\">FW Block</a> right away, so one update can't take root away for good.", "#ff3ea5")}

{callout("<b>Check your exact firmware first</b> at <a href=\"https://cani.rootmy.tv/\" target=\"_blank\" rel=\"noopener\">cani.rootmy.tv</a> (Settings, then Support, then Software Update shows the version).  And if your TV is rootable today, turn off automatic updates now: one update can close the door for good.", "#ff3ea5")}

<h2>The short version</h2>
<ul>
<li>webOS 26 firmware released <b class="c-wh">before October 10, 2026</b> can still be rooted.  Later builds can't, per the <a href="https://tv.slada.sk/guides/rooting-guide" target="_blank" rel="noopener">EPK archive's rooting guide</a>.</li>
<li><a href="https://github.com/throwaway96/slopbro" target="_blank" rel="noopener">SlopBro</a> is the common tool now: it works from webOS 4 to webOS 26, but on webOS 25 and 26 only on firmware from before about October 10, 2026, when LG fixed the bug it uses.</li>
<li>Older TVs on older firmware are often rootable with RootMyTV, faultmanager-autoroot (webOS 4.0 to 4.5), crashd or DejaVuln.  The <a href="https://www.webosbrew.org/pages/rooting/" target="_blank" rel="noopener">webosbrew rooting page</a> matches tool to firmware.</li>
<li>Once a TV is on patched firmware, it can't be rooted again.</li>
</ul>

<h2>webOS 26, model by model</h2>
{table(["TVs", "webOS 26 firmware that can still be rooted"], [
    ["2022 to 2025 OLEDs with LG's own chips (C2, C3, C4, C5, G4, G5 and more)", "43.21.71, 43.21.73, 43.21.74 and 43.21.77 (August and September 2026).  43.21.84, 43.21.94 and 43.21.96 are patched."],
    ["2026 OLEDs (C6, G6)", "Launch firmware 43.02 to 43.11, and 43.21.60 to 43.21.69"],
    ["2026 B6", "43.21.45 to 43.21.59 (August and September 2026).  43.21.88 is patched."],
    ["2026 QNED7S", "None known"],
    ["2024 B4 and 2025 B5", "None yet"],
    ["2024 LCDs with the K8LpN2 chip (UT81, QNED80T)", "43.22.13 (September 2026)"],
])}
<p class="dim" style="font-size:14px">From LG-USB-2-ETH0's <a href="https://github.com/ohmybahgosh/LG-USB-2-ETH0#webos-compatibility" target="_blank" rel="noopener">webOS compatibility notes</a>, which track the EPK archive.  Firmware moves fast: confirm at cani.rootmy.tv before you start.</p>

<h2>After rooting</h2>
<ol>
<li><b class="c-wh">Block updates.</b>  Turn on the Homebrew Channel's <b>Block system updates</b>, and see <a href="/guides/block-lg-tv-updates/">how to block LG TV updates</a> for what it misses.</li>
<li><b class="c-wh">Add the repository</b> <code>https://ohmybahgosh.dev/repo</code>: see the <a href="/install/">install guide</a>.</li>
<li><b class="c-wh">Turn on SSH</b> if you want a shell: <a href="/guides/ssh-into-lg-tv/">LG TV SSH</a>.</li>
</ol>
{related([("/install/", "Install guide", "Homebrew Channel, the repo and compatibility"),
          ("/guides/block-lg-tv-updates/", "Block LG TV updates", "Keep root once you have it"),
          ("/guides/homebrew-channel-repository/", "Homebrew Channel repositories", "Add apps that aren't in the default list")])}
""")

# --- 7. block updates
UPD_FAQ = [
    ("Is turning off automatic updates in the TV's settings enough?",
     "Not on its own.  It stops automatic installs, but the TV still checks and can prompt, and people have found updates getting through.  On a rooted TV, block the servers as well."),
    ("Which LG update servers should I block?",
     "<code>snu.lge.com</code>, <code>su.lge.com</code>, <code>su-ssl.lge.com</code> and <code>su-dev.lge.com</code> (what the Homebrew Channel blocks), plus <code>nsu.lge.com</code> and <code>snu-dev.lge.com</code>, which it misses.  Leave <code>ngfts.lge.com</code> alone: it's the LG Content Store's download server, not an update server."),
    ("Can I block LG TV updates with Pi-hole or my router's DNS?",
     "Yes, add those hostnames to your blocklist.  It covers the TV before it has even started.  It can't block the update server the TV reaches by IP address, <code>156.147.69.32</code>: that needs a firewall rule, on the router or on the TV."),
    ("Is there an app that blocks LG firmware updates?",
     "Yes, on a rooted TV: <a href=\"/fw-block/\">FW Block</a> turns the update check off and blocks the servers, the IP address, LG Remote Support, phone app updates and stray downloads from one switch in a Homebrew Channel app.  LG-USB-2-ETH0's Block updates harder does the same."),
    ("Will blocking updates break apps?",
     "It doesn't touch app updates from LG's store or the Homebrew Channel.  It blocks firmware updates only."),
]
guide("block-lg-tv-updates",
      title="How to block LG TV firmware updates (Pi-hole, DNS, rooted TVs)",
      desc="Block LG webOS firmware updates: the servers to block on Pi-hole or your router, what the Homebrew Channel misses, and a fuller block for rooted TVs.",
      card=("Block LG TV firmware updates", "Pi-hole, router DNS, and what the Homebrew Channel misses"),
      h1="Block LG TV firmware updates.",
      lead="A firmware update can remove root, and patched firmware can't be rooted again.  Here's every layer of blocking, from your router to the TV itself.",
      accent="#ff3ea5", keywords=["lg tv block updates", "lg tv block updates dns", "pihole block lg tv updates", "lg tv disable updates", "lg tv stop updates"],
      faq=UPD_FAQ, body=f"""
{callout("<b>Short answer.</b>  Turn off automatic updates, then block LG's update servers on Pi-hole or your router.  On a rooted TV, <a href=\"/fw-block/\">FW Block</a> does all of it with one switch, plus what DNS and the Homebrew Channel miss: <code>nsu.lge.com</code>, a server reached by IP address, Remote Support and phone app updates.", "#ff2d55")}

<h2>1. On any TV: turn off automatic updates</h2>
<p>In the TV's settings, under Support and Software Update, turn off automatic updates.  It's the first layer, but not enough on its own.</p>

<h2>2. On your network: block the servers</h2>
<p>Add these to Pi-hole, AdGuard Home or your router's DNS blocklist.  This works whether or not the TV is rooted, and it's in place before the TV has even started.</p>
<div class="code"><pre>snu.lge.com
su.lge.com
su-ssl.lge.com
su-dev.lge.com
nsu.lge.com
snu-dev.lge.com</pre></div>
<p>Leave <code>ngfts.lge.com</code> off: older lists include it, but no updater uses it, and it's the LG Content Store's download server, so blocking it breaks app installs.</p>
<p>DNS can't block one thing: the updater also reaches a server by IP address, <code>156.147.69.32</code>.  Block that with a firewall rule on the router if it supports one.</p>

<h2>3. On a rooted TV: the Homebrew Channel's block</h2>
<p>The Homebrew Channel's <b class="c-wh">Block system updates</b> points the first four servers above at nothing in the TV's hosts file.  People in <a href="https://github.com/webosbrew/webos-homebrew-channel/issues/96" target="_blank" rel="noopener">Homebrew Channel issue #96</a> found what it misses: <code>nsu.lge.com</code>, LG's current update server, which a TV still reached with the block on, plus the IP address above and an update check that runs early in boot.</p>

<h2>4. On a rooted TV: Block updates harder</h2>
<p><a href="/lg-usb-2-eth0/">LG-USB-2-ETH0</a>'s <b class="c-wh">Block updates harder</b> covers the gaps, at once and again at every boot:</p>
<ul>
<li>Turns off webOS's own update check (the hidden <code>softwareUpdateEnable</code> setting).  The updater still checks once right after a restart, before anything on the TV can block it, so a router or DNS block is still worth having.</li>
<li>Adds <code>nsu.lge.com</code> and <code>snu-dev.lge.com</code> to the hosts file, without touching the Homebrew Channel's lines.</li>
<li>Blocks <code>156.147.69.32</code> with one firewall rule.</li>
<li>Deletes update details already found or downloaded, so a waiting prompt goes away.</li>
</ul>
<p>Turning it off undoes all of it.  It's a toggle in the LG-USB-2-ETH0 TV app, or <code>--block-updates</code> over SSH, and it works whether or not you use a USB adapter.</p>

<h2>5. On a rooted TV: FW Block, an app just for this</h2>
<p>Don't need a USB adapter?  <a href="/fw-block/">FW Block</a> is the same block as its own Homebrew Channel app, one switch on the remote.  Along with everything above, it closes the side doors found by running LG's own updater in a sandbox:</p>
<ul>
<li><b class="c-wh">LG Remote Support</b>: a support session can hand the updater a download directly.  Its servers and addresses are blocked.</li>
<li><b class="c-wh">Phone apps</b>: a paired phone app can push an update straight from the phone, past every server block.  Only the update calls are taken away, so casting and the phone remote keep working.</li>
<li><b class="c-wh">A download that starts anyway</b> is cancelled within 30 seconds, with a notice on the TV.</li>
</ul>
<p>It checks all of it every 10 minutes, backs itself up before every change, and works alongside LG-USB-2-ETH0 and the Homebrew Channel without touching their settings.  Newer LG-USB-2-ETH0 versions cover the side doors too, so you only need one of the two.</p>
{related([("/fw-block/", "FW Block", "Block LG firmware updates from one switch"),
          ("/guides/root-lg-tv-2026/", "Rooting an LG TV in 2026", "Which firmware is still rootable"),
          ("/lg-usb-2-eth0/", "LG-USB-2-ETH0", "Includes Block updates harder"),
          ("/install/", "Install guide", "Root, Homebrew Channel, the repo")])}
""")

# --- Wake on LAN with a USB adapter
WAKE_FAQ = [
    ("Can an LG TV wake up through a USB Ethernet adapter?",
     "No.  Standby resets the TV's USB ports, so the adapter is gone by the time the wake-up arrives.  LG's network wake listens on Wi-Fi, and on the built-in port when it has a cable."),
    ("Which MAC address do I send the wake-up to?",
     "The Wi-Fi MAC address, not the adapter's.  On a rooted TV, LG-USB-2-ETH0's <code>status</code> prints the right one.  If the built-in port has a cable in it, its MAC works too."),
    ("Why does the internet stop working when I turn Wi-Fi back on?",
     "webOS's connection manager ranks a connection it has checked as online ahead of one that's only ready, so Wi-Fi can take over the TV's traffic.  <b>Wi-Fi wake in standby</b> keeps the adapter first, and checks every 10 seconds."),
    ("Does Wi-Fi need its own IP address?",
     "Yes, if you set fixed IPs.  Wi-Fi and the adapter with the same IP break the TV's connection.  Letting the router hand out addresses, with a reservation for each MAC, is easiest."),
    ("Why did the TV boot instead of just turning on?",
     "After a longer time off, the TV can be in deeper standby, and waking it boots it fresh.  That's normal, and the adapter is connected again either way."),
]
WAKE_GH = "https://github.com/ohmybahgosh/LG-USB-2-ETH0"
def wout(s): return f'<div class="code"><pre>{esc(s.strip())}</pre></div>'
guide("lg-tv-wake-on-lan",
      title="Turn on an LG TV over the network with a USB Ethernet adapter (Wake on LAN)",
      desc="Why Wake on LAN and Turn on via Wi-Fi stop working when a USB Ethernet adapter is an LG TV's main connection, and how to keep them working on a rooted TV.",
      card=("Wake on LAN with a USB adapter", "Keep Turn on via Wi-Fi and Home Assistant working"),
      h1="Turn on an LG TV over the network, with a USB adapter.",
      lead="A USB Ethernet adapter makes an LG TV two to three times faster on the wire.  But Wake on LAN, <b class=\"c-wh\">Turn on via Wi-Fi</b>, the ThinQ app and Home Assistant can't wake the TV through it.  Here's why, and how to keep all of them working on a rooted TV.",
      accent="#33e1ff", og="/assets/og/lg-usb-2-eth0.png", keywords=["lg tv wake on lan", "lg tv turn on via wifi", "lg tv wake on lan usb ethernet", "home assistant turn on lg tv", "lg tv wol not working"],
      faq=WAKE_FAQ, body=f"""
{callout("<b>Short answer.</b>  The adapter can't wake the TV, because standby resets the USB ports.  Keep Wi-Fi connected and send the wake-up to the Wi-Fi MAC address.  On a rooted TV, <a href=\"/lg-usb-2-eth0/\">LG-USB-2-ETH0</a>'s <b>Wi-Fi wake in standby</b> keeps that working while the adapter stays the main connection.", "#3ddc97")}

<h2>Why the adapter can't wake the TV</h2>
<p>Standby resets the TV's USB ports, so the adapter is gone by the time a wake-up packet arrives.  LG's network wake listens on Wi-Fi instead, and on the built-in port when it has a cable.  So with an adapter, Wi-Fi is how the TV gets woken.</p>
<p>Two things get in the way of that:</p>
<ul>
<li><b class="c-wh">Some TVs drop off Wi-Fi in standby</b> while the adapter is the main connection.  A G6 on webOS 26 did (<a href="{WAKE_GH}/discussions/19" target="_blank" rel="noopener">discussion #19</a>): connected while on, unreachable once off.</li>
<li><b class="c-wh">Some TVs turn Wi-Fi off when a cable is connected.</b>  A 2022 C2 on webOS 25 turned it off at boot with the adapter in, and didn't join Wi-Fi again on its own.</li>
</ul>
<p>And once Wi-Fi is kept on next to the adapter, webOS's connection manager can move the TV's traffic to Wi-Fi.  It ranks a connection it has checked as online ahead of one that's only ready, so when Wi-Fi reconnects, the internet goes through Wi-Fi.  On the C2 that meant apps slowed down or stopped loading until Wi-Fi was turned off again.</p>

<h2>The fix: Wi-Fi wake in standby</h2>
<p><a href="/lg-usb-2-eth0/">LG-USB-2-ETH0</a>, which makes the adapter the TV's <code>eth0</code>, has a <b class="c-wh">Wi-Fi wake in standby</b> switch (<code>--wifi-wake</code> over SSH) that handles all three:</p>
<ul>
<li><b class="c-wh">While the TV is on</b>, it keeps Wi-Fi on and joined to your saved network, and keeps the adapter ahead of Wi-Fi so traffic goes over the cable.  Every 10 seconds it checks the internet hasn't moved to Wi-Fi, and moves it back if it has.</li>
<li><b class="c-wh">Just before standby</b>, if Wi-Fi is connected and Turn on via Wi-Fi is on, it disconnects only the adapter's network session.  The adapter stays plugged in and stays <code>eth0</code>, and Wi-Fi stays ready for the wake-up.</li>
<li><b class="c-wh">When the TV is on again</b>, or at the next boot if it lost power in standby, it connects the adapter again (up to 10 tries, as the adapter can take a few seconds to come back) and puts it ahead of Wi-Fi.</li>
</ul>
<p>Tested on a 2022 C2, woken from standby over Wi-Fi with the adapter back as the main connection afterwards, and on a G6 on webOS 26.</p>

<h2>Set it up</h2>
<ol>
<li>Root the TV and install the Homebrew Channel (see the <a href="/install/">install guide</a>), then LG-USB-2-ETH0, and turn on <b class="c-wh">Run at every boot</b>.</li>
<li>Turn on <b class="c-wh">Turn on via Wi-Fi</b> in the TV's settings, usually under General, Devices, External Devices, TV On With Mobile.</li>
<li>Join your Wi-Fi network once in the TV's network settings.  If you use fixed IPs, give Wi-Fi its own, not the adapter's: two connections with the same IP break the TV's connection.</li>
<li>Turn on <b class="c-wh">Wi-Fi wake in standby</b> in the app.  It starts right away, no restart needed.</li>
</ol>
<p>Or over SSH:</p>
{code("sh LG-USB-2-ETH0.sh install --wifi-wake")}

<h2>Wake the TV</h2>
<p>Send the wake-up to the TV's <b class="c-wh">Wi-Fi MAC address</b>, not the adapter's.  <code>status</code> prints the one to use:</p>
{wout("Turning the TV on over the network (Turn on via Wi-Fi, apps, Home Assistant)\ngoes through Wi-Fi, not the adapter: standby resets the USB ports.\nWake it by wlan0's MAC, aa:bb:cc:dd:ee:ff.")}
<p>Send it to your network's broadcast address (like <code>192.168.1.255</code>) on port 9:</p>
<ul>
<li><b class="c-wh">A phone app:</b> any Wake on LAN app, with the Wi-Fi MAC, the broadcast address and port 9.</li>
<li><b class="c-wh">Linux or a Pi:</b> <code>wakeonlan -i 192.168.1.255 aa:bb:cc:dd:ee:ff</code></li>
<li><b class="c-wh">Home Assistant:</b> <code>wake_on_lan.send_magic_packet</code> with the Wi-Fi MAC and broadcast address, for example in the LG webOS integration's Turn on automation.</li>
<li><b class="c-wh">The LG ThinQ app</b> uses Turn on via Wi-Fi on its own.</li>
</ul>
<p>If Home Assistant or an app learned the TV's "wired" MAC after the adapter became <code>eth0</code>, that's the adapter's.  Point it at the Wi-Fi MAC.</p>

<h2>Check it's working</h2>
<p>Everything it does goes in <code>/var/lib/webosbrew/lg-usb-2-eth0.log</code>, with why it did or didn't hand over.  A full standby and wake on a C2:</p>
{wout("=== power: Active Standby ===\n=== standby: disconnected the adapter's network session, so Wi-Fi stays ready for wake ===\n=== power: Active Standby (Prepare Power Off) ===\n=== power: Power Off ===\n=== boot hook (wait 120s, module .../r8152_oot.ko) ===\nDone: the USB adapter is eth0, the built-in port is eth2.\n=== awake: try 1 of 10: the adapter has no cable link yet ===\n=== awake: the adapter is connected again (try 2) ===\nFollowing standby for Wi-Fi wake.\n=== power: Active ===")}
<p>With the TV on, the internet should go through the adapter, with Wi-Fi ready behind it:</p>
{wout("$ ip route | head -1\ndefault via 192.168.1.1 dev eth0\n$ connmanctl services | head -2\n*AO Wired              ethernet_..._cable\n*AR YourNetwork        wifi_..._managed_psk")}
<p>The <a href="{WAKE_GH}/wiki/Wi-Fi-wake" target="_blank" rel="noopener">full guide on GitHub</a> lists every log line and what it means, plus troubleshooting.</p>
{related([("/lg-usb-2-eth0/", "LG-USB-2-ETH0", "Includes Wi-Fi wake in standby"),
          ("/guides/lg-tv-ethernet-100mbps/", "LG TV Ethernet stuck at 100 Mbps", "Why, and how to go faster"),
          ("/guides/usb-ethernet-adapter-lg-tv/", "Which USB Ethernet adapter", "The chip matters more than the brand")])}
""")

# --- 8. tailscale
TS_FAQ = [
    ("Is there a Tailscale app for LG TVs?",
     "Not in LG's store.  On a rooted TV, Entware's Tailscale add-on runs Tailscale on the TV itself."),
    ("What does Tailscale on the TV let me do?",
     "Reach the TV from anywhere on your tailnet with no ports opened: SSH, and the Entware services on it like File Browser, Syncthing, Transmission and the phone dashboard."),
    ("Does it reconnect after a restart?",
     "Yes.  It starts with the TV and signs back in by itself."),
    ("Does it change the TV's DNS or firewall?",
     "No.  DNS and the firewall stay webOS's."),
]
guide("tailscale-lg-tv",
      title="Tailscale on an LG TV: set it up on a rooted webOS TV",
      desc="Run Tailscale on a rooted LG webOS TV with Entware's one-press add-on: sign in with a QR code, then reach the TV and its services from anywhere on your tailnet.",
      card=("Tailscale on an LG TV", "One-press setup on a rooted TV, sign in with a QR code"),
      h1="Tailscale on an LG TV.",
      lead="On a rooted LG TV, Tailscale runs on the TV itself: one press in the Entware app, a QR code to sign in, and the TV is on your tailnet.",
      accent="#ffb547", og="/assets/og/webos-entware-installer.png", keywords=["tailscale lg tv", "tailscale lg tv webos", "install tailscale lg tv", "use tailscale on lg tv"],
      faq=TS_FAQ, body=f"""
{callout("<b>Short answer.</b>  There's no Tailscale app in LG's store.  On a rooted TV, install <a href=\"/webos-entware-installer/\">Entware</a>, press <b>Tailscale</b> in its Add-ons, and scan the QR code to sign in.", "#3d9bff")}

<h2>What you need</h2>
<ul>
<li>A rooted LG TV with the Homebrew Channel (<a href="/install/">install guide</a>).</li>
<li><a href="/webos-entware-installer/">Entware</a> from <code>https://ohmybahgosh.dev/repo</code>, installed from its TV app.</li>
<li>A Tailscale account.</li>
</ul>

<h2>Set it up</h2>
{steps([("Open Add-ons", "In the Entware TV app, open <b class=\"c-wh\">Add-ons</b> and go to the network services."),
        ("Add Tailscale", "Select <b class=\"c-wh\">Tailscale</b> and add it.  The app installs it and starts it with the TV."),
        ("Sign in", "The app shows a QR code of the sign-in link.  Scan it with your phone and approve the TV in your tailnet."),
        ("Connect", "From any device on your tailnet: <code>ssh root@&lt;the TV's tailnet IP&gt;</code>.")])}
<p>Over SSH instead:</p>
<div class="code"><pre><span class="pr">$ </span>webos-entware add tailscale
<span class="pr">$ </span>webos-entware info tailscale</pre></div>

<h2>What it's good for</h2>
<ul>
<li><b class="c-wh">SSH from anywhere</b>, with no ports opened on your router.</li>
<li><b class="c-wh">The TV's services over your tailnet:</b> File Browser, Syncthing and Transmission, and Entware's phone dashboard, which only answers your home network and your tailnet.</li>
</ul>
<p>It reconnects by itself after a restart, and DNS and the firewall stay webOS's.  Removing the add-on signs the TV out of your tailnet.</p>
{related([("/webos-entware-installer/", "Entware", "25 one-press add-ons"),
          ("/guides/lg-tv-file-sharing-samba/", "File sharing on an LG TV", "Samba, File Browser and DLNA"),
          ("/guides/ssh-into-lg-tv/", "LG TV SSH", "Logins, keys and common errors")])}
""")

# --- 9. samba / file sharing
SMB_FAQ = [
    ("Can an LG TV share files over Samba (SMB)?",
     "Not out of the box.  On a rooted TV, Entware's Samba add-on shares a folder with Windows and Mac over SMB2 and up, with a password, and it shows up in Windows' Network."),
    ("Where do the shared files live?",
     "In <code>/opt/files</code> on the TV's app storage, with <code>Downloads</code>, <code>Media</code> and <code>Sync</code> folders, and USB drives under <code>USB</code>."),
    ("Is guest access on?",
     "No.  Each service gets a random 16-character password made on the TV, and nothing starts with its stock settings."),
    ("Can other devices play the TV's files?",
     "Yes, with the DLNA media server add-on: other TVs, consoles and VLC see it as \"LG TV (Entware)\" and can play videos, music and photos from it."),
]
guide("lg-tv-file-sharing-samba",
      title="LG TV file sharing: Samba, File Browser and DLNA on webOS",
      desc="Share files with a rooted LG webOS TV: a Samba share for Windows and Mac, File Browser for your phone, and a DLNA server, each one press in Entware.",
      card=("File sharing on an LG TV", "Samba, File Browser and DLNA on a rooted TV"),
      h1="File sharing on an LG TV.",
      lead="Copy files to the TV from Windows or Mac, manage them from your phone's browser, and play them on other devices.  On a rooted TV, each is one press.",
      accent="#ffb547", og="/assets/og/webos-entware-installer.png", keywords=["samba lg tv", "lg tv samba share", "smb lg tv", "lg tv file browser", "lg tv dlna server"],
      faq=SMB_FAQ, body=f"""
{callout("<b>Short answer.</b>  An LG TV can play from a share, but can't host one.  On a rooted TV, <a href=\"/webos-entware-installer/\">Entware</a> adds a Samba share, File Browser and a DLNA server, one press each in its Add-ons.", "#3d9bff")}

<h2>The three add-ons</h2>
{table(["add-on", "what you get", "where"], [
    ["<b>Samba</b>", "Share <code>/opt/files</code> with Windows and Mac, SMB2 and up.  It shows up in Windows' Network.", "<code>\\\\&lt;TV IP&gt;\\TV</code>, user <code>tv</code>"],
    ["<b>File Browser</b>", "Upload, download and manage files from a browser on your phone or computer.", "<code>http://&lt;TV IP&gt;:8090</code>, user <code>admin</code>"],
    ["<b>DLNA media server</b>", "Play videos, music and photos from the TV and its USB drives on other TVs, consoles and VLC.", "\"LG TV (Entware)\""],
])}
<p>All three come with <a href="/webos-entware-installer/">Entware</a>, from <code>https://ohmybahgosh.dev/repo</code> on a rooted TV.  Add them in the TV app's <b class="c-wh">Add-ons</b>, or from your phone with <b class="c-wh">Manage from your phone</b>.</p>

<h2>Safe by default</h2>
<ul>
<li>A random 16-character password, made on the TV, for anything with a login.  No guest access.</li>
<li>One shared folder, <code>/opt/files</code>, with <code>Downloads</code>, <code>Media</code> and <code>Sync</code>, and USB drives in <code>USB</code>.  Removing a service never deletes your files.</li>
<li>A service won't start if something else on the TV has its port.  File Browser uses 8090, because webOS takes 8080.</li>
</ul>

<h2>See the password</h2>
<p>Open the service in the TV app's Add-ons for its address, password and a QR code, or over SSH:</p>
<div class="code"><pre><span class="pr">$ </span>webos-entware info samba
<span class="pr">$ </span>webos-entware password samba --ask</pre></div>
<p>Away from home?  Add <a href="/guides/tailscale-lg-tv/">Tailscale</a> and reach File Browser over your tailnet.</p>
{related([("/guides/tailscale-lg-tv/", "Tailscale on an LG TV", "Reach the TV from anywhere"),
          ("/webos-entware-installer/", "Entware", "Linux packages and add-ons"),
          ("/install/", "Install guide", "Root, Homebrew Channel, the repo")])}
""")

# --- top 5 IPTV players
TOP5_FAQ = [
    ("What's the best IPTV player for an LG TV?",
     "TiviBro, if you want a real guide: it's free, open source and made for webOS 4 and newer, in TiviMate's guide-first style.  It's still in alpha, so IBO Player and Smart IPTV are the longer-running picks from LG's store."),
    ("Can I install TiviMate on an LG TV?",
     "No.  TiviMate is built for Android TV and Fire TV, and LG TVs run webOS.  TiviBro is the closest thing that runs on webOS."),
    ("Do any of these come with channels?",
     "No.  They're players.  Each one plays the subscription or playlist you already have: an Xtream Codes login, an M3U link or a Stalker portal."),
    ("Is there a free IPTV player for LG TVs?",
     "TiviBro is free with every feature, and SS IPTV is free too.  Most others in LG's store are free to try and then ask for a yearly or one-time activation."),
]
guide("best-iptv-player-lg-tv",
      title="Best IPTV player for LG TV in 2026: the top 5 webOS apps",
      keywords=["best iptv player lg tv", "best iptv app for lg webos", "iptv app lg smart tv", "top iptv players lg tv 2026", "free iptv player lg tv", "tivimate lg tv"],
      desc="The 5 best IPTV players that run on LG webOS TVs in 2026: TiviBro, IBO Player, Smart IPTV, IPTV Smarters and SS IPTV, with what each is good at.",
      card=("The 5 best IPTV players for LG TVs", "The top webOS apps, and which one fits you"),
      h1="The 5 best IPTV players for an LG TV.",
      lead="Only apps that run on the TV itself: no sticks, no boxes.  Ranked by how good they are to live with every day.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=TOP5_FAQ, body=f"""
{callout("<b>Short answer.</b>  <a href=\"/tivibro/\">TiviBro</a> is #1: free, open source, and built for webOS in TiviMate's guide-first style.  IBO Player and Smart IPTV are the long-running picks from LG's store.", "#5b8cff")}

<h2>The list</h2>
{table(["player", "where to get it", "logins", "price"], [
    ["1. <b><a href=\"/tivibro/\">TiviBro</a></b>", "Homebrew Channel or Developer Mode, webOS 4 and newer", "Xtream, M3U, Stalker, Tvheadend", "Free, every feature"],
    ["2. <b>IBO Player</b>", "LG's store", "Xtream, M3U", "Trial, then yearly or lifetime"],
    ["3. <b>Smart IPTV</b>", "LG's store", "M3U", "Trial, then one-time"],
    ["4. <b>IPTV Smarters</b>", "LG's store", "Xtream, M3U", "Check the listing"],
    ["5. <b>SS IPTV</b>", "LG's store", "M3U", "Free"],
])}
<p class="dim" style="font-size:14px">From each app's own site and store listing, November 2026.  Prices change, so check before you pay.</p>

<h2>1. TiviBro</h2>
<p><a href="/tivibro/">TiviBro</a> is a free, open-source IPTV player made for LG TVs.  The guide is the home screen, like TiviMate, and there's no activation fee.</p>
<ul>
<li><b class="c-wh">Set up from your phone.</b>  Scan the QR code on the first screen and paste your provider's whole link.  It fills in the rest.</li>
<li><b class="c-wh">Catch-up, movies and shows, one search</b> across everything, with posters and resume.</li>
<li><b class="c-wh">Sports that read right.</b>  Events crammed into channel names show as the game, at its real time, and <b class="c-wh">My teams</b> gathers your teams' games.</li>
<li><b class="c-wh">A web editor and an Android app.</b>  Clean up thousands of channels from a browser, and use your phone as a remote.</li>
</ul>
<p>It runs on webOS 4 and newer, installs through the Homebrew Channel on a rooted TV or LG's Developer Mode without root, and it's in alpha, so expect some rough edges.  It also runs on Android TV, Google TV and Fire TV now, free the same way: see <a href="/guides/tivibro-android-tv-fire-tv/">TiviBro on a box</a>.  Get it at <a href="https://tivibro.app" target="_blank" rel="noopener">tivibro.app</a>.</p>

<h2>2. IBO Player</h2>
<p>In LG's own store, cheap, and it takes an Xtream login or an M3U link.  You add your playlist on IBO's website using the code the TV shows.  Big playlists can feel slow on older TVs, and the layout is a list more than a guide.</p>

<h2>3. Smart IPTV</h2>
<p>One of the oldest players on LG TVs, and still a steady one.  It plays M3U links, loaded from its website by the TV's MAC address, with a one-time activation after the trial.  No Xtream login screen: use your provider's M3U link instead.</p>

<h2>4. IPTV Smarters</h2>
<p>The app many providers point you to, with an Xtream login and a layout you may know from phones.  The LG version and its pricing have changed over the years, so check the store listing for yours.</p>

<h2>5. SS IPTV</h2>
<p>Free, long-running and simple.  Fine for a small playlist, rougher with a big one.</p>

<h2>Looking for TiviMate?</h2>
<p>TiviMate is Android-only, so it won't install on an LG TV.  TiviBro was built to fill that gap on webOS: see <a href="/guides/iptv-player-lg-tv/">TiviBro and TiviMate, side by side</a>.</p>

<h2>How to pick</h2>
<ul>
<li><b class="c-wh">Want a real guide, free, with no activation?</b>  <a href="/tivibro/">TiviBro</a>.</li>
<li><b class="c-wh">Want something straight from LG's store with a long track record?</b>  IBO Player or Smart IPTV.</li>
<li><b class="c-wh">Your provider set you up with Smarters?</b>  It's there too.</li>
</ul>
{related([("/guides/iptv-player-lg-tv/", "TiviMate for LG TV?", "TiviBro and TiviMate, side by side"),
          ("/guides/m3u-playlist-lg-tv/", "Add an M3U playlist to an LG TV", "Xtream, M3U and the guide"),
          ("https://tivibro.app", "tivibro.app", "Install TiviBro")])}
""")

# --- M3U / Xtream on LG
M3U_FAQ = [
    ("Can an LG TV play an M3U playlist without an app?",
     "No.  LG's own apps don't read M3U links or Xtream logins.  You need an IPTV player, like <a href=\"/tivibro/\">TiviBro</a>."),
    ("Which is better, Xtream Codes or M3U?",
     "Xtream, if your provider offers it.  It brings the guide, catch-up, movies and shows with it.  An M3U link is just the channel list, and the guide comes from a separate XMLTV link."),
    ("Why is my TV guide empty?",
     "With M3U, the guide needs its own XMLTV link, and the channel IDs in the playlist have to match the guide's.  With Xtream, the provider's guide may just be slow to fill the first time."),
    ("Where do I find my M3U link?",
     "In your provider's welcome email or account page.  Many Xtream providers also give an M3U link made from the same login."),
]
guide("m3u-playlist-lg-tv",
      title="How to add an M3U playlist or Xtream login to an LG TV",
      keywords=["m3u playlist lg tv", "how to add m3u to lg tv", "xtream codes lg tv", "iptv guide lg tv", "xmltv epg lg tv", "stalker portal lg tv"],
      desc="Add an IPTV subscription to an LG webOS TV: Xtream Codes login, M3U link or Stalker portal, plus how to get the TV guide (EPG) working.",
      card=("Add an M3U or Xtream login to an LG TV", "Your IPTV subscription and its guide, on webOS"),
      h1="Add an M3U playlist or Xtream login to an LG TV.",
      lead="LG TVs don't play IPTV links on their own.  You need a player app, your provider's login, and the guide to match.  Here's all three.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=M3U_FAQ, body=f"""
{callout("<b>Short answer.</b>  Install an IPTV player, then give it your provider's login.  In <a href=\"/tivibro/\">TiviBro</a>, scan the QR code on its first screen with your phone and paste your provider's whole link: it fills in the rest.", "#5b8cff")}

<h2>The three kinds of login</h2>
{table(["kind", "what your provider gives you", "the guide"], [
    ["<b>Xtream Codes</b>", "A server address, a username and a password", "Comes with it"],
    ["<b>M3U</b>", "One link, often ending in <code>.m3u</code> or with <code>get.php</code> in it", "A separate XMLTV link"],
    ["<b>Stalker portal</b>", "A portal address, tied to a MAC address", "Comes with it"],
])}

<h2>Add it in TiviBro</h2>
{steps([("Install TiviBro", "From the Homebrew Channel on a rooted TV, or LG's Developer Mode without root.  <a href=\"https://tivibro.app\" target=\"_blank\" rel=\"noopener\">tivibro.app</a> has both."),
        ("Scan the QR code", "The first screen shows one.  It opens a page on your phone, so you type on a real keyboard instead of the remote."),
        ("Paste the whole link", "Paste what your provider sent, as is.  An Xtream link with the username and password in it is split up for you."),
        ("Add the guide, if it's M3U", "Paste the XMLTV link too.  With Xtream and Stalker, the guide comes along by itself.")])}

<h2>When the guide is empty or wrong</h2>
<ul>
<li><b class="c-wh">No XMLTV link.</b>  An M3U link alone has no guide.  Ask your provider for one.</li>
<li><b class="c-wh">IDs that don't match.</b>  Each channel's <code>tvg-id</code> in the playlist has to match a channel in the guide.  When a few channels are blank, that's usually why.</li>
<li><b class="c-wh">Shows off by an hour or more.</b>  Check the TV's time zone and automatic time setting first.</li>
<li><b class="c-wh">Thousands of channels you'll never watch.</b>  TiviBro's web editor hides, sorts and renames them from a computer, as drafts you send to the TV when you're done.</li>
</ul>
{related([("/guides/best-iptv-player-lg-tv/", "Top 5 IPTV players for LG", "TiviBro and the best webOS apps"),
          ("/tivibro/faq/", "TiviBro FAQ", "Root, providers, backups, privacy"),
          ("https://tivibro.app", "tivibro.app", "Install TiviBro")])}
""")

# --- Ethernet not working
NOETH_FAQ = [
    ("Why does my LG TV say the wired connection is not connected?",
     "Most often a loose cable, a bad port on the router or switch, or a TV that needs a full power cycle.  If the cable is in a USB Ethernet adapter instead, webOS calls that <code>eth1</code> and doesn't show it as the wired connection at all."),
    ("Why does my LG TV keep dropping its wired connection?",
     "Try a different cable and router port, and reserve an address for the TV on the router.  Some mesh systems have had trouble with LG TVs, so check the router's firmware too."),
    ("Can I replace a dead Ethernet port on an LG TV?",
     "Not the port itself, short of a board repair.  On a rooted TV, a USB Ethernet adapter made the TV's <code>eth0</code> with <a href=\"/lg-usb-2-eth0/\">LG-USB-2-ETH0</a> takes over as the wired connection, and it's faster too."),
]
guide("lg-tv-ethernet-not-working",
      title="LG TV Ethernet not working? Fix \"wired connection not connected\"",
      keywords=["lg tv ethernet not working", "lg tv wired connection not connected", "lg tv wired lan cable disconnected", "lg tv ethernet keeps disconnecting", "lg tv not detecting ethernet", "lg tv usb ethernet not connected"],
      desc="LG TV's wired connection says not connected or keeps dropping?  The fixes in order, why a USB adapter shows as not connected, and how to replace a flaky port.",
      card=("LG TV Ethernet not working", "Not connected, keeps dropping, or a USB adapter it won't use"),
      h1="LG TV Ethernet not working?",
      lead="\"Not connected\", \"Wired LAN cable disconnected\", or a connection that comes and goes.  Here are the fixes in the order worth trying them.",
      accent="#3ddc97", og="/assets/og/lg-usb-2-eth0.png", faq=NOETH_FAQ, body=f"""
{callout("<b>Short answer.</b>  Check the cable and the port lights, then unplug the TV from the wall for a minute.  If the built-in port is flaky or dead, or you plugged in a USB adapter the TV won't use, a rooted TV can make that adapter its real wired connection with <a href=\"/lg-usb-2-eth0/\">LG-USB-2-ETH0</a>.", "#3ddc97")}

<h2>The fixes, in order</h2>
{steps([("Look at the lights", "The port on the router or switch should light up with the TV on.  No light, no link: swap the cable or the router port first."),
        ("Unplug the TV for a minute", "Turning it off with the remote isn't a full restart, because the TV keeps parts of itself running for a fast start.  Unplug it from the wall, wait a minute, plug it back in."),
        ("Restart the router", "Especially after a router or mesh change, or when other wired devices act up too."),
        ("Set the address by hand, or reserve one", "In the TV's network settings, edit the wired connection and set the IP, gateway and DNS yourself, or reserve an address for the TV on the router."),
        ("Reset the network settings", "As a last step before a factory reset, look in the TV's support or general settings for a network reset.")])}

<h2>Plugged in a USB Ethernet adapter, and it says not connected?</h2>
<p>That's expected.  webOS names a USB adapter <code>eth1</code>, but its settings and many apps only look at <code>eth0</code>, the built-in port.  So the adapter can be working while the TV says there's no wired connection, and some apps, like Paramount+, refuse to play over it.</p>
<p>On a rooted TV, <a href="/lg-usb-2-eth0/">LG-USB-2-ETH0</a> makes the adapter <code>eth0</code> and parks the built-in port as <code>eth2</code>.  Settings show the wired connection, apps use it, and you get about 250 to 330 Mbit/s instead of about 95.  If the adapter isn't detected at all, its chip may have no driver in your kernel: the app can fetch one built for it.</p>

<h2>A port that keeps dropping</h2>
<ul>
<li>A different, short cable rules out the cable.  Cat 5e is plenty for this port.</li>
<li>Plug straight into the router, not a powerline adapter or an old switch, to rule those out.</li>
<li>If it's still dropping and the TV is rooted, an adapter as <code>eth0</code> moves you off the built-in port for good.  See <a href="/guides/usb-ethernet-adapter-lg-tv/">which adapter to buy</a>.</li>
</ul>
{related([("/lg-usb-2-eth0/", "LG-USB-2-ETH0", "A USB adapter as the TV's eth0"),
          ("/guides/usb-ethernet-adapter-lg-tv/", "Which USB adapter to buy", "Chips with drivers, ones to skip"),
          ("/guides/lg-tv-ethernet-100mbps/", "Stuck at 100 Mbps?", "Why the port is slow")])}
""")

# --- Plex / Jellyfin buffering
PLEX_FAQ = [
    ("Why does Plex buffer on my LG TV but not on my computer?",
     "The LG's wired port is 100 Mbit/s, about 95 in practice, and a 4K remux can peak above that.  A computer with a gigabit port never hits the ceiling."),
    ("Is Wi-Fi better than Ethernet for Plex on an LG TV?",
     "It can be, on Wi-Fi 5 or 6 close to the router.  Test the same file both ways.  Wi-Fi is less steady, so it can buffer in different places."),
    ("How do I see a file's bitrate?",
     "In Plex, the file's info page shows it, and the server dashboard shows it while it plays.  In Jellyfin, turn on playback info while it plays."),
    ("Will Direct Play fix it?",
     "Direct Play stops the server from converting, which helps a weak server.  It doesn't make the TV's port any faster: a file above about 95 Mbit/s still needs a faster connection."),
]
guide("lg-tv-plex-4k-buffering",
      title="Plex or Jellyfin buffering on an LG TV? Blame the 100 Mbps port",
      keywords=["plex buffering lg tv", "jellyfin buffering lg tv", "lg tv 4k remux buffering", "plex lg tv ethernet slow", "lg tv direct play buffering", "lg tv bitrate limit"],
      desc="4K remuxes buffer on LG TVs over Ethernet because the port tops out near 95 Mbit/s.  How to check the bitrate, and the fixes, up to about 300 Mbit/s wired.",
      card=("Plex or Jellyfin buffering on an LG TV", "4K remuxes vs a 100 Mbps port, and the fixes"),
      h1="Plex or Jellyfin buffering on an LG TV?",
      lead="The file plays fine everywhere else.  On the LG, over a cable, it stutters at the same busy scenes.  That's usually not Plex or Jellyfin.  It's the port.",
      accent="#3ddc97", og="/assets/og/lg-usb-2-eth0.png", faq=PLEX_FAQ, body=f"""
{callout("<b>Short answer.</b>  LG's wired port carries about 95 Mbit/s, and 4K remuxes can peak above that.  Try strong Wi-Fi, or play a lower-bitrate version.  On a rooted TV, a USB Ethernet adapter made the TV's <code>eth0</code> with <a href=\"/lg-usb-2-eth0/\">LG-USB-2-ETH0</a> gives it about 250 to 330 Mbit/s.", "#3ddc97")}

<h2>Is it the port?</h2>
<p>Look at the file's bitrate.  An average near or over 80 Mbit/s will hit the port's ceiling in busy scenes, because peaks run well above the average.  Signs it's the port:</p>
<ul>
<li>It buffers at the same scenes every time, and only on big files.</li>
<li>The server isn't converting (Direct Play), and its CPU is quiet.</li>
<li>A lower-bitrate version of the same movie plays fine.</li>
</ul>

<h2>What needs what</h2>
{table(["what you're playing", "typical bitrate"], [
    ["Netflix, YouTube and other 4K streaming", "about 15 to 25 Mbit/s"],
    ["1080p Blu-ray remux", "about 20 to 40 Mbit/s"],
    ["4K Blu-ray remux", "about 50 to 80 Mbit/s on average, peaks past 100"],
    ["Built-in LG port", "about 95 Mbit/s, the ceiling"],
    ["USB adapter as <code>eth0</code>, USB 2.0", "about 250 to 330 Mbit/s"],
])}

<h2>The fixes</h2>
<ul>
<li><b class="c-wh">Wi-Fi.</b>  A strong Wi-Fi 5 or 6 signal can beat the port.  Test the same file both ways.</li>
<li><b class="c-wh">A smaller version.</b>  Keep a 4K encode at a lower bitrate for this TV, or let the server convert, if it's strong enough.</li>
<li><b class="c-wh">Sound the TV can't play.</b>  DTS on 2020 to 2022 LG models makes the server convert the stream.  Pick another audio track.</li>
<li><b class="c-wh">A faster wired connection, on a rooted TV.</b>  <a href="/lg-usb-2-eth0/">LG-USB-2-ETH0</a> makes a USB adapter the TV's <code>eth0</code>, so Plex, Jellyfin and every other app use it.  Measured on TVs from a 2020 UN7300 to a 2026 G6.</li>
</ul>
{related([("/lg-usb-2-eth0/", "LG-USB-2-ETH0", "About 300 Mbit/s wired on a rooted TV"),
          ("/guides/lg-tv-ethernet-100mbps/", "Stuck at 100 Mbps?", "Why the port is slow"),
          ("/guides/usb-ethernet-adapter-lg-tv/", "Which USB adapter to buy", "Chips with drivers, ones to skip")])}
""")

# --- update pop-up
POP_FAQ = [
    ("How do I stop my LG TV asking to update?",
     "Turn off automatic updates under Support and Software Update.  A prompt for an update the TV already found can keep coming back.  Blocking LG's update servers on your router stops new checks, and on a rooted TV <a href=\"/fw-block/\">FW Block</a> clears the waiting one."),
    ("My LG TV updated with automatic updates off.  How?",
     "Turning off automatic updates doesn't close every path.  An update can still come through a Remote Support session or a paired phone app.  FW Block closes both on a rooted TV."),
    ("Is it safe to skip LG updates?",
     "Updates bring fixes and app support, so on a TV you don't plan to root, staying current is reasonable.  On a rooted TV, an update can remove root for good, which is why people block them."),
]
guide("lg-tv-update-notification",
      title="Stop the LG TV software update pop-up (and surprise updates)",
      keywords=["lg tv software update notification", "stop lg tv update popup", "lg tv keeps asking to update", "lg tv updated by itself", "lg tv automatic update off still updating"],
      desc="Turn off LG TV's update prompts, why the pop-up comes back with automatic updates off, how TVs still update anyway, and how a rooted TV stops all of it.",
      card=("Stop the LG TV update pop-up", "Prompts that come back, and updates that happen anyway"),
      h1="Stop the LG TV update pop-up.",
      lead="Automatic updates are off, and the TV still asks.  Or worse, it updated anyway.  Here's why both happen, and how to stop them.",
      accent="#ff2d55", og="/assets/og/fw-block.png", faq=POP_FAQ, body=f"""
{callout("<b>Short answer.</b>  Turn off automatic updates, and block LG's update servers on your router.  On a rooted TV, <a href=\"/fw-block/\">FW Block</a> does it all with one switch: it turns off the check, deletes an update the TV already found so the prompt goes away, and cancels a download that starts anyway.", "#ff2d55")}

<h2>Why the prompt comes back</h2>
<p>Turning off automatic updates stops the install, not always the check.  Once the TV has found an update, it can keep reminding you about it.  To stop the reminders, the TV has to stop checking, or forget what it found.</p>

<h2>Stop it on any TV</h2>
{steps([("Turn off automatic updates", "Settings, then Support, then Software Update."),
        ("Block the servers", "Add LG's update servers to Pi-hole, AdGuard Home or your router's DNS blocklist.  The full list is in <a href=\"/guides/block-lg-tv-updates/\">Block LG TV firmware updates</a>."),
        ("Restart the TV", "Unplug it for a minute so it starts fresh with the block in place.")])}

<h2>How a TV updates anyway</h2>
<ul>
<li><b class="c-wh">A server DNS can't block.</b>  The updater also reaches one by IP address, <code>156.147.69.32</code>.</li>
<li><b class="c-wh">LG Remote Support.</b>  A support session can hand the updater a download directly.</li>
<li><b class="c-wh">A paired phone app</b> can push an update from the phone, past every server block.</li>
</ul>

<h2>On a rooted TV: FW Block</h2>
<p><a href="/fw-block/">FW Block</a> is one switch in a Homebrew Channel app.  It blocks all six update servers and the IP address, blocks Remote Support, takes the update calls away from phone apps while casting and the phone remote keep working, clears an update already found, and cancels a download within 30 seconds with a notice on the TV.  It checks everything every 10 minutes and at every start.</p>
{related([("/fw-block/", "FW Block", "Block LG firmware updates from one switch"),
          ("/guides/block-lg-tv-updates/", "Block LG TV firmware updates", "Every layer, router to TV"),
          ("/guides/root-lg-tv-2026/", "Rooting an LG TV in 2026", "Which firmware is still rootable")])}
""")

# --- what to do with a rooted TV
ROOTED_FAQ = [
    ("Is rooting an LG TV worth it?",
     "If you want anything on this page, yes, and many TVs are only rootable on older firmware, so the chance can close.  If you only watch the built-in apps, there's little to gain."),
    ("Does a rooted TV still get LG's apps?",
     "Yes.  Netflix, YouTube and LG's store keep working.  Rooting adds the Homebrew Channel next to them."),
    ("Can I undo root?",
     "Most of what these apps add can be removed from the apps themselves.  A firmware update usually removes root too, but current firmware can't be rooted again."),
]
guide("what-to-do-with-rooted-lg-tv",
      title="What can you do with a rooted LG TV? 10 useful things",
      keywords=["rooted lg tv what can you do", "is rooting lg tv worth it", "lg tv root benefits", "webos homebrew apps", "things to do with rooted lg tv"],
      desc="What rooting an LG webOS TV gets you: faster Ethernet, blocked updates, Linux packages with Entware, Tailscale, file sharing, downloads, SSH and more.",
      card=("What to do with a rooted LG TV", "Ten things rooting gets you"),
      h1="What can you do with a rooted LG TV?",
      lead="Rooting gets you the Homebrew Channel and a root shell.  Here's what people actually do with them, and the app for each.",
      accent="#ff3ea5", og="/assets/og/webos-entware-installer.png", faq=ROOTED_FAQ, body=f"""
{callout("<b>Short answer.</b>  Homebrew apps, SSH, a faster wired connection, blocked updates, and a whole Linux toolbox.  <a href=\"/webos-entware-installer/\">Entware</a> is the toolbox: over 1,100 packages and one-press add-ons like Tailscale, Samba, Syncthing and Transmission, all from a TV app.", "#3d9bff")}

<h2>Ten things</h2>
<ol>
<li><b class="c-wh">Block firmware updates</b>, so an update can't take root away.  <a href="/fw-block/">FW Block</a>.</li>
<li><b class="c-wh">Get about three times faster wired internet</b> with a USB adapter as the TV's <code>eth0</code>.  <a href="/lg-usb-2-eth0/">LG-USB-2-ETH0</a>.</li>
<li><b class="c-wh">Install a real Linux toolbox</b>: htop, tmux, git, Python, ffmpeg and over 1,100 more.  <a href="/webos-entware-installer/">Entware</a>.</li>
<li><b class="c-wh">Reach the TV from anywhere</b> with Tailscale.  <a href="/guides/tailscale-lg-tv/">Tailscale on an LG TV</a>.</li>
<li><b class="c-wh">Share files</b> with Windows and Mac, and manage them from your phone.  <a href="/guides/lg-tv-file-sharing-samba/">Samba, File Browser and DLNA</a>.</li>
<li><b class="c-wh">Download straight to the TV</b> with Transmission, aria2 or yt-dlp.  <a href="/guides/download-to-lg-tv/">Downloads on an LG TV</a>.</li>
<li><b class="c-wh">Keep folders in sync</b> with your phone and computers through Syncthing, an Entware add-on.</li>
<li><b class="c-wh">Log in over SSH as root</b>, and fix it from the remote when it breaks.  <a href="/ssh-doctor/">SSH Doctor</a>.</li>
<li><b class="c-wh">Install homebrew apps</b> from the Homebrew Channel and its repositories, like <a href="/tivibro/">TiviBro</a> for IPTV.  <a href="/guides/homebrew-channel-repository/">Adding a repository</a>.</li>
<li><b class="c-wh">Script the TV itself</b>: inputs, volume, apps and notifications, through <code>luna-send</code>.  <a href="/luna-atlas/">Luna Atlas</a>.</li>
</ol>

<h2>Where to start</h2>
<p>Check your firmware at <a href="https://cani.rootmy.tv/" target="_blank" rel="noopener">cani.rootmy.tv</a> and follow the <a href="/install/">install guide</a>.  Block updates first, then add <code>https://ohmybahgosh.dev/repo</code> to the Homebrew Channel for everything else on this list.</p>
{related([("/webos-entware-installer/", "Entware", "Linux packages and add-ons"),
          ("/guides/root-lg-tv-2026/", "Rooting an LG TV in 2026", "Which firmware is still rootable"),
          ("/install/", "Install guide", "Root, Homebrew Channel, the repo")])}
""")

# --- downloads on the TV
DL_FAQ = [
    ("Where do downloads go?",
     "Transmission saves to <code>/opt/files/Downloads</code>.  With yt-dlp and aria2, you choose: somewhere in <code>/opt/files</code>, or a USB drive under <code>/opt/files/USB</code>."),
    ("Can I watch what I downloaded on the TV?",
     "Yes.  Save to a USB drive and open it in the TV's own media player, or play it on other devices with Entware's DLNA add-on."),
    ("Does Transmission keep running when the TV is off?",
     "Count on it only while the TV is on.  In standby, webOS stops most of what runs on it, so leave big downloads for when the TV is in use."),
]
guide("download-to-lg-tv",
      title="Download straight to an LG TV: Transmission, aria2 and yt-dlp",
      keywords=["transmission lg tv", "torrent client lg tv webos", "yt-dlp lg tv", "download manager lg tv", "download to lg tv usb", "aria2 webos"],
      desc="Download files straight to a rooted LG webOS TV: Transmission with a web page and a watch folder, plus aria2 and yt-dlp, all from Entware.",
      card=("Downloads on an LG TV", "Transmission, aria2 and yt-dlp on a rooted TV"),
      h1="Download straight to an LG TV.",
      lead="No computer in the middle.  On a rooted LG TV, Entware gives you a torrent client with a web page, a download manager and yt-dlp.",
      accent="#ff3ea5", og="/assets/og/webos-entware-installer.png", faq=DL_FAQ, body=f"""
{callout("<b>Short answer.</b>  Install <a href=\"/webos-entware-installer/\">Entware</a> on a rooted TV, then press <b>Transmission</b> in its Add-ons.  You get a web page at <code>http://&lt;TV IP&gt;:9091</code> and downloads in <code>/opt/files/Downloads</code>.  aria2 and yt-dlp are one install each.", "#3d9bff")}

<h2>Transmission</h2>
<p>The Transmission add-on sets it up for webOS: a password made on the TV, downloads saved to <code>/opt/files/Downloads</code>, and a <code>Downloads/Watch</code> folder where a dropped torrent file starts by itself.  Open the web page from your phone or computer, with the address and password from the TV app's Add-ons.</p>

<h2>yt-dlp and aria2</h2>
<p>From the TV app's Packages, or over SSH:</p>
<div class="code"><pre><span class="pr">$ </span>opkg install yt-dlp aria2</pre></div>
<p>Then save where you'll watch it, like a USB drive:</p>
<div class="code"><pre><span class="pr">$ </span>yt-dlp -P /opt/files/USB/&lt;drive&gt; &lt;video link&gt;
<span class="pr">$ </span>aria2c -d /opt/files/Downloads &lt;file link&gt;</pre></div>

<h2>Watch it</h2>
<ul>
<li>On a USB drive, the TV's own media player finds it.</li>
<li>With Entware's <b class="c-wh">DLNA</b> add-on, other TVs, consoles and VLC can play it too.</li>
<li>Add <b class="c-wh">File Browser</b> to grab files from your phone, or <a href="/guides/tailscale-lg-tv/">Tailscale</a> to reach them away from home.</li>
</ul>
<p class="dim" style="font-size:14px">Only download what you have the right to.</p>
{related([("/webos-entware-installer/", "Entware", "Linux packages and add-ons"),
          ("/guides/lg-tv-file-sharing-samba/", "File sharing on an LG TV", "Samba, File Browser and DLNA"),
          ("/guides/what-to-do-with-rooted-lg-tv/", "What to do with a rooted TV", "Ten things rooting gets you")])}
""")

# --- Wi-Fi vs Ethernet
WIFI_FAQ = [
    ("Is Wi-Fi faster than Ethernet on an LG TV?",
     "Often, yes.  The built-in port is 100 Mbit/s, about 95 in practice, and a strong Wi-Fi 5 or 6 signal can beat that.  A cable is steadier, though."),
    ("Which should I use for 4K streaming?",
     "Netflix and the other big apps need about 15 to 25 Mbit/s for 4K, so either works.  For 4K remuxes from Plex or Jellyfin, Wi-Fi can beat the port, and a USB adapter as <code>eth0</code> beats both."),
    ("Can I use Wi-Fi and Ethernet at the same time?",
     "webOS uses one for traffic, and the cable wins when it's connected.  On a rooted TV, LG-USB-2-ETH0 can keep Wi-Fi up next to a USB adapter, for waking the TV over the network."),
]
guide("lg-tv-wifi-vs-ethernet",
      title="LG TV: is Wi-Fi or Ethernet better? (Often Wi-Fi, here's why)",
      keywords=["lg tv wifi vs ethernet", "lg tv wifi faster than ethernet", "should i use ethernet for lg tv", "lg tv ethernet or wifi for streaming", "lg oled wifi or ethernet"],
      desc="On an LG TV, Wi-Fi is often faster than the 100 Mbit/s Ethernet port, but less steady.  How to test both, which to use, and how a rooted TV gets both.",
      card=("Wi-Fi or Ethernet on an LG TV?", "Why Wi-Fi often wins, and when a cable still matters"),
      h1="Wi-Fi or Ethernet on an LG TV?",
      lead="On most devices a cable is the easy answer.  LG TVs are different: the port is slower than good Wi-Fi.",
      accent="#3ddc97", og="/assets/og/lg-usb-2-eth0.png", faq=WIFI_FAQ, body=f"""
{callout("<b>Short answer.</b>  For regular streaming, either works.  For big files, strong Wi-Fi often beats the 100 Mbit/s port, but a cable is steadier.  On a rooted TV, <a href=\"/lg-usb-2-eth0/\">LG-USB-2-ETH0</a> gives you both: a USB adapter as the wired connection at about 250 to 330 Mbit/s.", "#3ddc97")}

<h2>The numbers</h2>
{table(["connection", "real speed on the TV"], [
    ["Built-in Ethernet port", "about 95 Mbit/s, every LG model measured"],
    ["Wi-Fi 5 or 6, same room as the router", "often 200 Mbit/s or more"],
    ["Wi-Fi through walls or floors", "anywhere from great to unwatchable"],
    ["USB adapter as <code>eth0</code>, rooted TV", "about 250 to 330 Mbit/s"],
])}

<h2>Test your own TV</h2>
{steps([("Open the web browser", "Go to a speed test site like fast.com on the TV."),
        ("Test on Wi-Fi, then on the cable", "Same time of day, same spot.  Run each two or three times."),
        ("Watch for steadiness, not just the top number", "Wi-Fi that swings from 300 to 40 buffers more than a cable that sits at 95.")])}

<h2>Which to pick</h2>
<ul>
<li><b class="c-wh">Netflix, YouTube, Disney+ and IPTV:</b> a cable.  95 Mbit/s is plenty, and it never drops.</li>
<li><b class="c-wh">4K remuxes from Plex or Jellyfin:</b> Wi-Fi if it's strong and steady, or see <a href="/guides/lg-tv-plex-4k-buffering/">Plex buffering on an LG TV</a>.</li>
<li><b class="c-wh">Rooted TV:</b> a USB adapter as <code>eth0</code> is faster than both.  <a href="/lg-usb-2-eth0/">LG-USB-2-ETH0</a>.</li>
</ul>
{related([("/lg-usb-2-eth0/", "LG-USB-2-ETH0", "A USB adapter as the TV's eth0"),
          ("/guides/lg-tv-ethernet-100mbps/", "Stuck at 100 Mbps?", "Why the port is slow"),
          ("/guides/usb-ethernet-adapter-lg-tv/", "Which USB adapter to buy", "Chips with drivers, ones to skip")])}
""")

# --- IPTV buffering
IPTVBUF_FAQ = [
    ("Why does IPTV buffer on my LG TV?",
     "Usually the provider, at busy times like live sports.  If other devices buffer on the same channel, it's them.  If only the TV does, it's the TV's connection."),
    ("How much speed does IPTV need?",
     "About 5 to 10 Mbit/s for HD and 25 for 4K, per stream.  The TV's 100 Mbit/s port is plenty, as long as it's steady."),
    ("Does a different IPTV app fix buffering?",
     "Sometimes.  A player that handles the stream better can ride out short hiccups, but no app fixes a provider that's out of capacity."),
]
guide("iptv-buffering-lg-tv",
      title="Why does IPTV keep buffering on my LG TV? The fixes, in order",
      keywords=["iptv buffering lg tv", "iptv freezing lg tv", "iptv keeps stopping lg tv", "fix iptv buffering lg webos", "iptv lag lg tv"],
      desc="IPTV buffering or freezing on an LG TV?  How to tell if it's your provider or your TV, the fixes in order, and the setup that buffers least.",
      card=("IPTV buffering on an LG TV", "Provider or TV?  How to tell, and the fixes"),
      h1="Why does IPTV keep buffering on my LG TV?",
      lead="First find out whose fault it is.  Most of the time it isn't the TV.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=IPTVBUF_FAQ, body=f"""
{callout("<b>Short answer.</b>  If the same channel buffers on your phone too, it's the provider.  If only the TV buffers, use a cable or move closer to the router, and try another channel and server.  <a href=\"/tivibro/\">TiviBro</a> is a free webOS player that's easy to try next to the one you have.", "#5b8cff")}

<h2>Provider or TV?</h2>
{table(["what you see", "likely cause"], [
    ["Buffers on every device, mostly at night or during games", "The provider's servers are full"],
    ["One channel buffers, others are fine", "That channel's source"],
    ["Only the TV buffers", "The TV's connection"],
    ["Fine for a minute, then stops", "Unsteady Wi-Fi, or the provider dropping long streams"],
])}

<h2>The fixes, in order</h2>
{steps([("Try the same channel on your phone", "Same network, same time.  If it buffers there too, the rest of this list won't help: talk to your provider."),
        ("Use a cable, or move the router closer", "IPTV needs a steady stream more than a fast one.  A cable at 95 Mbit/s beats Wi-Fi that drops in and out."),
        ("Restart the TV and router", "Unplug the TV for a minute: turning it off with the remote isn't a full restart."),
        ("Try another server or a lower quality", "Many providers offer backup servers or SD and HD versions of busy channels."),
        ("Try another player", "Each player handles streams a little differently.  <a href=\"/tivibro/\">TiviBro</a> is free, so it costs nothing to compare.")])}

<h2>On a rooted TV</h2>
<p>The built-in port is enough for IPTV, but if it's flaky, <a href="/lg-usb-2-eth0/">LG-USB-2-ETH0</a> makes a USB Ethernet adapter the TV's wired connection instead.  See <a href="/guides/lg-tv-ethernet-not-working/">LG TV Ethernet not working</a>.</p>
{related([("/guides/best-iptv-player-lg-tv/", "Top 5 IPTV players for LG", "TiviBro and the best webOS apps"),
          ("/guides/m3u-playlist-lg-tv/", "Add an M3U playlist to an LG TV", "Xtream, M3U and the guide"),
          ("/tivibro/", "TiviBro", "Free IPTV player for webOS")])}
""")

# --- IPTV without root
DEVMODE_FAQ = [
    ("Do I need to root my LG TV for an IPTV app?",
     "No.  Players in LG's store need nothing.  Homebrew apps like TiviBro also install in LG's Developer Mode, without root."),
    ("Does Developer Mode expire?",
     "Yes.  The Developer Mode app shows a timer, and when it runs out, apps installed that way stop opening until you extend it.  On a rooted TV there's no timer."),
    ("Is Developer Mode safe?",
     "It's LG's own tool for app developers, from LG's store.  It doesn't change the TV's firmware."),
]
guide("iptv-lg-tv-without-root",
      title="IPTV on an LG TV without root: install TiviBro in Developer Mode",
      keywords=["lg tv developer mode iptv", "install ipk lg tv without root", "lg tv sideload app without root", "webos dev mode install app", "tivibro developer mode"],
      desc="No root needed: install TiviBro, a free IPTV player, on an LG webOS TV with LG's Developer Mode.  What you need, the steps, and the Developer Mode timer.",
      card=("IPTV on an LG TV without root", "Install TiviBro with LG's Developer Mode"),
      h1="IPTV on an LG TV, without root.",
      lead="Your firmware can't be rooted?  You can still run homebrew apps with LG's own Developer Mode.  Here's how, with TiviBro.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=DEVMODE_FAQ, body=f"""
{callout("<b>Short answer.</b>  Install LG's <b>Developer Mode</b> app from the LG store, sign in with a free LG developer account, and install <a href=\"/tivibro/\">TiviBro</a> from a computer.  The steps for TiviBro are on <a href=\"https://tivibro.app\" target=\"_blank\" rel=\"noopener\">tivibro.app</a>.", "#5b8cff")}

<h2>What you need</h2>
<ul>
<li>An LG TV on webOS 4 or newer.</li>
<li>A free account on LG's webOS TV developer site.</li>
<li>A computer on the same network, with webOS Dev Manager or LG's command-line tools.</li>
</ul>

<h2>The steps</h2>
{steps([("Install Developer Mode", "Search the LG store for <b>Developer Mode</b>, install it, and sign in with your developer account."),
        ("Turn it on", "Turn on <b>Dev Mode Status</b>.  The TV restarts.  Open the app again and turn on <b>Key Server</b>."),
        ("Connect from your computer", "In webOS Dev Manager, add the TV by its IP address and the passphrase the Developer Mode app shows."),
        ("Install TiviBro", "Download the latest <code>.ipk</code> from <a href=\"https://tivibro.app\" target=\"_blank\" rel=\"noopener\">tivibro.app</a> and install it from Dev Manager.  It shows up in the TV's app list.")])}

<h2>The timer</h2>
<p>Developer Mode runs on a timer, shown in its app.  Open the app and extend it before it runs out, or apps installed this way stop opening until you do.  On a rooted TV there's no timer, and the Homebrew Channel installs and updates TiviBro from the TV: see <a href="/guides/root-lg-tv-2026/">rooting an LG TV in 2026</a>.</p>
{related([("https://tivibro.app", "tivibro.app", "Install TiviBro"),
          ("/guides/best-iptv-player-lg-tv/", "Top 5 IPTV players for LG", "TiviBro and the best webOS apps"),
          ("/tivibro/faq/", "TiviBro FAQ", "Root, providers, backups, privacy")])}
""")

# --- does an update remove root
UPROOT_FAQ = [
    ("Will a firmware update remove root on my LG TV?",
     "Usually, yes.  Updates patch the holes rooting tools use, and once a TV is on patched firmware there's no known way to root it again."),
    ("What happens to my homebrew apps after an update?",
     "Apps that don't need root, like TiviBro, keep working.  Apps that need root, like LG-USB-2-ETH0, Entware and SSH Doctor, stop working until the TV is rooted again, which may not be possible."),
    ("Can I roll back LG firmware?",
     "Not in any normal way.  LG doesn't offer downgrades, so blocking updates beforehand is the only real protection."),
]
guide("lg-tv-update-remove-root",
      title="Will an LG TV firmware update remove root? (Yes. Block it.)",
      keywords=["lg tv update remove root", "lg tv lost root after update", "webos update unroot", "lg firmware downgrade", "keep root lg tv"],
      desc="A firmware update can remove root from an LG TV for good, and LG doesn't allow downgrades.  What breaks, what keeps working, and how to block updates.",
      card=("Will an update remove root?", "What breaks, and how to keep root"),
      h1="Will a firmware update remove root?",
      lead="Short version: usually, and you can't go back.  Here's what breaks, what keeps working, and how to make sure it doesn't happen.",
      accent="#ff2d55", og="/assets/og/fw-block.png", faq=UPROOT_FAQ, body=f"""
{callout("<b>Short answer.</b>  Usually yes, and patched firmware can't be rooted again.  Turn on <a href=\"/fw-block/\">FW Block</a> as soon as your TV is rooted: one switch blocks the update check, every LG update server, Remote Support and phone app updates.", "#ff2d55")}

<h2>Why updates remove root</h2>
<p>Rooting tools use security holes in LG's software.  Updates close them, and a fresh firmware image wipes the changes that gave you root.  Since LG doesn't offer downgrades, a TV that updates to patched firmware stays that way.</p>

<h2>What breaks</h2>
{table(["app", "after an update that removes root"], [
    ["<a href=\"/tivibro/\">TiviBro</a>", "Keeps working.  It doesn't need root."],
    ["<a href=\"/lg-usb-2-eth0/\">LG-USB-2-ETH0</a>", "Stops.  The TV goes back to the built-in port."],
    ["<a href=\"/webos-entware-installer/\">Entware</a>", "Stops, with every add-on."],
    ["<a href=\"/ssh-doctor/\">SSH Doctor</a>", "Stops, and so does SSH as root."],
])}

<h2>How updates slip through</h2>
<ul>
<li>Turning off automatic updates in settings doesn't stop every check.</li>
<li>The Homebrew Channel's <b class="c-wh">Block system updates</b> covers four servers.  The updater knows six, plus one IP address.</li>
<li>LG Remote Support and paired phone apps can push an update past server blocks.</li>
</ul>
<p><a href="/fw-block/">FW Block</a> closes all of them and checks every 10 minutes.  If you already run LG-USB-2-ETH0, its <b class="c-wh">Block updates harder</b> does the same.  The details are in <a href="/guides/block-lg-tv-updates/">Block LG TV firmware updates</a>.</p>
{related([("/fw-block/", "FW Block", "Block LG firmware updates from one switch"),
          ("/guides/block-lg-tv-updates/", "Block LG TV firmware updates", "Every layer, router to TV"),
          ("/guides/root-lg-tv-2026/", "Rooting an LG TV in 2026", "Which firmware is still rootable")])}
""")

# --- firmware version
FWVER_FAQ = [
    ("Where do I find my LG TV's firmware version?",
     "Settings, then Support, then Software Update.  The version is at the top, like 33.22.65."),
    ("What's the difference between the webOS version and the firmware version?",
     "webOS is the platform, like webOS 24.  The firmware version is the exact build on top of it, and that's what decides whether a TV can be rooted."),
    ("Will checking for updates install one?",
     "Opening the Software Update page can start a check.  If you want to keep your current firmware, block updates on your router first."),
]
guide("lg-tv-firmware-version",
      title="How to check your LG TV firmware version (and if it can be rooted)",
      keywords=["lg tv firmware version", "check lg tv software version", "lg tv webos version", "what firmware is my lg tv", "lg tv firmware root check"],
      desc="Find your LG TV's firmware and webOS version, what the numbers mean, how to check if it can be rooted, and how to keep it from updating.",
      card=("Check your LG TV firmware version", "Find it, read it, and check if it can be rooted"),
      h1="Check your LG TV firmware version.",
      lead="Whether a TV can be rooted comes down to this one number.  Here's where to find it, and what to do with it.",
      accent="#ff2d55", og="/assets/og/fw-block.png", faq=FWVER_FAQ, body=f"""
{callout("<b>Short answer.</b>  Settings, then Support, then Software Update.  Check that version at <a href=\"https://cani.rootmy.tv/\" target=\"_blank\" rel=\"noopener\">cani.rootmy.tv</a>.  If it can be rooted, keep it that way: block updates first, and turn on <a href=\"/fw-block/\">FW Block</a> once rooted.", "#ff2d55")}

<h2>Find it</h2>
{steps([("Open Settings", "Press the gear button on the remote, then <b>All settings</b>."),
        ("Go to Support", "Then <b>Software Update</b>, or <b>TV Information</b> on some models."),
        ("Write down the version", "It looks like <code>33.22.65</code>.  TV Information also shows the model number and webOS version.")])}

<h2>Before you look: block updates</h2>
<p>Opening the Software Update page can start a check, and a TV with automatic updates on may install what it finds.  If your firmware might be rootable, add LG's update servers to your router's blocklist first.  The list is in <a href="/guides/block-lg-tv-updates/">Block LG TV firmware updates</a>.</p>

<h2>Can it be rooted?</h2>
<p>Enter the version at <a href="https://cani.rootmy.tv/" target="_blank" rel="noopener">cani.rootmy.tv</a>.  webOS 26 builds from before October 10, 2026 still root, and later ones don't: <a href="/guides/root-lg-tv-2026/">rooting an LG TV in 2026</a> has the details by model.</p>
{related([("/fw-block/", "FW Block", "Keep a rooted TV on its firmware"),
          ("/guides/root-lg-tv-2026/", "Rooting an LG TV in 2026", "Which firmware is still rootable"),
          ("/install/", "Install guide", "Root, Homebrew Channel, the repo")])}
""")

# --- is rooting safe
SAFE_FAQ = [
    ("Can rooting brick my LG TV?",
     "The common rooting tools don't touch the firmware itself, and a bricked TV from rooting alone is rare.  Running commands as root without knowing what they do is the bigger risk."),
    ("Does rooting void the warranty?",
     "That's between you and LG, and it can vary by country.  Rooting is done at your own risk."),
    ("Is a rooted TV less secure?",
     "It can be, if SSH or telnet is open to the internet or still on the default password.  Keep them on your home network only, and use a key."),
]
guide("is-rooting-lg-tv-safe",
      title="Is rooting an LG TV safe? The real risks, and how to avoid them",
      keywords=["is rooting lg tv safe", "rooting lg tv risks", "can rooting brick lg tv", "rooted lg tv security", "rooting lg tv warranty"],
      desc="Is rooting an LG webOS TV safe?  The real risks (updates, open SSH, default passwords, bad commands), the overblown ones, and how to keep a rooted TV safe.",
      card=("Is rooting an LG TV safe?", "The real risks, and how to avoid them"),
      h1="Is rooting an LG TV safe?",
      lead="Mostly, if you treat the TV like the Linux computer it is.  Here are the risks that matter and the ones that don't.",
      accent="#2dd4bf", og="/assets/og/ssh-doctor.png", faq=SAFE_FAQ, body=f"""
{callout("<b>Short answer.</b>  For most people, yes.  The real risks are an update taking root away and SSH left open with the default password.  <a href=\"/fw-block/\">FW Block</a> handles the first, and <a href=\"/ssh-doctor/\">SSH Doctor</a> sets up a key, a new password and warns if your router forwards SSH to the internet.", "#2dd4bf")}

<h2>The real risks</h2>
{table(["risk", "what to do"], [
    ["An update removes root for good", "Block updates as soon as you root.  <a href=\"/fw-block/\">FW Block</a>."],
    ["SSH or telnet on the default password", "Set up a key, change the password.  <a href=\"/ssh-doctor/\">SSH Doctor</a>."],
    ["SSH open to the internet", "No port forwards to the TV.  SSH Doctor checks the router for them."],
    ["A command run as root that breaks something", "Copy commands only from sources you trust, and read them first."],
])}

<h2>The overblown ones</h2>
<ul>
<li><b class="c-wh">Bricking.</b>  The common rooting tools don't rewrite the firmware.  Bricks come from flashing things, not from rooting.</li>
<li><b class="c-wh">Losing LG's apps.</b>  Netflix, YouTube and the store keep working on a rooted TV.</li>
</ul>

<h2>A safe setup in four steps</h2>
{steps([("Block updates", "<a href=\"/fw-block/\">FW Block</a>, right after rooting."),
        ("Lock down SSH", "<a href=\"/ssh-doctor/\">SSH Doctor</a>: a key, your own password, no port forwards."),
        ("Keep telnet on, but home only", "It's your way back in if SSH ever breaks."),
        ("Install from sources you trust", "Like the Homebrew Channel's default list and <code>https://ohmybahgosh.dev/repo</code>.")])}
{related([("/ssh-doctor/", "SSH Doctor", "Fix and lock down SSH from the TV"),
          ("/fw-block/", "FW Block", "Block LG firmware updates"),
          ("/guides/what-to-do-with-rooted-lg-tv/", "What to do with a rooted TV", "Ten things rooting gets you")])}
""")

# --- opkg packages
OPKG_FAQ = [
    ("Can I install Linux packages on an LG TV?",
     "On a rooted TV, yes.  Entware adds <code>opkg</code> and over 1,100 packages, installed to the TV's app storage."),
    ("Does it fill up the TV?",
     "Entware itself is about 50 MB.  The TV app shows each package's size and the free space before you install."),
    ("Does it survive a reboot?",
     "Yes.  A Homebrew Channel boot script mounts it at every start."),
]
guide("install-linux-packages-lg-tv",
      title="Install Linux packages on an LG TV: opkg, htop, Python and more",
      keywords=["opkg lg tv", "install packages webos", "htop lg tv", "python on lg tv", "linux commands lg tv", "entware webos"],
      desc="Install Linux command line packages on a rooted LG webOS TV with Entware and opkg: htop, tmux, git, Python, ffmpeg and over 1,100 more, from the remote or SSH.",
      card=("Linux packages on an LG TV", "opkg, htop, Python and 1,100 more"),
      h1="Install Linux packages on an LG TV.",
      lead="webOS is Linux, but it ships with almost no tools.  Entware fills the gap, from a TV app or over SSH.",
      accent="#ff3ea5", og="/assets/og/webos-entware-installer.png", faq=OPKG_FAQ, body=f"""
{callout("<b>Short answer.</b>  Install <a href=\"/webos-entware-installer/\">Entware</a> from <code>https://ohmybahgosh.dev/repo</code> on a rooted TV.  Then browse and install packages from its TV app, or run <code>opkg install htop</code> over SSH.", "#3d9bff")}

<h2>From the remote</h2>
<p>The Entware TV app's <b class="c-wh">Packages</b> screen lists every package by category, with a one-line description, its size, what else it pulls in and the free space left.  <b class="c-wh">Start here</b> has the popular ones: htop, mc, rclone, ncdu, tmux, aria2, fzf, zsh, ffmpeg, yt-dlp, micro and nmap.</p>

<h2>Over SSH</h2>
<div class="code"><pre><span class="pr">$ </span>opkg update
<span class="pr">$ </span>opkg list | grep -i python
<span class="pr">$ </span>opkg install htop tmux git</pre></div>
<p>Entware also adds <code>ent</code>, a helper for searching and checking packages with Tab completion, and a bash shell.  <code>opkg</code> itself is Entware's own, untouched.</p>

<h2>32-bit or 64-bit</h2>
<p>Every LG TV runs 32-bit apps, but Entware brings its own libraries, so only the kernel matters.  The installer checks and picks the faster 64-bit build when the kernel is 64-bit, after a test run on the TV.</p>

<h2>Add-ons, set up for you</h2>
<p>Some packages need more than an install to work on webOS.  Entware's 25 add-ons do that part: Tailscale, Samba, File Browser, a DLNA server, Transmission, Syncthing, Python, git and more.</p>
{related([("/webos-entware-installer/", "Entware", "Linux packages and add-ons"),
          ("/guides/ssh-into-lg-tv/", "SSH into a rooted LG TV", "Log in, add a key, fix errors"),
          ("/guides/what-to-do-with-rooted-lg-tv/", "What to do with a rooted TV", "Ten things rooting gets you")])}
""")

# --- Syncthing
SYNC_FAQ = [
    ("Can I run Syncthing on an LG TV?",
     "On a rooted TV, yes.  It's an Entware add-on, set up with a password before it first starts."),
    ("Which folder does it sync?",
     "<code>/opt/files/Sync</code> by default.  Add more from its web page."),
    ("Does it sync while the TV is off?",
     "Count on it only while the TV is on.  Changes catch up the next time it is."),
]
guide("syncthing-lg-tv",
      title="Syncthing on an LG TV: keep a folder in sync with your phone and PC",
      keywords=["syncthing lg tv", "syncthing webos", "sync files to lg tv", "lg tv sync folder phone"],
      desc="Run Syncthing on a rooted LG webOS TV with Entware's one-press add-on: a folder on the TV kept in sync with your phone and computers, no cloud.",
      card=("Syncthing on an LG TV", "A folder kept in sync with your phone and PC"),
      h1="Syncthing on an LG TV.",
      lead="Drop a video in a folder on your computer, and it's on the TV.  No cloud, no USB stick.",
      accent="#ff3ea5", og="/assets/og/webos-entware-installer.png", faq=SYNC_FAQ, body=f"""
{callout("<b>Short answer.</b>  On a rooted TV, install <a href=\"/webos-entware-installer/\">Entware</a> and press <b>Syncthing</b> in its Add-ons.  Its web page is at <code>http://&lt;TV IP&gt;:8384</code>, user <code>tv</code>, and it syncs <code>/opt/files/Sync</code>.", "#3d9bff")}

<h2>Set it up</h2>
{steps([("Add Syncthing", "In the Entware TV app, open Add-ons and press Syncthing.  It makes a password on the TV before it first starts."),
        ("Open its web page", "From your computer or phone, go to <code>http://&lt;TV IP&gt;:8384</code> and log in as <code>tv</code>.  The TV app shows the password and a QR code."),
        ("Pair your devices", "Add your computer or phone by its device ID, the usual Syncthing way, and share a folder with the TV."),
        ("Watch it", "Synced videos land in <code>/opt/files/Sync</code>.  Play them on other devices with the DLNA add-on, or grab them with File Browser.")])}

<h2>Pairs well with</h2>
<ul>
<li><a href="/guides/tailscale-lg-tv/">Tailscale</a>, to sync from away from home.</li>
<li><a href="/guides/lg-tv-file-sharing-samba/">Samba and File Browser</a>, for files you copy by hand.</li>
</ul>
{related([("/webos-entware-installer/", "Entware", "Linux packages and add-ons"),
          ("/guides/lg-tv-file-sharing-samba/", "File sharing on an LG TV", "Samba, File Browser and DLNA"),
          ("/guides/download-to-lg-tv/", "Downloads on an LG TV", "Transmission, aria2 and yt-dlp")])}
""")

# --- USB Ethernet on webOS: setup
USBSET_FAQ = [
    ("Does webOS support USB Ethernet adapters?",
     "Partly.  Many LG kernels have drivers for common chips, so the adapter comes up, but as <code>eth1</code>.  webOS settings and many apps only use <code>eth0</code>, so the TV acts like it isn't there."),
    ("Do I need root to use a USB Ethernet adapter on an LG TV?",
     "To make it the TV's real wired connection, yes.  Without root, webOS leaves it as a second interface its settings don't show."),
    ("My adapter isn't detected at all.",
     "Your TV's kernel may have no driver for its chip.  LG removed the Realtek driver from 2024 QNED and OLED models, for one.  LG-USB-2-ETH0's <b>Faster driver</b> fetches one built for your exact kernel when one is known."),
    ("Can I undo it?",
     "Yes.  <b>Turn everything off</b> in the app gives <code>eth0</code> back to the built-in port and removes its boot hook.  No system files are touched."),
]
guide("usb-ethernet-adapter-webos",
      title="USB Ethernet adapter on LG webOS: make it the main connection",
      keywords=["usb ethernet adapter webos", "usb ethernet webos lg", "webos usb lan adapter", "lg tv usb ethernet setup", "lg tv usb ethernet eth0", "usb to ethernet lg tv"],
      desc="Set up a USB Ethernet adapter as an LG webOS TV's main wired connection: why webOS ignores it, and how LG-USB-2-ETH0 makes it eth0, step by step.",
      card=("Set up a USB Ethernet adapter on webOS", "Make it the TV's main wired connection, step by step"),
      h1="A USB Ethernet adapter on webOS, as the main connection.",
      lead="Plug one into an LG TV and it usually lights up, then does nothing useful.  Here's why, and how to make it the TV's real wired connection.",
      accent="#3ddc97", og="/assets/og/lg-usb-2-eth0.png", faq=USBSET_FAQ, body=f"""
{callout("<b>Short answer.</b>  webOS names a USB adapter <code>eth1</code> and only treats <code>eth0</code> as the wired connection.  On a rooted TV, install <a href=\"/lg-usb-2-eth0/\">LG-USB-2-ETH0</a> from <code>https://ohmybahgosh.dev/repo</code>: it makes the adapter <code>eth0</code>, and settings and apps use it at about 250 to 330 Mbit/s.", "#3ddc97")}

<h2>Why webOS ignores the adapter</h2>
<ul>
<li><b class="c-wh">"Not Connected."</b>  Settings only look at <code>eth0</code>, the built-in port, so a working adapter shows as no wired connection.</li>
<li><b class="c-wh">Apps refuse it.</b>  Some, like Paramount+, won't play over <code>eth1</code>.</li>
<li><b class="c-wh">No driver.</b>  Some kernels have no driver for the adapter's chip, or only the slower generic <code>cdc_ncm</code>.</li>
</ul>

<h2>Set it up</h2>
{steps([("Root the TV", "With the Homebrew Channel.  Check your firmware at <a href=\"https://cani.rootmy.tv/\" target=\"_blank\" rel=\"noopener\">cani.rootmy.tv</a> and follow the <a href=\"/install/\">install guide</a>."),
        ("Stay on Wi-Fi while you set up", "The switch takes the wired ports down for a moment."),
        ("Add the repository", "In the Homebrew Channel, select the gear icon, then Repositories, Add repository, and enter <code>https://ohmybahgosh.dev/repo</code>."),
        ("Install LG-USB-2-ETH0", "Open it from the app list and choose Install."),
        ("Plug in the adapter and turn it on", "The app makes the adapter <code>eth0</code> and parks the built-in port as <code>eth2</code>.  Settings show the wired connection.")])}

<h2>Prefer SSH?</h2>
<div class="code"><pre><span class="pr">$ </span>sh LG-USB-2-ETH0.sh status
<span class="pr">$ </span>sh LG-USB-2-ETH0.sh install --now</pre></div>
<p><code>status</code> is a read-only look first.  The full download and checksum steps are on the <a href="/lg-usb-2-eth0/">LG-USB-2-ETH0</a> page.</p>

<h2>Which adapter</h2>
<p>A gigabit adapter with a <b class="c-wh">Realtek RTL8153</b> or <b class="c-wh">ASIX AX88179</b> chip is the safe pick.  More in <a href="/guides/usb-ethernet-adapter-lg-tv/">which USB Ethernet adapter for an LG TV</a>.</p>
{related([("/lg-usb-2-eth0/", "LG-USB-2-ETH0", "A USB adapter as the TV's eth0"),
          ("/guides/usb-ethernet-adapter-lg-tv/", "Which USB adapter to buy", "Chips with drivers, ones to skip"),
          ("/guides/lg-tv-wake-on-lan/", "Wake on LAN with a USB adapter", "Keep turning the TV on over the network")])}
""")

# --- SSH broken / repair
SSHFIX_FAQ = [
    ("How do I fix SSH on a rooted LG TV without SSH?",
     "From the TV.  <a href=\"/ssh-doctor/\">SSH Doctor</a> is a Homebrew Channel app that runs as root with just the remote, so it works when SSH doesn't.  Telnet, if you left it on, is the other way in."),
    ("SSH stopped working after I added a key.",
     "The first key turns the <code>alpine</code> password off at the next boot.  If the key itself is bad, often Windows line endings or a key split over several lines, SSH Doctor's <b>Fix my keys file</b> or <b>Go back to password login</b> gets you back in."),
    ("SSH didn't come back after a restart.",
     "Turn on <b>Fix SSH at startup</b> in SSH Doctor.  After every restart it checks SSH came up, starts it if not, and fixes keys file permissions the server would refuse."),
    ("Why does my computer warn the host key changed?",
     "The TV got new SSH keys, usually after a reset or re-root.  Remove the old entry with <code>ssh-keygen -R &lt;TV IP&gt;</code>.  SSH Doctor can save the TV's keys to USB so it doesn't happen next time."),
]
guide("webos-ssh-not-working",
      title="webOS SSH not working? Repair SSH on a rooted LG TV",
      keywords=["webos ssh not working", "webos ssh broken", "webos ssh repair", "lg tv ssh connection refused", "lg tv ssh permission denied", "fix ssh lg tv"],
      desc="SSH broken on a rooted LG webOS TV?  Connection refused, Permission denied, a lost key or a changed host key, fixed from the TV with SSH Doctor.",
      card=("webOS SSH not working", "Repair SSH on a rooted TV, from the remote"),
      h1="webOS SSH not working?",
      lead="SSH is how you fix everything else on a rooted TV, so when SSH itself breaks, you need a way in that doesn't use it.",
      accent="#2dd4bf", og="/assets/og/ssh-doctor.png", faq=SSHFIX_FAQ, body=f"""
{callout("<b>Short answer.</b>  Fix it from the TV.  <a href=\"/ssh-doctor/\">SSH Doctor</a> is a Homebrew Channel app that runs as root with just the remote: it turns SSH on, repairs your keys file, sets a password, moves the port safely and resets to defaults.", "#2dd4bf")}

<h2>What the error means</h2>
{table(["error", "usually", "in SSH Doctor"], [
    ["<b>Connection refused</b>", "The SSH server isn't running", "<b>Turn SSH on now</b>, no restart"],
    ["<b>Permission denied</b>", "A bad key, or the password turned off by your first key", "<b>Fix my keys file</b> or <b>Go back to password login</b>"],
    ["<b>Host key changed</b>", "The TV has new SSH keys after a reset or re-root", "Shows the fingerprints, and the <code>ssh-keygen -R</code> line to copy"],
    ["<b>Timed out</b>", "Wrong IP, or the TV is off or asleep", "<b>How to log in</b> shows the right address"],
    ["Gone after every restart", "SSH didn't start at boot", "<b>Fix SSH at startup</b>"],
])}

<h2>Get SSH Doctor without SSH</h2>
{steps([("Open the Homebrew Channel", "On the TV, with the remote."),
        ("Add the repository", "Gear icon, Repositories, Add repository, then <code>https://ohmybahgosh.dev/repo</code>."),
        ("Install SSH Doctor", "From the app list.  Open it and it checks everything on its first screen.")])}

<h2>Keep it from breaking again</h2>
<ul>
<li>Keep <b class="c-wh">telnet</b> on in the Homebrew Channel, home network only, as a second way in.</li>
<li>Turn on <b class="c-wh">Fix SSH at startup</b>.</li>
<li><b class="c-wh">Save or restore my setup</b> puts your keys and the TV's own keys on a USB drive, so a reset doesn't mean starting over.</li>
<li>Don't forward the TV's SSH port on your router.  SSH Doctor warns if it's open, when the router has UPnP on.</li>
</ul>
{related([("/ssh-doctor/", "SSH Doctor", "Fix SSH from the TV itself"),
          ("/guides/ssh-into-lg-tv/", "SSH into a rooted LG TV", "Log in, add a key, copy files"),
          ("/ssh-doctor/faq/", "SSH Doctor FAQ", "Keys, passwords, ports, SFTP")])}
""")

# =====================================================================================  luna-send cheatsheet
import luna_cheatsheet_data as LCS
def _luna_badge(tag):
    return {
        "d":    ' <span class="pill" style="--ca:#ff3ea5">⚠ dangerous</span>',
        "root": ' <span class="pill" style="--ca:#ffb547">needs root</span>',
        "pub":  ' <span class="pill" style="--ca:#33e1ff">luna-send-pub</span>',
        "sub":  ' <span class="pill" style="--ca:#3ddc97">subscribe</span>',
        "sh":   ' <span class="pill" style="--ca:#7783a8">shell</span>',
    }.get(tag, "")
def _luna_sheet():
    out = []; n = 0
    for title, intro, cmds in LCS.SHEET:
        out.append(f"<h2>{esc(title)}</h2>")
        if intro: out.append(f"<p>{intro}</p>")
        for t, cmd, tag in cmds:
            c = cmd.strip()
            if c.startswith("luna-send") and "<service>" not in c and "<method>" not in c: n += 1
            out.append(f'<p style="margin:18px 0 6px"><b>{esc(t)}</b>{_luna_badge(tag)}</p>')
            out.append(code(c))
        if title.startswith("Service menu"):
            out.append(callout(LCS.SERVICE_MENU_NOTE, "#ff3ea5"))
    return "\n".join(out), n
_LUNA_BODY, LUNA_COUNT = _luna_sheet()
guide("webos-luna-send-commands",
      title=LCS.TITLE, keywords=LCS.KEYWORDS, desc=LCS.DESC, card=LCS.CARD,
      h1=LCS.H1, lead=LCS.LEAD, accent="#33e1ff", og="/assets/og/luna-atlas.png",
      about={"@type": "Thing", "name": "luna-send"}, faq=LCS.FAQ,
      body=callout(f'<b>{LUNA_COUNT} commands, grouped by task.</b>  Every one has a <b>copy</b> button, runs on a rooted LG webOS TV over SSH or in Developer Mode, and is checked against the <a href="/luna-atlas/">Luna Atlas</a> catalog.  Calls that change or reset things are flagged <span class="pill" style="--ca:#ff3ea5">⚠ dangerous</span>.', "#33e1ff")
           + _LUNA_BODY
           + related([("/luna-atlas/", "Luna Atlas", "Search every luna-send command"),
                      ("/luna-atlas/examples/", "Common examples", "More copy-paste starters"),
                      ("/guides/ssh-into-lg-tv/", "SSH into a rooted LG TV", "Get a shell to run these")]))

# ===================== TiviBro on Android TV, Google TV and Fire TV
TVB = "https://tivibro.app"
ATV_FAQ = [
    ("Is TiviBro on Android TV and Fire TV?",
     "Yes, since alpha 278.  It runs on Android TV and Google TV boxes and TVs (NVIDIA Shield, onn, Chromecast with Google TV, Sony, TCL, Hisense) and on Fire TV sticks, Cubes and TVs: Android 8 or newer, which on Fire TV means Fire OS 7 or 8."),
    ("Is the Android TV version free?",
     "Yes, every feature, the same as on an LG TV: no account, no ads, no Premium tier.  It's open source, MIT licensed."),
    ("Is it in the Google Play Store?",
     "Not the TV app yet.  Install it with Downloader by typing <code>tivibro.app/tv</code>, or the <code>tivibro-tv</code> APK from a GitHub release.  It updates itself after that."),
    ("Does it come with channels?",
     "No.  TiviBro plays the Xtream Codes, M3U or Stalker subscription (or Tvheadend server) you already have.  It doesn't provide any channels, streams or playlists."),
    ("Can I move my setup from an LG TV?",
     "Yes.  One backup from the LG TV restores on the box with your playlists, logins, groups, favorites, names, guide matches, settings and accounts."),
]
guide("tivibro-android-tv-fire-tv",
      title="TiviBro on Android TV, Google TV and Fire TV: install and set up",
      keywords=["tivibro android tv", "tivibro fire tv", "tivibro firestick", "tivibro google tv", "free iptv player nvidia shield", "free iptv player android tv"],
      desc="TiviBro, the free TiviMate-style IPTV player, now runs on Android TV, Google TV and Fire TV.  What a box gets, how to install it, and moving from an LG TV.",
      card=("TiviBro on Android TV and Fire TV", "The free IPTV player on a box: install, set up, move from LG"),
      h1="TiviBro on Android TV, Google TV and Fire TV.",
      lead="The free, guide-first IPTV player built for LG TVs now runs on boxes too.  Every feature free, plus what a box can do that a TV app can't.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=ATV_FAQ,
      about={"@type": "SoftwareApplication", "name": "TiviBro", "url": TVB, "operatingSystem": "Android TV, Google TV, Fire OS, LG webOS"}, body=f"""
{callout("<b>Short answer.</b>  On a Fire TV, install <b>Downloader</b>, allow it to install unknown apps, and type <code>tivibro.app/tv</code>.  On Android TV and Google TV it's the same with Downloader from Google Play.  <a href=\"/tivibro/\">TiviBro</a> is free with every feature: no account, no ads, no Premium.", "#5b8cff")}

<h2>What runs it</h2>
{table(["device", "works?"], [
    ["Fire TV Stick, Stick 4K, 4K Max, Cube, Fire TV sets", "Yes, Fire OS 7 or 8"],
    ["NVIDIA Shield, onn 4K, Chromecast with Google TV, Google TV Streamer", "Yes, Android 8 or newer"],
    ["Sony, TCL, Hisense and other Google TV or Android TV sets", "Yes, Android 8 or newer"],
    ["LG TVs", "Yes, the webOS version: <a href=\"/guides/iptv-player-lg-tv/\">TiviBro on LG</a>"],
])}
<p>It runs every day on an NVIDIA Shield and a Fire TV Stick 4K Max, next to LG TVs from webOS 4 to webOS 25.</p>

<h2>What you get on a box</h2>
<ul>
<li><b class="c-wh">Everything from the LG version.</b>  The guide as the home screen, catch-up, Movies and Shows, My media, Plex, Jellyfin, live sports scores, the web editor and the Android phone app.</li>
<li><b class="c-wh">The box's own player.</b>  Dolby Digital, Atmos, DTS and TrueHD go to your soundbar or receiver as they are.  HDR and Dolby Vision play as your TV allows, and the box can switch to the video's frame rate.  See <a href="/guides/iptv-dolby-atmos-dts-passthrough/">Dolby, DTS and HDR on a box</a>.</li>
<li><b class="c-wh">Multiview with up to four live videos.</b>  OK moves the sound to another box without tuning again.  <a href="/guides/iptv-multiview-android-tv/">More on Multiview</a>.</li>
<li><b class="c-wh">Recording and live pause, no rooting.</b>  To the box's storage, a USB drive or an SD card.  <a href="/guides/record-iptv-free-dvr/">The free DVR</a>.</li>
<li><b class="c-wh">Made for its remote.</b>  The microphone searches, Guide and DVR buttons open those screens, and remotes without colour buttons, like Fire TV's and the Shield's, get every colour action on Hold OK and the menu button.</li>
<li><b class="c-wh">It updates itself.</b></li>
</ul>

<h2>Install on a Fire TV</h2>
{steps([("Install Downloader", "From the Amazon Appstore.  It's by AFTVnews."),
        ("Allow it to install apps", "Settings, My Fire TV, Developer options, <b>Install unknown apps</b>, and turn it on for Downloader.  No Developer options?  Settings, My Fire TV, About, and press OK on the device name seven times."),
        ("Type the address", "In Downloader, type <code>tivibro.app/tv</code> and press Go.  Choose <b>Install</b> when it's downloaded.")])}
<p>The Fire TV steps in more detail, with fixes for the usual snags: <a href="/guides/install-iptv-player-fire-tv-downloader/">install a free IPTV player on a Fire TV Stick</a>.</p>

<h2>Install on Android TV and Google TV</h2>
<p>Install Downloader from Google Play, or use any file manager.  Allow it to install unknown apps (Settings, Apps, Security and restrictions, or Device Preferences, Security), then open <code>tivibro.app/tv</code>.  From a computer, <code>adb install tivibro-tv-&lt;version&gt;.apk</code> works too, with the APK from a <a href="https://github.com/ohmybahgosh/TiviBro/releases" target="_blank" rel="noopener">GitHub release</a>.</p>

<h2>Set it up</h2>
<p>No typing logins with a remote.  The first screen shows a QR code: scan it and TiviBro's editor opens on your phone, already signed in.  Paste your login, or your provider's whole link, and the box loads your channels and walks you through tidying them up: countries, East or West feeds, your city, event channels and logos.  Coming from an LG TV?  <a href="/guides/move-iptv-lg-tv-to-fire-tv/">Restore its backup</a> instead.</p>

<h2>It's alpha</h2>
<p>This is the first release for boxes, so expect some bugs.  Report them from <b class="c-wh">Settings, System, Report a problem</b> on the box: the log goes with it, with logins and server names taken out.  On a channel that won't play, hold OK on the error.</p>
{related([("/tivibro/", "TiviBro", "Source, builds and releases"),
          ("/guides/free-tivimate-alternative/", "A free TiviMate alternative", "Every feature free, side by side"),
          (TVB, "tivibro.app", "The user guide and downloads")])}
""")

# --- free TiviMate alternative
TMALT_FAQ = [
    ("Is there a free alternative to TiviMate Premium?",
     "TiviBro.  It follows TiviMate's guide-first layout on purpose, and everything TiviMate keeps for Premium is free in it: catch-up, multiple playlists, recording, Multiview, favorites and groups, reminders, parental controls and backups."),
    ("Does TiviBro run on Fire TV like TiviMate?",
     "Yes, on Fire TV, Android TV and Google TV since alpha 278, and on LG webOS TVs, where TiviMate can't run at all."),
    ("Can I import my TiviMate setup?",
     "Not TiviMate's backup file.  Add the same Xtream login or M3U link, and TiviBro's set-up tour rebuilds your countries, feeds, city and event channels from the playlist."),
    ("Why is it free?",
     "It's an open-source project, MIT licensed, built for its author's own TVs and shared.  No account, no ads, nothing locked.  It counts installs by version once a day, anonymously, and that can be switched off."),
]
guide("free-tivimate-alternative",
      title="Free TiviMate alternative for Android TV, Fire TV and LG (2026)",
      keywords=["tivimate alternative", "free tivimate alternative", "tivimate premium free alternative", "tivimate alternative firestick", "iptv player like tivimate", "tivimate alternative open source"],
      desc="TiviBro is a free, open-source TiviMate alternative for Android TV, Google TV, Fire TV and LG webOS, with every Premium-style feature free.  Side by side.",
      card=("A free TiviMate alternative", "Every Premium-style feature free, on Fire TV, Android TV and LG"),
      h1="A free TiviMate alternative, with nothing locked.",
      lead="TiviMate set the bar for IPTV on a TV.  TiviBro follows its layout on purpose, and gives away the parts TiviMate sells as Premium.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=TMALT_FAQ, body=f"""
{callout("<b>Short answer.</b>  <a href=\"/tivibro/\">TiviBro</a> is free, open source and built in TiviMate's style.  It runs on Fire TV, Android TV and Google TV, and on LG webOS TVs, which TiviMate can't.  Catch-up, recording, Multiview, multiple playlists and backups are all free.", "#5b8cff")}

<h2>Free here, Premium there</h2>
{table(["feature", "TiviBro", "TiviMate"], [
    ["Runs on Android TV, Google TV and Fire TV", "Yes, free", "Yes, Premium for most features"],
    ["Runs on LG webOS TVs", "Yes", "No"],
    ["Catch-up", "Free", "Premium"],
    ["Multiple playlists", "Free, as many as you like", "Premium"],
    ["Record from the guide", "Free", "Premium"],
    ["Pause and rewind live TV", "Free, every channel", "Catch-up channels only, Premium"],
    ["Multiview", "Free, up to four on a box, two on LG", "Premium"],
    ["Favorites, your own groups, sorting, renaming", "Free, from the TV, phone or a computer", "Premium"],
    ["Reminders and parental controls", "Free", "Premium"],
    ["Backups", "Free, one locked file", "Premium"],
    ["Open source", "Yes, MIT", "No"],
])}
<p class="dim" style="font-size:14px">TiviMate column from its own site and public guides, November 2026.  TiviMate is a great app; this is what TiviBro does differently.</p>

<h2>What TiviBro adds</h2>
<ul>
<li><b class="c-wh">Set up from your phone.</b>  Scan the QR code on the first screen.  No typing logins with a remote.</li>
<li><b class="c-wh">A web editor.</b>  Hide, sort, rename and link channels from a computer, with autosaved drafts you send to the TV when you're done.</li>
<li><b class="c-wh">Sports that read right.</b>  Events crammed into channel names show as the game at its real time, <b class="c-wh">My teams</b> gathers your teams' games from every channel, and live scores from ESPN sit in the corner while you watch something else.</li>
<li><b class="c-wh">Clean names and logos.</b>  About 250 preloaded clean-up rules for country codes, tags and symbols, and logos filled in for channels that have none.</li>
<li><b class="c-wh">A dead channel switches itself</b> to another version of the same channel.</li>
<li><b class="c-wh">Plex and Jellyfin built in</b>, plus your own movies from a PC, NAS, Google Drive or Dropbox in <b class="c-wh">My media</b>.</li>
<li><b class="c-wh">Skip intro, dialogue boost and night mode</b>, free, on channels, movies and shows.</li>
</ul>

<h2>Where TiviMate is still ahead</h2>
<p>Years of polish and a huge user base.  TiviBro is in alpha, and the box version is brand new, so expect some rough edges and report them from <b class="c-wh">Settings, System, Report a problem</b>.  The good news: trying it costs nothing, and you can keep TiviMate installed next to it.</p>

<h2>Get it</h2>
<ul>
<li><b class="c-wh">Fire TV, Android TV, Google TV:</b> type <code>tivibro.app/tv</code> into Downloader.  <a href="/guides/tivibro-android-tv-fire-tv/">Steps</a>.</li>
<li><b class="c-wh">LG webOS TV:</b> the Homebrew Channel on a rooted TV, or Developer Mode without root.  <a href="/guides/iptv-player-lg-tv/">Steps</a>.</li>
</ul>
{related([("/guides/tivibro-android-tv-fire-tv/", "TiviBro on Android TV and Fire TV", "Install and set up"),
          ("/guides/tivimate-vs-tivibro/", "TiviMate vs TiviBro", "A fair comparison, and which fits you"),
          ("/tivibro/", "TiviBro", "Source, builds and releases")])}
""")

# --- Fire TV with Downloader
FIRE_FAQ = [
    ("What's the Downloader code for TiviBro?",
     "Type <code>tivibro.app/tv</code> into Downloader's address box.  It downloads the newest TiviBro for TV."),
    ("I can't find Developer options on my Fire TV.",
     "Settings, My Fire TV, About, then press OK on the device name seven times.  Developer options shows up under My Fire TV."),
    ("Which Fire TV models work?",
     "Fire TV devices on Fire OS 7 or 8: the Fire TV Stick, Stick 4K and 4K Max, Lite, Cube, and Fire TV smart TVs.  It runs every day on a Fire TV Stick 4K Max."),
    ("Does it update itself?",
     "Yes.  After the first install, TiviBro updates itself, so you don't go back to Downloader."),
]
guide("install-iptv-player-fire-tv-downloader",
      title="Install a free IPTV player on a Fire TV Stick with Downloader",
      keywords=["iptv player firestick", "install iptv app firestick downloader", "best free iptv player firestick", "downloader code iptv player", "free iptv app fire tv stick 4k", "tivibro downloader code"],
      desc="Install TiviBro, a free TiviMate-style IPTV player, on a Fire TV Stick with Downloader, step by step, with fixes for hidden Developer options and blocks.",
      card=("Free IPTV player on a Fire TV Stick", "Install with Downloader, step by step"),
      h1="Install a free IPTV player on a Fire TV Stick.",
      lead="Three steps with Downloader, about two minutes, and no Premium to buy afterwards.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=FIRE_FAQ, body=f"""
{callout("<b>Short answer.</b>  Install <b>Downloader</b> from the Amazon Appstore, turn on <b>Install unknown apps</b> for it under Developer options, then type <code>tivibro.app/tv</code> in Downloader.  That installs <a href=\"/tivibro/\">TiviBro</a>, free with every feature.", "#5b8cff")}

<h2>Step by step</h2>
{steps([("Install Downloader", "Search for <b>Downloader</b> on the Fire TV home screen, or in the Amazon Appstore.  It's the orange one by AFTVnews."),
        ("Show Developer options, if it's hidden", "Settings, My Fire TV, About, then press OK on the device name seven times.  A message says you're a developer."),
        ("Allow Downloader to install apps", "Settings, My Fire TV, Developer options, <b>Install unknown apps</b>, and turn it on for Downloader."),
        ("Type the address", "Open Downloader, select the address box, type <code>tivibro.app/tv</code> and press Go."),
        ("Install and open", "Choose <b>Install</b> when the download finishes, then <b>Open</b>.  Downloader offers to delete the APK file afterwards: say yes, it's not needed."),
        ("Set it up from your phone", "Scan the QR code on TiviBro's first screen and paste your provider's login or link on your phone.")])}

<h2>When it doesn't go to plan</h2>
<ul>
<li><b class="c-wh">"Install blocked" or nothing happens.</b>  Install unknown apps is still off for Downloader.  Turn it on, then open the downloaded file again from Downloader's Files.</li>
<li><b class="c-wh">The download fails.</b>  Check the address is <code>tivibro.app/tv</code> with no spaces.  Downloader's built-in browser is fine to use too.</li>
<li><b class="c-wh">Not enough space.</b>  Older Fire TV Sticks fill up fast.  Clear caches or uninstall apps you don't use, under Settings, Applications.</li>
<li><b class="c-wh">Where is it?</b>  New apps land at the end of <b class="c-wh">Your Apps</b>.  Highlight it, press the menu button and choose Move to put it up front.</li>
</ul>

<h2>Made for the Fire TV remote</h2>
<p>The Fire TV remote has no colour buttons, so TiviBro puts every colour action on <b class="c-wh">Hold OK</b> and the menu button.  The microphone button searches across channels, movies and shows.  The box's own player sends Dolby Digital and Atmos to your soundbar as they are, and Multiview shows up to four live channels at once.</p>
{related([("/guides/tivibro-android-tv-fire-tv/", "TiviBro on Android TV and Fire TV", "Everything a box gets"),
          ("/guides/free-tivimate-alternative/", "A free TiviMate alternative", "Free here, Premium there"),
          ("/guides/m3u-playlist-lg-tv/", "Add an M3U or Xtream login", "Logins and the guide")])}
""")

# --- free DVR
DVR_FAQ = [
    ("Can I record IPTV for free?",
     "With TiviBro, yes.  Recording from the guide is free on Android TV, Google TV, Fire TV and LG TVs.  You need your provider's permission to record, and enough storage."),
    ("Where do recordings go on a Fire TV or Android TV box?",
     "To the box's storage, a USB drive or an SD card.  No rooting needed."),
    ("Where do recordings go on an LG TV?",
     "To a USB drive on a rooted TV, or to a Windows, Samba or WebDAV share, like a PC or NAS, on any TV."),
    ("Can I pause live TV without catch-up?",
     "Yes.  TiviBro pauses any live channel.  With nothing set up, pause still works for 10 minutes on any TV."),
]
guide("record-iptv-free-dvr",
      title="Record IPTV for free: DVR, pause and rewind live TV (Fire TV, LG)",
      keywords=["iptv dvr free", "record iptv firestick", "record iptv android tv", "pause live tv iptv", "iptv timeshift", "record iptv lg tv"],
      desc="Record IPTV from the guide, and pause and rewind any live channel, free with TiviBro on Fire TV, Android TV and LG TVs.  Where recordings go and how it works.",
      card=("A free IPTV DVR", "Record, pause and rewind live TV, free"),
      h1="Record IPTV for free.",
      lead="Recording, pausing and rewinding live TV are usually the paid parts of an IPTV player.  In TiviBro they're free, on a box or an LG TV.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=DVR_FAQ, body=f"""
{callout("<b>Short answer.</b>  In <a href=\"/tivibro/\">TiviBro</a>, hold OK on a programme in the guide and record it.  On a Fire TV or Android TV box it saves to the box, a USB drive or an SD card.  On an LG TV, to a USB drive (rooted) or a PC or NAS share (any TV).  Pause and rewind work on every live channel.", "#5b8cff")}

<h2>What's free</h2>
{table(["feature", "TiviBro", "usually"], [
    ["Record from the guide", "Free", "TiviMate Premium, Plex Pass"],
    ["Pause any live channel", "Free, every channel", "Catch-up channels only, Premium"],
    ["Rewind something you just missed", "Free, with the rewind buffer", "Premium"],
    ["A Recordings screen", "Posters, resume, delete several at once", "Varies"],
])}

<h2>Where recordings go</h2>
{table(["device", "save to"], [
    ["Fire TV, Android TV, Google TV", "The box's storage, a USB drive or an SD card"],
    ["Rooted LG TV", "A USB drive in the TV, or a network share"],
    ["Any LG TV", "A Windows, Samba or WebDAV share: a PC, Mac or NAS"],
])}
<p>On a Fire TV Stick, built-in storage is small, so a USB drive through an OTG adapter, or a NAS share, is the better home for a lot of recordings.</p>

<h2>Pause, rewind and the timeline</h2>
<ul>
<li><b class="c-wh">Pause any live channel</b> and carry on from there, even without catch-up.</li>
<li><b class="c-wh">The rewind buffer</b> is optional, and lets ◀ go back to something you just missed.</li>
<li><b class="c-wh">▲ puts a dot on the timeline</b> to watch from anywhere you have.</li>
<li><b class="c-wh">No drive or share?</b>  Pause still works for 10 minutes on any TV.</li>
</ul>

<h2>Catch-up is different</h2>
<p>Catch-up replays what your provider keeps on its servers, usually a few days back, on channels marked ↺ in the guide.  Recording keeps your own copy, on channels with or without catch-up.  TiviBro does both, free: ⏪ in the guide travels back in time.</p>
{related([("/guides/tivibro-android-tv-fire-tv/", "TiviBro on Android TV and Fire TV", "Install and set up"),
          ("/guides/iptv-multiview-android-tv/", "IPTV Multiview", "Up to four channels at once"),
          ("/guides/lg-tv-file-sharing-samba/", "File sharing on an LG TV", "A share for recordings")])}
""")

# --- Multiview
MV_FAQ = [
    ("How many channels can TiviBro show at once?",
     "Up to four live videos on an Android TV, Google TV or Fire TV box, and two on an LG TV.  Free on both."),
    ("Why only two on an LG TV?",
     "webOS lets an app play one video at a time.  TiviBro plays the channel you hear as normal video and makes the second one itself, as live video beside it, up to 30 frames a second."),
    ("Does Multiview use more bandwidth?",
     "Yes, one stream per box.  Four HD channels need roughly four times what one does, and some providers limit how many streams you can play at once."),
]
guide("iptv-multiview-android-tv",
      title="IPTV Multiview: watch up to four channels at once, free",
      keywords=["iptv multiview", "multiview firestick", "watch multiple channels iptv", "iptv split screen", "tivimate multiview free", "watch two games at once iptv"],
      desc="Watch up to four live IPTV channels at once on Fire TV, Android TV and Google TV, or two on an LG TV, free with TiviBro.  How it works and what it needs.",
      card=("IPTV Multiview, free", "Up to four channels at once on a box"),
      h1="Watch up to four channels at once.",
      lead="Two games on at the same time, or four.  Multiview is a Premium feature in most IPTV players.  In TiviBro it's free.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=MV_FAQ, body=f"""
{callout("<b>Short answer.</b>  <a href=\"/tivibro/\">TiviBro</a> shows up to four live channels at once on a Fire TV, Android TV or Google TV box, and two on an LG TV, free.  OK moves the sound to another box without tuning again.", "#5b8cff")}

<h2>On a box: up to four</h2>
<p>Every box is real live video.  Move between them with the arrows, press OK to hear that one, without tuning it again, and go fullscreen when one game gets good.  It's built for game days: pair it with <b class="c-wh">My teams</b>, which gathers your teams' games from league passes, event channels and local stations into one group.</p>

<h2>On an LG TV: two</h2>
<p>webOS lets an app play one video at a time, which is why no IPTV app for LG TVs could show two channels.  TiviBro plays the channel you hear as normal video and makes the second one itself, beside it, at up to 30 frames a second.  OK swaps the sound, Blue goes fullscreen.  On any webOS TV, rooted or not.</p>

<h2>What it needs</h2>
<ul>
<li><b class="c-wh">Bandwidth for every stream.</b>  Four HD channels can need 20 to 40 Mbit/s together.  A wired connection helps: on a Fire TV Stick, an Ethernet adapter.</li>
<li><b class="c-wh">A provider that allows it.</b>  Many plans limit how many streams play at once.  Multiview counts each box as one.</li>
<li><b class="c-wh">A box with some power.</b>  Four videos is a lot for an older stick.  Newer boxes like the Shield or a Fire TV Stick 4K Max handle it best.</li>
</ul>

<h2>Free here, Premium there</h2>
<p>TiviMate keeps Multiview for Premium.  In TiviBro it's free, like catch-up, recording, multiple playlists and backups.  See <a href="/guides/free-tivimate-alternative/">the free TiviMate alternative</a>.</p>
{related([("/guides/tivibro-android-tv-fire-tv/", "TiviBro on Android TV and Fire TV", "Install and set up"),
          ("/guides/record-iptv-free-dvr/", "A free IPTV DVR", "Record, pause and rewind"),
          ("/guides/iptv-buffering-lg-tv/", "IPTV buffering?", "Provider or connection")])}
""")

# --- Dolby / DTS passthrough
DTS_FAQ = [
    ("Can IPTV play Dolby Atmos through my receiver?",
     "When the channel or movie has it, yes.  On an Android TV or Fire TV box, TiviBro's player sends Dolby Digital, Atmos, DTS and TrueHD to your soundbar or receiver as they are."),
    ("Why doesn't DTS play on my LG TV?",
     "LG TVs from 2020 to 2022 can't play DTS, and none plays TrueHD.  TiviBro on LG picks another track in your language, or converts the sound to Dolby Digital while you watch.  A box passes DTS through instead."),
    ("Does TiviBro match the frame rate?",
     "On a box, yes, if you turn it on: the box switches to the video's frame rate, so 24p movies and 50 Hz sports play smoothly."),
]
guide("iptv-dolby-atmos-dts-passthrough",
      title="IPTV with Dolby Atmos, DTS and TrueHD to your receiver",
      keywords=["iptv dolby atmos", "iptv dts passthrough", "iptv truehd receiver", "lg tv dts iptv", "iptv frame rate matching", "iptv hdr dolby vision android tv"],
      desc="Get Dolby Atmos, DTS and TrueHD from IPTV to your receiver, with HDR, Dolby Vision and frame rate matching, using TiviBro on an Android TV or Fire TV box.",
      card=("Dolby, DTS and HDR on a box", "Surround sound and frame rate matching for IPTV"),
      h1="IPTV with Dolby Atmos, DTS and TrueHD.",
      lead="Many TV apps squash surround sound or can't play DTS at all.  A box with the right player sends it to your receiver untouched.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=DTS_FAQ, body=f"""
{callout("<b>Short answer.</b>  On an Android TV, Google TV or Fire TV box, <a href=\"/tivibro/\">TiviBro</a> uses the box's own player: Dolby Digital, Atmos, DTS and TrueHD go to your soundbar or receiver as they are, HDR and Dolby Vision play as your TV allows, and the box can match the frame rate.", "#5b8cff")}

<h2>What a box does that a TV app can't</h2>
{table(["", "LG TV app", "box"], [
    ["Dolby Digital and Atmos", "Yes", "Passed through as is"],
    ["DTS", "Not on 2020 to 2022 LG models: TiviBro converts it to Dolby Digital", "Passed through as is"],
    ["Dolby TrueHD", "No LG TV: TiviBro picks or converts another track", "Passed through as is"],
    ["HDR and Dolby Vision", "As the TV allows", "As the TV allows"],
    ["Frame rate matching", "No", "Yes, if you turn it on"],
])}

<h2>Set it up</h2>
{steps([("Turn on passthrough on the box", "On a Fire TV: Settings, Display and Sounds, Audio, Surround Sound, Best Available.  On Android TV and Google TV, look under Display and Sound for surround sound or audio format settings."),
        ("Check the HDMI path", "Box to receiver to TV, or box to TV with eARC to the soundbar.  Atmos over ARC is limited, so eARC is best for TrueHD."),
        ("Turn on frame rate matching", "In the box's display settings, if it has one, and in TiviBro under Settings, Playback."),
        ("Pick the track", "Movies and some sports channels carry more than one audio track.  Choose it from TiviBro's audio menu while it plays.")])}

<h2>Tuning the player</h2>
<p>TiviBro's Settings, Playback has the decoder, tunneled playback and buffer settings.  If a channel stutters or loses sound on one box, try tunneled playback off, or a bigger buffer.  If something won't play, hold OK on the error and send a report: the box's log goes with it, with logins taken out.</p>

<h2>Staying on the LG TV?</h2>
<p>TiviBro on LG still handles what the TV can't: it picks another track in your language, or converts DTS to Dolby Digital while you watch.  And on a rooted LG TV, <a href="/usb-audio/">USB Audio</a> sends sound to USB headsets, speakers and DACs.</p>
{related([("/guides/tivibro-android-tv-fire-tv/", "TiviBro on Android TV and Fire TV", "Install and set up"),
          ("/guides/lg-tv-plex-4k-buffering/", "Plex buffering on an LG TV", "Big files and the 100 Mbps port"),
          ("/tivibro/faq/", "TiviBro FAQ", "Providers, backups, sound")])}
""")

# --- move from LG to a box
MOVE_FAQ = [
    ("What does the backup bring over?",
     "Your playlists and logins, groups, favorites, names, guide matches, settings and accounts: Plex, Jellyfin, My media, Trakt and OpenSubtitles.  The box keeps its own remote buttons and player settings."),
    ("Is the backup safe to keep?",
     "It's one file locked with a passphrase you choose, AES-256-GCM.  Without the passphrase it can't be opened."),
    ("Can I go back to the LG TV?",
     "Yes.  It works both ways, and between two boxes or two TVs."),
]
guide("move-iptv-lg-tv-to-fire-tv",
      title="Move your IPTV setup from an LG TV to a Fire TV or Android TV box",
      keywords=["move iptv setup to new tv", "backup iptv playlist", "transfer iptv settings firestick", "lg tv to fire tv iptv", "iptv backup restore"],
      desc="Move your whole IPTV setup from an LG TV to a Fire TV, Android TV or Google TV box, or back, with one TiviBro backup: logins, groups, favorites and settings.",
      card=("Move from an LG TV to a box", "One backup brings everything"),
      h1="Move your IPTV setup from an LG TV to a box.",
      lead="Hours of hiding channels, renaming and sorting shouldn't stay behind on one TV.  One backup takes it all to a Fire TV or Android TV box.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=MOVE_FAQ, body=f"""
{callout("<b>Short answer.</b>  Back up <a href=\"/tivibro/\">TiviBro</a> on the LG TV from the phone app or the web editor, install TiviBro on the box, choose <b>Set up or restore from a phone or computer</b> on its first screen, and restore.  Everything comes with it.", "#5b8cff")}

<h2>Step by step</h2>
{steps([("Back up the LG TV", "In the TiviBro phone app: Backups, <b>Back up now</b>.  Or on a computer: open the web editor (its address is under Settings, Phone app and web editor on the TV), then Backups and restore points, <b>Download locked backup</b>, and choose a passphrase."),
        ("Install TiviBro on the box", "Type <code>tivibro.app/tv</code> into Downloader.  <a href=\"/guides/tivibro-android-tv-fire-tv/\">Steps for each box</a>."),
        ("Start the restore", "On the box's first screen, choose <b>Set up or restore from a phone or computer</b> and scan the code with your phone, or open the address it shows on a computer."),
        ("Restore", "In the phone app, Backups, <b>Restore on</b> your box.  On a computer, <b>Restore a backup</b>, pick the file and type the passphrase."),
        ("Done", "TiviBro restarts with your playlists, logins, groups, favorites, names, guide matches, settings and accounts.")])}

<h2>What comes over, and what doesn't</h2>
{table(["comes over", "stays with each device"], [
    ["Playlists and logins", "Remote button settings"],
    ["Groups, favorites, names, hidden channels", "Player settings: decoder, buffer, frame rate"],
    ["Guide matches and settings", ""],
    ["Plex, Jellyfin, My media, Trakt, OpenSubtitles", ""],
])}

<h2>Why keep a backup anyway</h2>
<p>A factory reset, a new TV, a second box for the bedroom: a locked backup brings any of them up to date in about a minute.  It's free, where most players keep backups for Premium.  Keep one before updating too, since TiviBro is still in alpha.</p>
{related([("/guides/tivibro-android-tv-fire-tv/", "TiviBro on Android TV and Fire TV", "Install and set up"),
          ("/guides/free-tivimate-alternative/", "A free TiviMate alternative", "Free here, Premium there"),
          ("/tivibro/faq/", "TiviBro FAQ", "Backups, providers, privacy")])}
""")

# --- TiviMate vs TiviBro
VS_FAQ = [
    ("Is TiviBro better than TiviMate?",
     "It depends what you need.  TiviMate is mature, polished and proven by a huge user base.  TiviBro is free with every feature, open source, runs on LG webOS TVs as well as Android TV and Fire TV, and adds sports, editing and setup tools TiviMate doesn't have, but it's in alpha."),
    ("Can I use TiviMate and TiviBro side by side?",
     "Yes.  On a Fire TV or Android TV box, both install at the same time and use the same login.  Check that your provider's plan allows a second stream if both play at once."),
    ("Which one works on an LG TV?",
     "Only TiviBro.  TiviMate is Android-only, so on an LG TV it needs a streaming stick in the HDMI port."),
    ("Does TiviBro look like TiviMate?",
     "On purpose.  The guide is home, the first OK previews and the second goes fullscreen, and there's a Channels screen in TiviMate's classic layout."),
]
guide("tivimate-vs-tivibro",
      title="TiviMate vs TiviBro: which IPTV player in 2026?",
      keywords=["tivimate vs tivibro", "tivibro vs tivimate", "tivimate comparison", "tivimate or tivibro", "is tivimate premium worth it", "tivimate vs free iptv player"],
      desc="TiviMate vs TiviBro, compared fairly: platforms, price, recording, Multiview, catch-up, sports, setup and maturity, and which one fits you.",
      card=("TiviMate vs TiviBro", "A fair comparison, and which one fits you"),
      h1="TiviMate vs TiviBro.",
      lead="Both are guide-first IPTV players for your own subscription.  One is the long-time favorite with a Premium tier.  The other is new, open source and free.  Here's how they compare, honestly.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=VS_FAQ, body=f"""
{callout("<b>Short answer.</b>  Pick <b>TiviMate</b> if you want the most proven app and don't mind paying for Premium.  Pick <a href=\"/tivibro/\">TiviBro</a> if you want every feature free, you watch on an LG TV, or you want its sports and editing tools, and you're fine with an app in alpha.", "#5b8cff")}

<h2>At a glance</h2>
{table(["", "TiviMate", "TiviBro"], [
    ["Android TV, Google TV, Fire TV", "Yes", "Yes, since alpha 278"],
    ["LG webOS TVs", "No", "Yes, webOS 4 and newer"],
    ["Price", "Free version, Premium paid", "Free, every feature"],
    ["Open source", "No", "Yes, MIT"],
    ["Maturity", "Years of releases, huge user base", "Alpha, getting ready for beta"],
    ["Logins", "Xtream, M3U, Stalker", "Xtream, M3U, Stalker, Tvheadend"],
])}
<p class="dim" style="font-size:14px">TiviMate details from its own site and public guides, November 2026.</p>

<h2>Where they're the same</h2>
<p>TiviBro follows TiviMate's layout on purpose, so moving between them feels natural.  The guide is home.  The first OK previews a channel in the window and the second goes fullscreen.  Both have a classic Channels screen with groups on the left, several playlists at once, catch-up, favorites, your own groups and a quick menu while you watch.</p>

<h2>Where TiviMate is ahead</h2>
<ul>
<li><b class="c-wh">Maturity.</b>  Years of releases and a huge user base.  Fewer surprises.</li>
<li><b class="c-wh">Community.</b>  Endless guides, forum answers and provider instructions are written for it.</li>
<li><b class="c-wh">Box polish.</b>  TiviBro's box version is its first release, so expect some bugs there.</li>
</ul>

<h2>Where TiviBro is ahead</h2>
{table(["", "TiviMate", "TiviBro"], [
    ["Recording from the guide", "Premium", "Free"],
    ["Pause and rewind live TV", "Catch-up channels only, Premium", "Free, every channel"],
    ["Multiview", "Premium", "Free, up to four on a box"],
    ["Catch-up, multiple playlists, backups", "Premium", "Free"],
    ["Edit channels from a computer", "On the TV only", "Web editor with drafts"],
    ["Setup", "Type with the remote", "Scan a QR code with your phone"],
    ["Sports events read from channel names", "No", "Yes, at their real time"],
    ["Live scores and your teams' games", "No", "Yes"],
    ["Dead channel switches to another version", "No", "Yes"],
    ["Fills in missing logos", "No", "Yes"],
    ["Plex, Jellyfin and your own media", "No", "Built in"],
])}

<h2>Which one fits you</h2>
<ul>
<li><b class="c-wh">Already happy with TiviMate Premium?</b>  Stay.  Try TiviBro next to it if the sports or editing tools sound useful.</li>
<li><b class="c-wh">On the free TiviMate and want more?</b>  TiviBro gives you the Premium-style features without paying.</li>
<li><b class="c-wh">Watching on an LG TV?</b>  TiviBro runs on it directly.  TiviMate needs a stick.</li>
<li><b class="c-wh">Want the most stable choice for someone who won't troubleshoot?</b>  TiviMate, for now.</li>
</ul>
<p>Switching is easy either way: <a href="/guides/switch-from-tivimate/">moving from TiviMate to TiviBro</a>.</p>
{related([("/guides/free-tivimate-alternative/", "A free TiviMate alternative", "Free here, Premium there"),
          ("/guides/switch-from-tivimate/", "Switch from TiviMate", "Move your setup over"),
          ("/guides/tivibro-android-tv-fire-tv/", "TiviBro on Android TV and Fire TV", "Install and set up")])}
""")

# --- switching from TiviMate
SWITCH_FAQ = [
    ("Can TiviBro import a TiviMate backup?",
     "No.  Add the same Xtream login or M3U link instead.  TiviBro's set-up tour then rebuilds countries, feeds, your city and event channels from the playlist, and the web editor makes the rest quick."),
    ("Will my M3U playlist made for TiviMate work?",
     "Yes.  TiviBro reads the same M3U and XMLTV, including MPEG-DASH channels written for Kodi or TiviMate, and a User-Agent setting for providers that ask for one."),
    ("Do I lose my favorites?",
     "TiviMate's favorites don't come over.  In TiviBro's web editor you can rebuild them from a computer in a few minutes instead of with the remote."),
    ("Can I keep TiviMate installed?",
     "Yes.  Both can be installed on the same box while you try TiviBro."),
]
guide("switch-from-tivimate",
      title="Switching from TiviMate: move your IPTV setup to TiviBro",
      keywords=["switch from tivimate", "tivimate replacement", "move from tivimate", "tivimate export favorites", "tivimate playlist to another app", "leave tivimate premium"],
      desc="Move from TiviMate to TiviBro, free: same login, guide and groups rebuilt from your playlist, favorites redone in the web editor, and the settings that match.",
      card=("Switch from TiviMate", "Move your IPTV setup to TiviBro"),
      h1="Switching from TiviMate.",
      lead="Same subscription, same layout, nothing to pay.  Here's how to move over, and where TiviMate's settings live in TiviBro.",
      accent="#5b8cff", og="/assets/og/tivibro.png", faq=SWITCH_FAQ, body=f"""
{callout("<b>Short answer.</b>  Install <a href=\"/tivibro/\">TiviBro</a>, scan the QR code on its first screen and paste the same Xtream login or M3U link you use in TiviMate.  The set-up tour rebuilds your groups from the playlist, and the web editor handles favorites and renames from a computer.", "#5b8cff")}

<h2>Step by step</h2>
{steps([("Find your login in TiviMate", "Settings, Playlists, then your playlist.  Note the server, username and password, or the M3U and EPG links."),
        ("Install TiviBro", "On a Fire TV, Android TV or Google TV box, type <code>tivibro.app/tv</code> into Downloader.  On an LG TV, use the Homebrew Channel or Developer Mode.  <a href=\"/guides/tivibro-android-tv-fire-tv/\">Steps</a>."),
        ("Scan and paste", "Scan the QR code on TiviBro's first screen and paste the login, or the provider's whole link, on your phone."),
        ("Take the set-up tour", "It's built from your playlist: countries to keep, East or West feeds, your city for local channels, event channels and logos."),
        ("Favorites and names", "Open the web editor from a computer to favorite, hide, sort and rename channels in bulk, then <b>Send to TV</b>.")])}

<h2>Where TiviMate's settings are</h2>
{table(["in TiviMate", "in TiviBro"], [
    ["Channels screen", "<b>Channels</b> in the menu, or Green in the guide, in the same classic layout"],
    ["Manage groups", "Settings, <b>Manage groups</b>, or the web editor for hundreds"],
    ["Several playlists", "All playlists that are on are used at once, each in its own section"],
    ["User-Agent", "Per playlist, for providers that ask for one"],
    ["OK to preview, OK for fullscreen", "The default.  Or fullscreen right away, under How it looks"],
    ["Recording, catch-up, Multiview", "Free, no Premium"],
])}

<h2>What you get that's new</h2>
<ul>
<li><b class="c-wh">Sports that read right</b>, with live scores and <b class="c-wh">My teams</b>.</li>
<li><b class="c-wh">Logos filled in</b> for channels that have none, and about 250 name clean-up rules.</li>
<li><b class="c-wh">A dead channel switches itself</b> to another version.</li>
<li><b class="c-wh">Plex, Jellyfin and My media</b> next to your channels.</li>
<li><b class="c-wh">One locked backup</b>, free, to move to any TV or box later.</li>
</ul>
<p>TiviBro is in alpha, so keep TiviMate installed while you try it, and report anything odd from <b class="c-wh">Settings, System, Report a problem</b>.</p>
{related([("/guides/tivimate-vs-tivibro/", "TiviMate vs TiviBro", "A fair comparison"),
          ("/guides/free-tivimate-alternative/", "A free TiviMate alternative", "Free here, Premium there"),
          ("/guides/m3u-playlist-lg-tv/", "M3U, Xtream and the guide", "Logins and EPG")])}
""")

# --- guides index
# ---------------------------------------------------------------------------  USB Audio guides
# Eight keyword-targeted how-tos around LG's built-in USB sound output, each pointing at the
# USB Audio app page and repo.  They share one "what you need" callout so the limits (root,
# tested TVs, PCM stereo only) read the same everywhere.
UA = "#a78bfa"
UA_OG = "/assets/og/usb-audio.png"
UA_REPO = '<a href="https://github.com/ohmybahgosh/WEBOS-USB-AUDIO" target="_blank" rel="noopener">GitHub repo</a>'
UA_ABOUT = {"@type": "SoftwareApplication", "name": "USB Audio", "operatingSystem": "LG webOS",
            "url": SITE + "/usb-audio/", "applicationCategory": "UtilitiesApplication"}

UA_NEEDS = callout(
    '<b>What you need.</b>  A rooted LG TV with the Homebrew Channel (<a href="/guides/root-lg-tv-2026/">how to root</a>), '
    'then <a href="/usb-audio/">USB Audio</a> from the Homebrew Channel (source on the ' + UA_REPO + ').  '
    'It has been run on one TV so far, a 2022 C2 on webOS 25.  LG TVs from 2022 on (webOS 22 to 26) have the output in every firmware read, so they should work.  '
    '2018 to 2021 TVs (webOS 4 to 6) don\'t have it and won\'t work.  The 42" OLED Flex already has it turned on by LG.', UA)

UA_LIMITS = (
    '<h2>What it can\'t do</h2><ul>'
    '<li><b class="c-wh">PCM stereo only.</b>  USB carries plain decoded sound, so there\'s no Dolby Digital or Atmos passthrough.  You still hear every app and input, because the TV decodes first.</li>'
    '<li><b class="c-wh">No Sound Mode or EQ.</b>  LG shows "Not Supported" for this output, the same as on the OLED Flex.  Use the device\'s own settings.</li>'
    '<li><b class="c-wh">No microphone.</b>  A headset\'s mic isn\'t used.</li>'
    '<li><b class="c-wh">One output at a time.</b>  It\'s LG\'s output, so the sound goes to USB instead of the speakers, not as well as.</li></ul>')

UA_WORKS = ('<p>No brand list here, on purpose.  The rule is simple: <b class="c-wh">if it works on a PC without installing a driver, it\'s a USB Audio Class device</b>, '
            'and that\'s what LG\'s output talks to.  Press <b>Test sound</b> in the app to check yours.</p>')

def ua_related(skip):
    """Related cards for a USB Audio guide: the app, its FAQ, the repo and the other guides, minus this one."""
    pages = [
        ("/guides/lg-tv-usb-audio-output/", "webOS USB audio output", "LG's hidden Sound Out > USB Device, explained"),
        ("/guides/usb-headset-lg-tv/", "USB headset on an LG TV", "Plug-in headsets on webOS 22 and newer"),
        ("/guides/usb-dac-lg-tv/", "USB DAC on an LG TV", "Hi-fi headphones without the optical port"),
        ("/guides/wireless-gaming-headset-lg-tv/", "Wireless gaming headset", "USB dongle headsets on an LG OLED"),
        ("/guides/lg-tv-no-headphone-jack/", "No headphone jack?", "Wired headphones over USB"),
        ("/guides/usb-speakers-lg-tv/", "USB speakers and sound cards", "Desk speakers and USB sound cards"),
        ("/guides/lg-tv-bluetooth-headphones-delay/", "Bluetooth headphones out of sync", "Why USB fixes the lag"),
        ("/guides/watch-tv-quietly-at-night/", "Watch TV quietly at night", "Headphones without waking the house"),
    ]
    cards = [p for p in pages if not p[0].endswith(f"/{skip}/")][:4]
    return related([("/usb-audio/", "USB Audio", "The app that turns LG's USB sound output on"),
                    ("/usb-audio/faq/", "USB Audio FAQ", "Headsets, TVs, Dolby, updates, turning it off")] + cards +
                   [("https://github.com/ohmybahgosh/WEBOS-USB-AUDIO", "Source on GitHub", "MIT, signed releases")])

UA_STEPS = steps([
    ("Root the TV", 'Follow the <a href="/guides/root-lg-tv-2026/">2026 root guide</a> so the Homebrew Channel is installed.  New to it?  <a href="/install/">The install guide</a> covers root, the Homebrew Channel and the repo.'),
    ("Install USB Audio", 'In the Homebrew Channel, add <code>https://ohmybahgosh.dev/repo</code> as a repository and install <b>USB Audio</b>.'),
    ("Turn USB sound on", 'Open the app and switch <b>USB sound</b> on.  It checks your firmware first, and changes nothing if the output isn\'t there.'),
    ("Plug in and pick it", 'Plug the device in.  The TV switches to it, or pick it at <b>Settings > Sound > Sound Out > Use Wired Speaker > USB Device</b>.'),
])

guide("lg-tv-usb-audio-output",
      title="webOS USB audio: LG's hidden Sound Out > USB Device output",
      keywords=["webos usb audio", "lg tv usb audio output", "lg tv usb device sound out", "lg tv use wired speaker usb device"],
      desc="LG TVs from 2022 on have a hidden USB sound output under Sound Out > Use Wired Speaker > USB Device.  How webOS USB audio works and how to turn it on.",
      card=("webOS USB audio output", "LG's hidden Sound Out > Use Wired Speaker > USB Device, and how to turn it on"),
      h1="LG's hidden webOS USB audio output.",
      lead="Newer LG TVs can send sound to a USB headset, DAC or speaker.  LG built it, then only turned it on for one TV.",
      accent=UA, og=UA_OG, about=UA_ABOUT,
      faq=[
          ("Do LG TVs support USB audio?", "LG's firmware does, from webOS 22 on: the output is called USB Device and sits under Sound Out > Use Wired Speaker.  LG turns it on only for the 42\" OLED Flex.  On other models it's there but hidden, and <a href=\"/usb-audio/\">USB Audio</a> turns it on (root required)."),
          ("Why can't I find USB Device in my Sound Out menu?", "Because LG hasn't enabled it for your model.  Once USB sound is on in the app, the entry appears under Use Wired Speaker with LG's own help text."),
          ("Does it change LG's settings permanently?", "No.  It's applied in memory only and re-applied at boot by a small startup hook.  Turn it off and the TV goes back to your previous output, then to stock."),
          ("Is this the same as webos-usb-dac-audio?", "No.  That project copies the sound to a DAC on Realtek-based TVs.  USB Audio doesn't copy anything: it turns on LG's own output, with the remote's volume and LG's lip sync."),
          ("Does it work on 2021 and older TVs?", "No.  webOS 4 to 6 (2018 to 2021) don't have the output, and the app says so and changes nothing."),
      ],
      body=f"""
{callout("<b>Short answer.</b>  LG TVs from 2022 on have a USB sound output in the firmware.  It's hidden on every model except the 42\" OLED Flex.  On a rooted TV, <a href=\"/usb-audio/\">USB Audio</a> turns LG's own output on.", UA)}
<h2>The menu that isn't there</h2>
<p>Search for USB audio on an LG TV and you'll mostly read that the USB ports only do storage, keyboards and cameras.  That's true of the menus you see.  It isn't true of the firmware.  Every LG firmware read from webOS 22 on (27 firmware files in total) carries an output called <b class="c-wh">USB Device</b>, listed under <b>Settings > Sound > Sound Out > Use Wired Speaker</b>, with its own help text, automatic switching when you plug in, and lip sync.</p>
<p>LG switches it on with a single model setting, and only the 42" OLED Flex ships with it on.  On every other model the same code is there, waiting.</p>
<h2>How USB Audio turns it on</h2>
<p>USB Audio adds that one setting through LG's own configuration service, in memory only.  Nothing is written to LG's saved settings, nothing is copied, and no sound passes through the app.  A startup hook applies it again at every boot.  The result is the stock LG experience the Flex gets:</p>
<ul><li>USB Device appears in Sound Out, with LG's help text.</li>
<li>Plug the device in and the TV switches to it.  Unplug it and the sound goes back to what you had, soundbar included.</li>
<li>The remote's volume works, and so do the volume buttons on the headset.</li>
<li>LG's lip sync setting applies.  The tested headset ran at 48 kHz stereo.</li></ul>
{UA_NEEDS}
<h2>Set it up</h2>
{UA_STEPS}
<h2>What works on it</h2>
{UA_WORKS}
{table(["Device", "Guide"], [
    ["USB headset", '<a href="/guides/usb-headset-lg-tv/">USB headset on an LG TV</a>'],
    ["Wireless gaming headset with a dongle", '<a href="/guides/wireless-gaming-headset-lg-tv/">Gaming headset on an LG OLED</a>'],
    ["USB DAC and wired headphones", '<a href="/guides/usb-dac-lg-tv/">USB DAC on an LG TV</a>'],
    ["USB speakers or a sound card", '<a href="/guides/usb-speakers-lg-tv/">USB speakers and sound cards</a>'],
])}
{UA_LIMITS}
<h2>Turning it off</h2>
<p>Switch <b>USB sound</b> off in the app.  The TV goes back to the output you had before, then the setting is removed, with no restart.  Uninstalling the app leaves a stock TV at the next boot.  More in the <a href="/usb-audio/faq/">USB Audio FAQ</a>.</p>
{ua_related("lg-tv-usb-audio-output")}
""")

guide("usb-headset-lg-tv",
      title="Can you use a USB headset on an LG TV?  Yes, on webOS 22 and newer",
      keywords=["lg tv usb headset", "usb headphones lg tv", "usb headset webos", "plug headset into lg tv usb"],
      desc="LG TVs from 2022 on can play sound through a USB headset using LG's own hidden USB output.  What you need, what works and what doesn't.",
      card=("USB headset on an LG TV", "Plug-in USB headsets on webOS 22 and newer, with the remote's volume"),
      h1="A USB headset on an LG TV.",
      lead="The usual answer is no.  On a 2022 or newer LG TV, the real answer is yes, through LG's own USB sound output.",
      accent=UA, og=UA_OG, about=UA_ABOUT,
      faq=[
          ("Can I plug a USB headset into my LG TV?", "On webOS 22 and newer, yes, once LG's USB sound output is turned on with <a href=\"/usb-audio/\">USB Audio</a>.  That needs a rooted TV with the Homebrew Channel."),
          ("Which USB headsets work?", "Any that work on a PC without installing a driver.  Those are USB Audio Class devices, which is what LG's output supports.  Use Test sound in the app to check."),
          ("Does the headset's volume work?", "Yes.  The remote changes the volume, and so do the headset's own volume buttons."),
          ("Will the headset mic work for apps?", "No.  Only the sound output is used."),
          ("What happens when I unplug it?", "The TV goes back to the output you had before, soundbar included."),
      ],
      body=f"""
{callout("<b>Short answer.</b>  Yes, on LG TVs from 2022 on.  LG's firmware has a USB headset output that's switched off on most models.  <a href=\"/usb-audio/\">USB Audio</a> turns it on, on a rooted TV.", UA)}
<h2>Why everyone says it doesn't work</h2>
<p>Ask on a forum or LG support and you'll hear that the TV's USB ports don't do audio.  For a stock TV, that's what the menus show.  But LG did build USB sound: it's in every firmware from webOS 22 on, and it's turned on for the 42" OLED Flex.  The details are in <a href="/guides/lg-tv-usb-audio-output/">the webOS USB audio output guide</a>.</p>
<h2>What it's like once it's on</h2>
<ul><li>Plug the headset in and the TV switches to it on its own.</li>
<li>It shows as <b>USB Device</b> under Sound Out, so you can switch back and forth in LG's own menu.</li>
<li>The remote's volume works, and the headset's buttons do too.</li>
<li>LG's lip sync setting works, and USB doesn't have Bluetooth's lag.</li>
<li>Unplug it and the sound goes back where it was.</li></ul>
{UA_NEEDS}
<h2>Set it up</h2>
{UA_STEPS}
<h2>Will my headset work?</h2>
{UA_WORKS}
<p>If the headset shows greyed out in LG's menu, it was plugged in before USB sound was on.  Unplug it and plug it back in, or press <b>Use the USB device now</b> in the app.</p>
{UA_LIMITS}
{ua_related("usb-headset-lg-tv")}
""")

guide("usb-dac-lg-tv",
      title="USB DAC on an LG TV: hi-fi and wired headphones without the optical port",
      keywords=["usb dac lg tv", "lg oled usb dac", "lg tv dac headphones", "usb dac webos"],
      desc="Use a USB DAC and wired headphones on an LG TV from 2022 on, straight from a USB port, with LG's own hidden USB output.  No optical cable needed.",
      card=("USB DAC on an LG TV", "Hi-fi and wired headphones over USB, without the optical port"),
      h1="A USB DAC on an LG TV.",
      lead="Most people go optical to a DAC, then to headphones.  On a 2022 or newer LG TV, the DAC can plug straight into USB.",
      accent=UA, og=UA_OG, about=UA_ABOUT,
      faq=[
          ("Can an LG TV output audio to a USB DAC?", "LG TVs from 2022 on have a USB sound output in the firmware.  It's hidden on most models, and <a href=\"/usb-audio/\">USB Audio</a> turns it on (root required).  Then the DAC is a normal Sound Out choice."),
          ("Do I still need an optical DAC?", "Not for the TV's sound.  A USB DAC that works on a PC without a driver plugs into the TV directly, and is powered by the port."),
          ("What sample rate does it use?", "The tested device ran at 48 kHz stereo.  It's PCM stereo, decoded by the TV."),
          ("Can I keep the TV speakers playing too?", "No, it's one output at a time.  If you want both, the copy-based <a href=\"https://github.com/AQ999222/webos-usb-dac-audio\" target=\"_blank\" rel=\"noopener\">webos-usb-dac-audio</a> project is the tool for that."),
          ("Does it pass Dolby through to my DAC?", "No.  USB carries PCM, so the DAC gets decoded stereo."),
      ],
      body=f"""
{callout("<b>Short answer.</b>  On LG TVs from 2022 on, a USB DAC can be the TV's sound output, chosen in LG's own Sound Out menu.  It needs a rooted TV and <a href=\"/usb-audio/\">USB Audio</a>.", UA)}
<h2>Optical or USB</h2>
<p>The usual route to good headphones is the TV's optical port into a DAC with a headphone amp.  It works, but it's another box, another cable and often another power brick, and the TV's volume buttons may not control it.  LG's <a href="/guides/lg-tv-usb-audio-output/">hidden USB output</a> lets a USB DAC take that place instead.</p>
{table(["", "Optical to a DAC", "USB DAC with USB Audio"], [
    ["Cables", "Optical cable, plus DAC power", "One USB cable, powered by the TV"],
    ["Remote volume", "Often fixed level", "Yes"],
    ["Format", "PCM stereo or Dolby bitstream", "PCM stereo only"],
    ["Needs root", "No", "Yes"],
])}
<h2>What you get</h2>
<ul><li>The DAC shows as <b>USB Device</b> in Sound Out and the TV switches to it when you plug in.</li>
<li>The remote controls the volume.</li>
<li>LG's lip sync setting applies.</li>
<li>48 kHz stereo on the tested device.</li></ul>
{UA_NEEDS}
<h2>Set it up</h2>
{UA_STEPS}
<h2>Will my DAC work?</h2>
{UA_WORKS}
<p>Small dongle DACs and desktop DACs with a USB input both count, as long as they don't need a driver on a computer.</p>
{UA_LIMITS}
{ua_related("usb-dac-lg-tv")}
""")

guide("wireless-gaming-headset-lg-tv",
      title="Wireless gaming headset with a USB dongle on an LG OLED",
      keywords=["usb dongle headset lg tv", "steelseries nova lg tv", "gaming headset lg oled", "wireless headset lg tv"],
      desc="Use a wireless gaming headset with a USB dongle on an LG OLED from 2022 on, through LG's own hidden USB output.  Low lag, remote volume, no Bluetooth.",
      card=("Wireless gaming headset on an LG OLED", "USB dongle headsets, without Bluetooth lag"),
      h1="A wireless gaming headset on an LG OLED.",
      lead="Gaming headsets with a USB dongle are built for low lag.  On a 2022 or newer LG TV, the dongle can go straight into the TV.",
      accent=UA, og=UA_OG, about=UA_ABOUT,
      faq=[
          ("Will my wireless gaming headset dongle work in an LG TV?", "If the dongle works on a PC without installing a driver, it's a USB Audio Class device, which is what LG's output uses.  It needs a TV from 2022 on, rooted, with <a href=\"/usb-audio/\">USB Audio</a>."),
          ("Is it lower lag than Bluetooth?", "The dongle uses the headset's own 2.4 GHz link, not Bluetooth, and LG's lip sync setting applies.  That's the point of a dongle headset."),
          ("Does game sound from a console work?", "Yes, the TV decodes everything first, so HDMI inputs, apps and games all come through, as PCM stereo."),
          ("Does the headset mic work for party chat?", "Not through the TV.  Only the sound output is used, so chat stays on the console or PC."),
          ("Will virtual surround work?", "The TV sends stereo, and there's no Sound Mode or EQ on this output.  Surround processing in the headset itself still works."),
      ],
      body=f"""
{callout("<b>Short answer.</b>  A wireless headset with a USB dongle can be your LG OLED's sound output, on TVs from 2022 on.  It needs root and <a href=\"/usb-audio/\">USB Audio</a>, which turns on LG's own USB output.", UA)}
<h2>Why a dongle and not Bluetooth</h2>
<p>Bluetooth headphones on a TV are fine for shows and painful for games, because the delay is easy to feel.  Gaming headsets solve that with their own wireless link and a USB dongle.  The catch has always been that the dongle needs something to plug into: a PC, a console, or a stand-alone base station.  With LG's <a href="/guides/lg-tv-usb-audio-output/">USB output</a> turned on, the TV is that something.</p>
<h2>What it's like</h2>
<ul><li>Plug the dongle into a TV USB port.  The TV switches to it.</li>
<li>The remote changes the volume, and so does the headset's wheel or buttons.</li>
<li>Every source comes through: games over HDMI, streaming apps, live TV.</li>
<li>LG's lip sync setting is there if you want to fine-tune.</li></ul>
{UA_NEEDS}
<h2>Set it up</h2>
{UA_STEPS}
<h2>Which headsets?</h2>
{UA_WORKS}
<p>Some dongles have a console mode switch.  If yours has a PC mode, use that, since it's the mode that works without a driver.</p>
{UA_LIMITS}
{ua_related("wireless-gaming-headset-lg-tv")}
""")

guide("lg-tv-no-headphone-jack",
      title="LG TV with no headphone jack?  Plug wired headphones into USB",
      keywords=["lg oled headphone jack", "wired headphones lg tv", "lg tv no headphone jack", "lg tv headphone output"],
      desc="Some newer LG TVs have no headphone jack.  On LG TVs from 2022 on, wired headphones can use a USB port instead, through LG's own hidden USB output.",
      card=("LG TV with no headphone jack?", "Wired headphones over USB instead"),
      h1="No headphone jack?  Use USB.",
      lead="Some recent LG OLEDs dropped the 3.5 mm jack.  A small USB adapter brings wired headphones back.",
      accent=UA, og=UA_OG, about=UA_ABOUT,
      faq=[
          ("Does my LG OLED have a headphone jack?", "Some models do and some recent ones don't.  Check the back panel or the spec sheet for a 3.5 mm or Line Out jack."),
          ("How do I connect wired headphones without a jack?", "Use a small USB headphone adapter or USB DAC.  On TVs from 2022 on, rooted, <a href=\"/usb-audio/\">USB Audio</a> turns on LG's USB output so the adapter becomes the TV's sound."),
          ("What adapter do I need?", "Any USB to 3.5 mm adapter or USB DAC that works on a PC without a driver.  USB-C adapters need a USB-A to C adapter or cable for the TV's port."),
          ("Can I use the remote to change the headphone volume?", "Yes, the remote's volume works on this output."),
          ("Is there an option without root?", "Bluetooth headphones, a soundbar's headphone jack, or an optical DAC.  USB needs root."),
      ],
      body=f"""
{callout("<b>Short answer.</b>  On an LG TV from 2022 on, a USB headphone adapter or DAC can stand in for the missing jack.  It needs a rooted TV and <a href=\"/usb-audio/\">USB Audio</a>, which turns on LG's own USB output.", UA)}
<h2>The jack that went missing</h2>
<p>LG has been trimming ports, and some recent OLEDs ship with no 3.5 mm headphone jack at all.  The usual workarounds are Bluetooth, which lags, or an optical DAC, which is another box.  There's a third: LG TVs from 2022 on have a <a href="/guides/lg-tv-usb-audio-output/">USB sound output</a> in the firmware, and it takes a cheap USB headphone adapter.</p>
{table(["Option", "Lag", "Remote volume", "Needs root"], [
    ["Bluetooth headphones", "Noticeable", "Yes", "No"],
    ["Optical DAC", "Low", "Often not", "No"],
    ["USB adapter with USB Audio", "Low, with lip sync", "Yes", "Yes"],
])}
<h2>What you need</h2>
<ul><li>A USB headphone adapter or small USB DAC.  Some are no bigger than a thumb drive.</li>
<li>Your wired headphones.</li>
<li>A rooted TV with USB Audio installed.</li></ul>
{UA_NEEDS}
<h2>Set it up</h2>
{UA_STEPS}
<h2>Which adapters work?</h2>
{UA_WORKS}
<p>Want better sound than a basic dongle?  See <a href="/guides/usb-dac-lg-tv/">USB DAC on an LG TV</a>.</p>
{UA_LIMITS}
{ua_related("lg-tv-no-headphone-jack")}
""")

guide("usb-speakers-lg-tv",
      title="USB speakers and sound cards on an LG TV",
      keywords=["usb speakers lg tv", "usb sound card lg tv", "usb audio interface lg tv", "computer speakers lg tv"],
      desc="Use USB-powered speakers or a USB sound card as an LG TV's sound output, on TVs from 2022 on, through LG's own hidden USB output.",
      card=("USB speakers and sound cards", "Desk speakers, sound cards and interfaces as the TV's output"),
      h1="USB speakers and sound cards on an LG TV.",
      lead="A TV in a bedroom, office or gaming nook often has a pair of USB desk speakers right next to it.  On a 2022 or newer LG TV, they can be its speakers.",
      accent=UA, og=UA_OG, about=UA_ABOUT,
      faq=[
          ("Can I use USB speakers with an LG TV?", "On TVs from 2022 on, yes, once <a href=\"/usb-audio/\">USB Audio</a> turns on LG's USB output (root required).  Speakers that take sound over USB, not just power, are the ones that work."),
          ("My speakers only use USB for power.", "Then they take sound over a 3.5 mm cable.  Plug that into a USB sound card and the sound card becomes the output."),
          ("Can I use a USB audio interface?", "If it works on a PC without installing a driver, it's a USB Audio Class device and should work.  The TV sends stereo to its first outputs."),
          ("Can I get surround from a USB sound card?", "No, this output is PCM stereo only."),
          ("Does the remote control the speaker volume?", "Yes, the remote's volume works on this output."),
      ],
      body=f"""
{callout("<b>Short answer.</b>  USB speakers, USB sound cards and simple audio interfaces can be an LG TV's sound output, on TVs from 2022 on.  It needs root and <a href=\"/usb-audio/\">USB Audio</a>.", UA)}
<h2>Sound over USB, or just power?</h2>
<p>Not every speaker with a USB cable takes sound over it.  Many cheap desk speakers only draw power from USB and get their sound through a separate 3.5 mm plug.  That's fine: plug the 3.5 mm into a USB sound card and use the sound card as the output.</p>
{table(["What you have", "What to plug into the TV"], [
    ["Speakers with sound over USB", "The speakers' USB cable"],
    ["Speakers with USB power and a 3.5 mm plug", "A USB sound card, with the speakers' 3.5 mm in its output"],
    ["Powered monitors", "A USB audio interface or DAC"],
])}
<h2>How it works</h2>
<p>LG TVs from 2022 on have a <a href="/guides/lg-tv-usb-audio-output/">hidden USB sound output</a>.  USB Audio turns it on, so the speakers show up as <b>USB Device</b> under Sound Out.  The TV switches to them when they're plugged in, the remote's volume works, and unplugging goes back to what you had.</p>
{UA_NEEDS}
<h2>Set it up</h2>
{UA_STEPS}
<h2>Which devices work?</h2>
{UA_WORKS}
{UA_LIMITS}
{ua_related("usb-speakers-lg-tv")}
""")

guide("lg-tv-bluetooth-headphones-delay",
      title="LG TV Bluetooth headphones out of sync?  Use a USB headset instead",
      keywords=["lg tv bluetooth headphones delay", "lg tv headphones lip sync", "bluetooth audio lag lg tv", "lg tv audio delay headphones"],
      desc="Bluetooth headphones on an LG TV can lag behind the picture.  Try LG's lip sync settings first, or switch to a USB headset on LG TVs from 2022 on.",
      card=("Bluetooth headphones out of sync", "Why Bluetooth lags on LG TVs, and the USB fix"),
      h1="Bluetooth headphones out of sync.",
      lead="Lips move, then the words arrive.  Here's why Bluetooth lags on an LG TV, what to try first, and why USB doesn't have the problem.",
      accent=UA, og=UA_OG, about=UA_ABOUT,
      faq=[
          ("Why are my Bluetooth headphones delayed on my LG TV?", "Bluetooth compresses the sound and buffers it, which adds delay.  How much depends on the headphones and codec."),
          ("How do I fix Bluetooth lip sync on an LG TV?", "Go to Settings > All Settings > Sound > Advanced Settings > Match Screen and Sound (on 2020 and older TVs it's AV Sync Adjustment, under Additional Settings).  It shifts the sound against the picture.  It helps for some headphones and not others."),
          ("Is a USB headset better for lip sync?", "Yes.  USB is wired or uses the headset's own low-lag dongle, and LG's lip sync setting applies.  On TVs from 2022 on, rooted, <a href=\"/usb-audio/\">USB Audio</a> turns LG's USB output on."),
          ("Do I need root for this?", "For USB sound, yes.  The Bluetooth settings need nothing extra."),
          ("Does it work on older LG TVs?", "USB sound needs webOS 22 or newer (2022 on).  2018 to 2021 TVs don't have the output."),
      ],
      body=f"""
{callout("<b>Short answer.</b>  Bluetooth adds delay.  Try LG's Match Screen and Sound setting first.  If it still drifts, a USB headset or dongle headset avoids Bluetooth altogether, on LG TVs from 2022 on with <a href=\"/usb-audio/\">USB Audio</a>.", UA)}
<h2>Why Bluetooth lags</h2>
<p>Bluetooth audio has to be compressed, sent in packets, buffered and decoded in the headphones.  Each step adds a little delay.  For music nobody notices.  Against a face on screen, a fraction of a second is easy to see, and fast games make it worse.</p>
<h2>Try these first</h2>
<ul><li><b class="c-wh">Match Screen and Sound.</b>  At <b>Settings > All Settings > Sound > Advanced Settings</b>, it shifts the sound against the picture.  Worth a try.  (2020 and older TVs call it AV Sync Adjustment, under Additional Settings.)</li>
<li><b class="c-wh">Turn off extra processing</b> in the headphones' app, if they have one.</li>
<li><b class="c-wh">Re-pair</b> the headphones, and keep the TV close and unobstructed.</li></ul>
<h2>Or skip Bluetooth</h2>
<p>LG TVs from 2022 on have a <a href="/guides/lg-tv-usb-audio-output/">USB sound output</a> hidden in the firmware.  With it turned on, a wired USB headset, a USB DAC with wired headphones, or a <a href="/guides/wireless-gaming-headset-lg-tv/">wireless gaming headset with a dongle</a> plugs into the TV directly.  No Bluetooth stack, no codec, and LG's lip sync setting still applies.</p>
{table(["", "Bluetooth", "USB with USB Audio"], [
    ["Delay", "Depends on headphones, often noticeable", "Low"],
    ["Remote volume", "Yes", "Yes"],
    ["Wireless", "Yes", "With a dongle headset"],
    ["Needs root", "No", "Yes"],
])}
{UA_NEEDS}
<h2>Set it up</h2>
{UA_STEPS}
<h2>Which headsets work?</h2>
{UA_WORKS}
{UA_LIMITS}
{ua_related("lg-tv-bluetooth-headphones-delay")}
""")

guide("watch-tv-quietly-at-night",
      title="Watch an LG TV quietly at night: headphones without waking the house",
      keywords=["watch tv at night headphones", "lg tv night mode headphones", "quiet tv headphones", "watch tv without waking anyone"],
      desc="Watch an LG TV late at night without disturbing anyone: Bluetooth, optical, and on LG TVs from 2022 on, a plug-in USB headset that switches over by itself.",
      card=("Watch TV quietly at night", "Headphones on an LG TV without waking the house"),
      h1="Watch TV quietly at night.",
      lead="Everyone's asleep and you're not.  The ways to get an LG TV's sound into headphones, and the one that switches over the moment you plug in.",
      accent=UA, og=UA_OG, about=UA_ABOUT,
      faq=[
          ("How do I watch TV at night without waking anyone?", "Send the sound to headphones.  On an LG TV that's Bluetooth, the headphone jack if your model has one, an optical DAC, or on TVs from 2022 on a USB headset with <a href=\"/usb-audio/\">USB Audio</a>."),
          ("Will the TV speakers stay off with headphones?", "Yes, with a USB headset the sound goes to USB instead of the speakers.  It's one output at a time."),
          ("What happens in the morning when I unplug?", "The TV goes back to the output you had before, soundbar included.  Nothing to change in the menus."),
          ("Can I lower the volume with the remote?", "Yes, the remote's volume works on the USB output."),
          ("Does it need root?", "The USB route does.  Bluetooth and optical don't."),
      ],
      body=f"""
{callout("<b>Short answer.</b>  Headphones.  The easiest on an LG TV from 2022 on is a USB headset: plug it in and the TV switches to it, unplug it and the speakers or soundbar come back.  It needs root and <a href=\"/usb-audio/\">USB Audio</a>.", UA)}
<h2>Your options</h2>
{table(["Option", "Good", "Not so good"], [
    ["Bluetooth headphones", "Wireless, no root", "Pairing, battery, <a href=\"/guides/lg-tv-bluetooth-headphones-delay/\">lip sync lag</a>"],
    ["Headphone jack", "Simple", "Missing on <a href=\"/guides/lg-tv-no-headphone-jack/\">some recent models</a>"],
    ["Optical DAC", "Good sound", "Another box and cable"],
    ["USB headset with USB Audio", "Plug in, it switches.  Remote volume.", "Needs root, PCM stereo only"],
])}
<h2>The plug-in routine</h2>
<p>LG TVs from 2022 on have a <a href="/guides/lg-tv-usb-audio-output/">USB sound output</a> in the firmware.  With it turned on, late nights go like this:</p>
<ul><li>Plug a USB headset, or a <a href="/guides/wireless-gaming-headset-lg-tv/">wireless headset's dongle</a>, into the TV.  The speakers go quiet and the sound moves to the headset.</li>
<li>Use the remote as usual for volume.</li>
<li>In the morning, unplug it.  The sound goes back to the speakers or soundbar you had.</li></ul>
<p>A long USB extension cable lets a wired headset reach the couch.</p>
{UA_NEEDS}
<h2>Set it up</h2>
{UA_STEPS}
<h2>Which headsets?</h2>
{UA_WORKS}
{UA_LIMITS}
{ua_related("watch-tv-quietly-at-night")}
""")

add("/guides/",
    title="Guides for rooted LG webOS TVs · ohmybahgosh.dev",
    desc="How-tos for rooted LG webOS TVs: faster wired Ethernet, which USB adapter to buy, SSH, Homebrew Channel repositories and an IPTV player with a real guide.",
    trail=[HOME, ("Guides", "/guides/")],
    ld=[{"@type": "CollectionPage", "name": "Guides for rooted LG webOS TVs", "url": SITE + "/guides/",
         "hasPart": [{"@type": "TechArticle", "name": t, "url": SITE + p} for p, t, _ in GUIDES]}],
    body=head("$ ls guides/", "Guides.", "How-tos for rooted LG TVs, from the questions that come up most around these apps.") +
         doc('<div class="gcards">' + "".join(f'<a class="card gcard" href="{p}"><b>{t}</b><span>{d}</span></a>' for p, t, d in GUIDES) +
             '<a class="card gcard" href="/install/"><b>Install guide</b><span>Root, the Homebrew Channel, the repo, and which app works on which TV</span></a></div>'))

# =====================================================================================  app FAQs
def app_faq(slug, name, title, desc, intro, qas, accent, og):
    path = f"/{slug}/faq/"
    body = head(f"$ man {slug.split('-')[0] if slug != 'lg-usb-2-eth0' else slug}", f"{name} FAQ.", intro, accent) + doc(
        faq_html(qas) + related([(f"/{slug}/", name, "The project page"), ("/install/", "Install guide", "Root, Homebrew Channel, repo"), ("/guides/", "Guides", "How-tos for rooted LG TVs")]), accent)
    add(path, title=title, desc=desc, trail=[HOME, (name, f"/{slug}/"), ("FAQ", path)], ld=[faq_ld(qas)], body=body, og_image=og)

app_faq("tivibro", "TiviBro", "TiviBro FAQ: install, providers, backups and privacy",
        "Answers about TiviBro, the free IPTV player for LG webOS, Android TV and Fire TV: root or not, providers, the phone app, backups, updates and privacy.",
        "Quick answers.  The full user guide lives on <a href=\"https://tivibro.app\" target=\"_blank\" rel=\"noopener\">tivibro.app</a>.", IPTV_FAQ[1:] + [
    ("Does TiviBro run on Android TV, Google TV or Fire TV?", "Yes, since alpha 278, free with every feature, plus the box's own player for Dolby, DTS and HDR, and Multiview with up to four channels.  It needs Android 8 or newer, which on Fire TV means Fire OS 7 or 8.  Type <code>tivibro.app/tv</code> into Downloader: see <a href=\"/guides/tivibro-android-tv-fire-tv/\">TiviBro on Android TV and Fire TV</a>."),
    ("Does TiviBro come with channels?", "No.  It plays the Xtream Codes, M3U or Stalker portal subscription you already have, with its XMLTV guide, or your own Tvheadend server."),
    ("How do I install it?", "On a rooted TV, add <code>https://tivibro.app/repo</code> or <code>https://ohmybahgosh.dev/repo</code> to the Homebrew Channel, or run <code>curl -fsSL https://tivibro.app/install | sh</code> over SSH.  Without root, use LG's Developer Mode."),
    ("Is there a phone app?", "Yes, for Android.  It's a remote, plays your channels and media on the TV, opens the web editor, and turns the TV on over the network and Bluetooth.  Download the APK from <a href=\"https://tivibro.app/apk/\" target=\"_blank\" rel=\"noopener\">tivibro.app/apk</a>."),
    ("Can I edit my channels from a computer?", "Yes.  Open <b>Edit on phone</b> on the TV for a QR code, an address and a password.  The web editor hides, sorts, renames and copies channels, and changes are drafts until you press <b>Send to TV</b>."),
    ("How do backups work?", "Everything goes into one file locked with a passphrase you choose (AES-256-GCM), from the TV, the phone app or the web editor.  A brand-new TV can restore it from its first screen."),
    ("Do my provider logins leave the TV?", "No.  The web editor only sees server names, logs mask usernames and passwords, and problem reports replace server names before anything is sent."),
    ("My TV can't play DTS or Dolby TrueHD.", "LG TVs from 2020 to 2022 can't play DTS, and none plays TrueHD.  TiviBro picks another track in your language, or converts the sound to Dolby Digital while you watch."),
], "#5b8cff", "/assets/og/tivibro.png")

app_faq("lg-usb-2-eth0", "LG-USB-2-ETH0", "LG-USB-2-ETH0 FAQ: USB Ethernet as eth0 on LG TVs",
        "Answers about LG-USB-2-ETH0: firmware updates, Wi-Fi, waking the TV over the network, drivers, two adapters and how to undo it.",
        "Making a USB Ethernet adapter the TV's <code>eth0</code>, answered.", [
    ("What does it do?", "It makes a USB Ethernet adapter the TV's <code>eth0</code>, the interface webOS and its apps expect, and parks the 100 Mbit/s built-in port as <code>eth2</code>.  Settings show the wired connection and apps use the faster link."),
    ("How much faster is it?", "About 250 to 330 Mbit/s over the USB 2.0 ports most LG TVs have, against about 95 for the built-in port.  See <a href=\"/guides/lg-tv-ethernet-100mbps/\">LG TV Ethernet stuck at 100 Mbps</a>."),
    ("Does it survive a firmware update?", "The hook lives in the Homebrew Channel's folder, so it stays as long as root does.  If an update removes root, the TV just goes back to the built-in port.  Current firmware can't be rooted again, so keep updates off."),
    ("Does it change my network settings?", "No.  webOS still sets up the wired connection.  Only the interface names change, unless you turn on the Wi-Fi backup or Block updates harder."),
    ("Can I still turn the TV on over the network?", "Not through the adapter: standby resets the TV's USB ports.  Leave Wi-Fi connected and send the wake-up to the Wi-Fi MAC address, which <code>status</code> prints.  If your TV drops off Wi-Fi in standby, turns Wi-Fi off with the adapter in, or moves traffic to Wi-Fi, turn on <b>Wi-Fi wake in standby</b>: see <a href=\"/guides/lg-tv-wake-on-lan/\">Wake on LAN with a USB adapter</a>."),
    ("My adapter isn't detected.", "The kernel likely has no driver for its chip.  <code>get-driver</code> offers one built for your exact kernel when one is known, and <code>test-driver</code> one waiting for testers.  More than 350 are built, for over 50 LG kernels from webOS 3.5 to webOS 25."),
    ("Can I use two adapters?", "Yes.  Pin the one you want with <code>--mac</code>.  Otherwise the first adapter with a cable in wins."),
    ("How do I undo it?", "Press <b>Turn everything off</b> in the TV app before removing it, or run <code>sh LG-USB-2-ETH0.sh uninstall --now</code>.  No system files are touched."),
], "#3ddc97", "/assets/og/lg-usb-2-eth0.png")

app_faq("webos-entware-installer", "Entware", "Entware on LG webOS FAQ: install, packages and add-ons",
        "Answers about Entware on rooted LG webOS TVs: requirements, 32-bit or 64-bit, add-ons, the phone dashboard, reboots and uninstalling.",
        "Linux packages and a real shell on a rooted LG TV, answered.", [
    ("What is Entware?", "A package manager for embedded Linux devices, with over a thousand packages.  On a rooted LG TV it gives you <code>opkg</code>, a bash shell and tools like htop, tmux, git and Python."),
    ("What do I need?", "A rooted LG TV with the Homebrew Channel, an internet connection on the TV and about 50 MB free.  SSH is only needed for the shell: the TV app doesn't need it."),
    ("Which TVs does it support?", "webOS 23, 24 and 25 are the main targets, and webOS 4 and up should work.  Both 64-bit and 32-bit kernels are supported."),
    ("Why 32-bit or 64-bit?", "Every LG TV runs a 32-bit system, but Entware brings its own libraries, so only the kernel matters.  A 64-bit kernel gets the faster <code>aarch64</code> build, a 32-bit one <code>armv7</code>."),
    ("What are add-ons?", "25 one-press setups, each with what it needs on webOS: tools like git and Python, and network services like Tailscale, Samba, File Browser, a DLNA media server, Transmission and Syncthing."),
    ("Can I manage it from my phone?", "Yes.  <b>Add-ons > Manage from your phone</b> shows a QR code that opens a dashboard on your phone, signed in, for add-ons and passwords."),
    ("Does it survive a reboot?", "Yes.  A boot script from the Homebrew Channel mounts it at every start."),
    ("Does the app phone home?", "No.  It only talks to GitHub, to check for and download its own updates."),
], "#ff3ea5", "/assets/og/webos-entware-installer.png")

app_faq("ssh-doctor", "SSH Doctor", "SSH Doctor FAQ: fix SSH on rooted LG webOS TVs",
        "Answers about SSH Doctor: how it works when SSH is broken, the alpine password, pairing a key, changing the port, keys only and SFTP.",
        "Fixing SSH on a rooted LG TV from the TV itself, answered.", SSH_FAQ[:3] + [
    ("How can it fix SSH if SSH is broken?", "It's a TV app that runs as root through the Homebrew Channel, not over SSH, so it works with just the remote."),
    ("How does pairing a key work?", "Choose <b>Set up a key</b> on the TV, scan the QR code or open the address on your computer or phone, enter the short code, and upload a public key or let the browser make one.  The private key never leaves your device."),
    ("Can I set my own root password?", "Yes, on the TV or from your phone.  It's turned into a SHA-512 crypt hash first, so the password itself is never sent over the network or saved on the TV."),
    ("Can I move SSH off port 22?", "Yes.  The old port stays open alongside the new one until you've logged in on the new one, so a typo can't lock you out."),
    ("Does it change system files?", "No.  Settings live in the Homebrew Channel's folders, a backup is kept before every change, and <b>Reset to Homebrew Channel defaults</b> removes all of it."),
    ('What happens to my keys after a factory reset?', "They're gone with everything else, unless you saved them first.  In Tools, <b>Save or restore my setup</b> puts your keys, the TV's own SSH keys, your settings and your password's hash on a USB drive.  After rooting again, put them back: logins work as before, and computers don't warn that the TV changed."),
    ("Can it tell if my TV's SSH is open to the internet?", "Yes, if your router has UPnP on.  Each time the app opens, it asks the router which ports it forwards, and warns if the TV's SSH or telnet is one of them.  <b>Close it on the router</b> takes those forwards off.  Forwards set up by hand in the router usually aren't listed, so check its port forwarding page too."),
    ("SSH didn't come back after a restart.  Can it fix that by itself?", "Turn on <b>Fix SSH at startup</b> in the Settings tab.  After every restart it checks that SSH came up, starts it if it didn't, and fixes keys file permissions the SSH server would refuse.  The main screen tells you when it had to."),
    ('Can I copy the login command on my phone instead of typing it?', "Yes.  <b>How to log in</b>, <b>Report for getting help</b> and the TV's fingerprints show a QR code.  Scan it and your phone opens a page with everything ready to copy, one tap each: the login command for Mac, Linux, Windows, PuTTY or SFTP, an <b>Open in an SSH app</b> link, the <code>ssh-keygen -R</code> line for a changed host key, an SSH config and the keys that can log in.  It's read only and stops when you close that screen on the TV."),
    ('How do I update SSH Doctor?', "From the app.  Each time it opens, it checks GitHub for a newer release and offers <b>Update to v…</b> with what's new.  The Homebrew Channel installs it after checking the download's SHA-256, then SSH Doctor opens again by itself and shows what changed.  More, <b>Updates</b> checks by hand."),
    ('Should I use my key or a password in WinSCP or FileZilla?', "Whichever you log in with over SSH: <b>File transfer</b> in Tools says which one this TV takes.  With a key, pick your private key file in the program (WinSCP and FileZilla offer to convert an OpenSSH key).  With a password, it's <code>alpine</code> or the one you set.  The host, port and user are the same as for SSH."),
], "#2dd4bf", "/assets/og/ssh-doctor.png")

app_faq("fw-block", "FW Block", "FW Block FAQ: block LG firmware updates on rooted webOS TVs",
        "Answers about FW Block: what it blocks, phone apps and casting, LG-USB-2-ETH0, the Homebrew Channel's switch, backups, updates and uninstalling.",
        "Blocking LG firmware updates on a rooted TV, answered.", [
    ("What does FW Block block?", "webOS's update check and Automatic software update, an update webOS already found, all six LG update servers, the address the updater reaches with no name (<code>156.147.69.32</code>), LG Remote Support, phone app updates, and a download that starts anyway.  It checks all of it every 10 minutes and at every start."),
    ("Isn't the Homebrew Channel's Block system updates enough?", "It covers four servers.  The updater also knows <code>nsu.lge.com</code> and <code>snu-dev.lge.com</code>, reaches an address with no name, and checks on its own, and none of that touches Remote Support or phone apps.  FW Block keeps the Homebrew Channel's block and adds the rest."),
    ("Will casting and the phone remote still work?", "Yes.  Only the update service's update calls are taken away from paired phones.  Every other phone call is unchanged, checked with LG's own gateway code on webOS 25 and 26."),
    ("I use LG-USB-2-ETH0.  Do I need FW Block?", "No.  Newer LG-USB-2-ETH0 versions block everything FW Block does.  With both installed, FW Block shows that LG-USB-2-ETH0 keeps each block and takes over only if that one is turned off."),
    ("Does turning FW Block off turn the others off?", "No.  It removes only what it added.  LG-USB-2-ETH0's and the Homebrew Channel's blocks stay as they were."),
    ("What are the backups for?", "Before it turns on, restores or updates, it saves webOS's update settings, its own switches, <code>/etc/hosts</code>, the phone gateway's file and the firewall's rules.  <b>Backups</b> in the app puts one back."),
    ("How does it update?", "The app checks GitHub when it opens, and <b>Updates</b> installs a new version through the Homebrew Channel, only if the release is signed with the project's key."),
    ("What happens if I uninstall it?", "It notices within about 30 seconds and undoes everything it added, then removes its startup hook and folder."),
    ("Was FW Block written by AI?", "Partly, and openly.  It's written with AI coding agents (Claude), directed, reviewed and tested by OhMyBahGosh.  Nothing ships until it runs on a real TV, 58 tests run on every push, and releases are signed.  <a href=\"/#built\">How these are built</a>."),
], "#ff2d55", "/assets/og/fw-block.png")

app_faq("usb-audio", "USB Audio", "USB Audio FAQ: USB headsets and speakers on rooted LG TVs",
        "Answers about USB Audio: LG's own USB sound output, which headsets and TVs work, Sound Mode, Dolby, TiviBro, firmware updates and turning it off.",
        "USB headsets, speakers and DACs on a rooted LG TV, answered.", [
    ("Is this LG's own feature?", "Yes.  The output, its menu entry (Settings, Sound, Sound Out, Use Wired Speaker, USB Device), its help text, the automatic switching and the lip sync are all LG's, in every LG firmware read from webOS 22 on.  LG turns it on only for the 42\" OLED Flex.  USB Audio turns it on the same way for other TVs."),
    ("Was this the first?", "No.  exkc's <a href=\"https://git.exkc.moe/qvh/moe.exkc.hackprofiles\">hackprofiles</a> published the USB audio lock first, on Nov 19, 2026.  It fakes LG's newer <code>systemprofile</code> flag (<code>audioRenderer.enableUsbSoundOutput</code>) for LG services patched to ask it.  We didn't know about it while building USB Audio, and found the lock on our own: configd's <code>usbSoundOutput</code>, which LG's sound daemon reads on webOS 22 to 25, so it works without patching LG's services.  exkc also pointed out that webOS 26 reads the switch from systemprofile, which our first survey missed, and that led to USB Audio's webOS 26 support in 1.0.4, with its own method.  Different routes to the same LG feature."),
    ("How is this different from other USB audio projects?", "Projects like <a href=\"https://github.com/AQ999222/webos-usb-dac-audio\">webos-usb-dac-audio</a> copy the TV's sound as it plays and pipe it to a USB DAC (on Realtek-based TVs), and <a href=\"https://github.com/nickvsnetworking/webos-audiostream-remote\">webos-audiostream-remote</a> streams it over Wi-Fi.  They're good tools, and the way to go if you want the TV speakers and a DAC playing together.  USB Audio doesn't copy anything: it turns on LG's own USB output, so the TV sends its sound to USB itself, picked in LG's Sound Out menu, with the remote's volume and lip sync.  It's one output at a time, the way LG built it."),
    ("Will my USB headset work?", "If it works on a computer without installing a driver, it very likely does.  Gaming headsets with a USB dongle, USB speakers, USB sound cards and USB DACs are all USB Audio Class devices.  Try it with <b>Test sound</b> in the app."),
    ("Which TVs does it work on?", "LG TVs from 2022 on, webOS 22 to 26: every firmware read has the output.  It runs on a real 2022 C2 with webOS 25.  2018 to 2021 TVs don't have the output, and the app says so and changes nothing."),
    ("Why does Sound Mode say \"Not Supported\"?", "That's LG's: this output has no sound modes or equalizer, the same as on the OLED Flex.  Use the device's own settings instead."),
    ("The headset is greyed out in LG's menu.", "It was plugged in before USB sound was on.  Unplug it and plug it in again, or press <b>Use the USB device now</b> in the app."),
    ("Does it pass Dolby Atmos or Dolby Digital through?", "No, USB carries plain PCM.  The TV decodes everything first, so you hear every app and input, but not as a bitstream."),
    ("What happens when I unplug the headset?", "The sound goes back to what you had before.  LG sometimes picks plain TV Speaker there, so USB Audio puts back the output you had, soundbar included."),
    ("I also use TiviBro.", "TiviBro is getting the same switch.  It's one switch on the TV, so the two share it: neither turns it off while the other still uses it, and the app shows who turned it on."),
    ("Does it survive a firmware update?", "USB Audio keeps nothing in LG's saved settings, so a firmware update starts clean.  If root and the Homebrew Channel survive, the startup hook turns it on again.  It checks first, so if a firmware ever drops the output, it says so and changes nothing."),
    ("How do I turn it off or remove it?", "Turn <b>USB sound</b> off in the app: the sound goes back to your previous output, then the TV is stock again, without a restart.  Removing the app does the same at the next start."),
    ("Was USB Audio written by AI?", "Partly, and openly.  It's written with AI coding agents (Claude), directed, reviewed and tested by OhMyBahGosh.  Nothing ships until it runs on a real TV, 60 tests run on every push, and releases are signed.  <a href=\"/#built\">How these are built</a>."),
], "#a78bfa", "/assets/og/usb-audio.png")

app_faq("luna-atlas", "Luna Atlas", "Luna Atlas FAQ: luna-send on LG webOS TVs",
        "Answers about luna-send and Luna Atlas: what the Luna Service Bus is, running commands, access levels, dangerous methods and where the data comes from.",
        "luna-send and the catalog, answered.", [
    ("What is luna-send?", "The command-line tool every LG webOS TV ships to talk to the Luna Service Bus, the internal message bus every system service listens on: power, apps, inputs, picture and sound, Wi-Fi, notifications and hundreds more."),
    ("What do I need to run a command?", "A rooted TV, or LG's Developer Mode, and a shell on the TV.  Browsing the catalog needs nothing."),
    ("What do public, private and the other access levels mean?", "Public methods are open to normal apps.  Private ones are for LG's own apps and services, and need root or a privileged caller.  Some are only reachable as root, and SSAP methods are the ones LG's remote-control API exposes."),
    ("Why does luna-send say permission denied?",
     "Usually the method is private: it's for LG's own apps and services, and a normal caller isn't allowed.  Each method in the catalog shows its access level.  Private methods need root, and Developer Mode's shell isn't root."),
    ("Is it safe to run these?", "Many calls change settings, inputs or power, and a few can reset the TV, wipe data or brick it.  Those are flagged dangerous.  Running one from the catalog is exactly as safe as typing the same <code>luna-send</code> yourself."),
    ("Where does the data come from?", "LG's webOS TV and webOS OSE docs, the homebrew and remote-control community, and the service list introspected from a rooted TV.  Each method says whether it's documented or inferred."),
    ("Is there a command-line version?", "Yes, <code>luna-atlas.sh</code> in the GitHub repo can search, show and run methods over SSH, with tab completion.  It's an early preview."),
    ("Can I browse by what a command does?", "Yes: <a href=\"/luna-atlas/categories/\">browse by category</a>, or start from <a href=\"/luna-atlas/examples/\">common luna-send examples</a>."),
], "#33e1ff", "/assets/og/luna-atlas.png")

# =====================================================================================  tour video page
CHAPTERS = [  # start, end, key, name, what it covers
    (4, 44, "tivibro", "TiviBro", [
        ("The guide is the home screen", "Preview in the window, OK again for fullscreen."),
        ("Xtream Codes or M3U", "Runs on the TV itself, webOS 4 and newer."),
        ("Edit on your computer or phone", "Hide, sort and rename hundreds of channels, then Send to TV.  The TV picks it up in seconds."),
        ("Set up from your phone", "Scan the code on the first screen and type your login with a real keyboard."),
        ("A remote in your pocket", "The Android app: Play on TV, volume, My media, and Turn on over the network."),
        ("Catch-up, My teams, My media and search", "Rewind the guide, your teams' games from every channel, DLNA, WebDAV and Dropbox, and one search across everything.")]),
    (44, 67, "eth0", "LG-USB-2-ETH0", [
        ("eth0, not eth1", "Apps and settings see a wired link.  Streaming apps like Paramount+ refuse to play over eth1."),
        ("Set and forget", "Runs at every boot, follows plug and unplug, with Wi-Fi as a backup."),
        ("Speed", "About 95 Mbit/s built in, 280 over USB, measured with the app's own speed test."),
        ("Drivers", "Hundreds of drivers built for LG's kernels.  It finds, checks and loads the one for your TV.")]),
    (67, 88, "entware-installer", "Entware", [
        ("Packages", "1,100+ packages in plain categories, each with its own page."),
        ("Shell", "A real bash shell over SSH, plus ent and tv commands."),
        ("Add-ons", "25 one-press add-ons: Tailscale, Samba, File Browser, Syncthing and more."),
        ("Phone dashboard", "Manage add-ons and passwords from your phone.")]),
    (88, 109, "ssh-doctor", "SSH Doctor", [
        ("Check", "Finds out why SSH stopped working.  Runs through the Homebrew Channel, so it works when SSH doesn't."),
        ("Repair", "One button per fix, each with a backup and an undo."),
        ("Pairing code", "Add your computer's key with a short code."),
        ("Your password", "Set root's password from your phone, hashed first.")]),
    (109, 126, "luna-atlas", "Luna Atlas", [
        ("The catalog", "Every luna-send method, across 501 services."),
        ("Every method", "Parameters, access level and a ready-to-run command.  Search it, filter it, link to it.")]),
]
ICON = {"tivibro": "tivibro", "eth0": "eth0", "entware-installer": "entware", "ssh-doctor": "ssh-doctor", "luna-atlas": "luna-atlas"}
PAGEURL = {"tivibro": "/tivibro/", "eth0": "/lg-usb-2-eth0/", "entware-installer": "/webos-entware-installer/", "ssh-doctor": "/ssh-doctor/", "luna-atlas": "/luna-atlas/"}
def mmss(t): return f"{t // 60}:{t % 60:02d}"
transcript = "  ".join(f"{name}. " + "  ".join(f"{h}.  {d}" for h, d in items) for _, _, _, name, items in CHAPTERS)
video_ld = {
    "@type": "VideoObject", "@id": SITE + "/tour/#video",
    "name": "LG webOS homebrew apps: a two-minute tour",
    "description": "A tour of five open-source apps for LG webOS TVs: TiviBro (an IPTV player), LG-USB-2-ETH0 (USB Ethernet as eth0), Entware (Linux packages), SSH Doctor and Luna Atlas, with what each does and its standout features.",
    "thumbnailUrl": [SITE + "/assets/img/webos-promo-poster.webp", SITE + "/assets/og/home.png"],
    "uploadDate": "2026-11-09T14:53:55-05:00", "duration": "PT2M16S",
    "contentUrl": SITE + "/assets/media/webos-promo.mp4",
    "creator": {"@type": "Person", "@id": SITE + "/#person", "name": "OhMyBahGosh", "url": SITE + "/about/"},
    "inLanguage": "en-US", "isFamilyFriendly": True, "transcript": transcript,
    "hasPart": [{"@type": "Clip", "name": name, "startOffset": a, "endOffset": b, "url": f"{SITE}/tour/?t={a}"} for a, b, _, name, _ in CHAPTERS],
}
chap_btns = "\n".join(f'        <button type="button" data-t="{a}"><img src="/assets/img/{ICON[k]}-icon.webp" alt="" width="160" height="160" loading="lazy"><span>{n}</span><i>{mmss(a)}</i></button>' for a, _, k, n, _ in CHAPTERS)
sections = "\n".join(
    f'<h2 id="{k}">{n} <span class="dim mono" style="font-size:15px;font-weight:500">{mmss(a)}</span></h2>\n<ul>' +
    "".join(f"<li><b class=\"c-wh\">{h}.</b>  {d}</li>" for h, d in items) +
    f'</ul>\n<p><a href="{PAGEURL[k]}">More about {n}</a></p>' for a, _, k, n, items in CHAPTERS)
add("/tour/",
    title="LG webOS homebrew apps: a two-minute video tour",
    desc="Watch a two-minute tour of five open-source LG webOS apps: TiviBro, LG-USB-2-ETH0, Entware, SSH Doctor and Luna Atlas, with chapters for each app.",
    trail=[HOME, ("Tour", "/tour/")], og_image="/assets/og/home.png",
    ld=[video_ld, {"@type": "WebPage", "@id": SITE + "/tour/", "url": SITE + "/tour/", "name": "LG webOS homebrew apps: a two-minute video tour",
                   "primaryImageOfPage": SITE + "/assets/img/webos-promo-poster.webp", "mainEntity": {"@id": SITE + "/tour/#video"}, "isPartOf": {"@id": SITE + "/#website"}}],
    body=head("$ ./tour.mp4", "The webOS apps in two minutes.", "What each app does and the features that set it apart.  Sound on.") + f"""
<section id="tour" style="padding-top:18px">
    <style>
      #tour .tv{{margin-bottom:34px}}
      #tour .tour-ch{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}}
      #tour .tour-ch button{{display:flex;align-items:center;gap:10px;min-width:0;padding:10px 12px;border-radius:12px;border:1px solid var(--line2);background:rgba(255,255,255,.03);color:var(--fg);font:600 14px var(--sans);cursor:pointer;transition:.2s;text-align:left}}
      #tour .tour-ch button:hover,#tour .tour-ch button[aria-current=true]{{border-color:var(--accent);background:color-mix(in srgb,var(--accent) 10%,transparent)}}
      #tour .tour-ch img{{width:28px;height:28px;border-radius:7px;flex:none}}
      #tour .tour-ch span{{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;min-width:0}}
      #tour .tour-ch i{{font:500 12px var(--mono);font-style:normal;color:var(--fg3)}}
      @media (max-width:860px){{#tour .tour-ch{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
      @media (max-width:520px){{#tour .tour-ch{{grid-template-columns:1fr}}}}
    </style>
    <div class="tv"><video id="tour-video" src="/assets/media/webos-promo.mp4" poster="/assets/img/webos-promo-poster.webp" controls playsinline preload="metadata" width="1920" height="1080" aria-label="A two-minute tour of the webOS apps: TiviBro, LG-USB-2-ETH0, Entware, SSH Doctor and Luna Atlas"></video></div>
    <nav class="tour-ch" aria-label="Chapters">
{chap_btns}
    </nav>
    <script>
    (function(){{var v=document.getElementById("tour-video"),bs=[].slice.call(document.querySelectorAll("#tour .tour-ch button"));if(!v)return;
    function play(){{var p=v.play();if(p&&p.catch)p.catch(function(){{}});}}
    function seek(t){{if(v.readyState>=1){{v.currentTime=t;}}else{{v.addEventListener("loadedmetadata",function h(){{v.removeEventListener("loadedmetadata",h);v.currentTime=t;}});}}}}
    function go(t){{v.addEventListener("seeked",function r(){{v.removeEventListener("seeked",r);if(v.paused)play();}});seek(t);play();}}
    bs.forEach(function(b){{b.addEventListener("click",function(){{go(+b.dataset.t);history.replaceState(null,"","?t="+b.dataset.t);}});}});
    v.addEventListener("timeupdate",function(){{var c=-1;bs.forEach(function(b,i){{if(v.currentTime>=+b.dataset.t-.2)c=i;}});bs.forEach(function(b,i){{b.setAttribute("aria-current",i===c?"true":"false");}});}});
    var t=+(new URLSearchParams(location.search).get("t")||0);if(t>0&&t<136)seek(t);}})();
    </script>
</section>
""" + doc(f"""
<h2>What's in it</h2>
<p>Five open-source projects for LG webOS TVs, each with a title card and its standout features.  The four TV apps install from one Homebrew Channel repository, <code>https://ohmybahgosh.dev/repo</code>.  Here's everything the video shows, chapter by chapter.</p>
{sections}
{related([("/install/", "Install guide", "Root, Homebrew Channel, the repo"), ("/guides/", "Guides", "How-tos for rooted LG TVs"), ("/", "ohmybahgosh.dev", "All the projects")])}
"""))

# =====================================================================================  write
if __name__ == "__main__":
    print(f"luna-send cheatsheet commands: {LUNA_COUNT}")
    for path, kw in PAGES:
        print("wrote", write(ROOT, path, page(path, **kw)))
