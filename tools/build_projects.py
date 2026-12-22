"""Build the portfolio's project pages from the data in this file.

Writes content/projects/<slug>/index.html for every project, the category
sections and cards in projects.html (between the projects:start/end markers),
and the project count on the home page.

Usage, from the repository root:  python tools/build_projects.py
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent
R = "../../../"  # path from content/projects/<slug>/ back to the site root


def esc(s):
    return html.escape(s, quote=True)


def ticks(items):
    return '<ul class="ticks">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def shot(src, alt):
    return f'<figure class="shot reveal"><img src="{src}" alt="{esc(alt)}" loading="lazy" /></figure>'


def shots(pairs):
    return '<div class="shots">' + "".join(
        f'<figure class="shot reveal"><img src="{s}" alt="{esc(a)}" loading="lazy" /></figure>' for s, a in pairs
    ) + "</div>"


def wide(pairs):
    """Desktop screenshots, two to a row, shown whole (16:10)."""
    return shots(pairs).replace('<div class="shots">', '<div class="shots wide">', 1)


def phones(pairs):
    """Phone screenshots, three or four to a row, shown whole."""
    return shots(pairs).replace('<div class="shots">', '<div class="shots phones">', 1)


def p(*paras):
    return "".join(f"<p>{x}</p>" for x in paras)


GLYPH = {
    "inspiralor": '<div class="shot glyph reveal" aria-hidden="true" style="min-height:260px;font-size:1rem">'
    '<span class="c">// abandoned ideas, adopted</span>'
    '<span><span class="k">project</span>.status = <span class="s">"abandoned"</span></span>'
    '<span><span class="k">you</span>.adopt(project)</span>'
    '<span><span class="k">project</span>.status = <span class="s">"alive"</span> ✦</span></div>',
    "manoa": '<div class="shot glyph reveal" aria-hidden="true" style="min-height:240px;font-size:1rem">'
    '<span class="big">⇄</span><span><span class="k">buy</span> · <span class="k">sell</span> · <span class="k">trade</span></span>'
    '<span class="c">// for the UH Mānoa campus</span></div>',
    "sha": '<div class="shot glyph reveal" aria-hidden="true" style="min-height:240px;font-size:1rem">'
    '<span class="c">$ ./sha1 "abc"</span><span class="s">a9993e36 4706816a ba3e2571 7850c26c 9cd0d89d</span>'
    '<span class="c">// 160 bits, 80 rounds, five 32-bit registers</span></div>',
}

SHA_CODE = """<pre><code><span class="c">// Round function f(t; B, C, D), FIPS 180-1</span>
<span class="k">unsigned int</span> f(<span class="k">unsigned int</span> t, <span class="k">unsigned int</span> B, <span class="k">unsigned int</span> C, <span class="k">unsigned int</span> D) {
    <span class="k">if</span> (t &lt;= 19) <span class="k">return</span> (B &amp; C) | ((~B) &amp; D);
    <span class="k">if</span> (t &lt;= 39) <span class="k">return</span> B ^ C ^ D;
    <span class="k">if</span> (t &lt;= 59) <span class="k">return</span> (B &amp; C) | (B &amp; D) | (C &amp; D);
    <span class="k">return</span> B ^ C ^ D;                    <span class="c">// 60..79</span>
}

<span class="c">// Constant word K(t) for each block of 20 rounds</span>
<span class="k">unsigned int</span> k(<span class="k">unsigned int</span> t) {
    <span class="k">if</span> (t &lt;= 19) <span class="k">return</span> <span class="s">0x5A827999</span>;
    <span class="k">if</span> (t &lt;= 39) <span class="k">return</span> <span class="s">0x6ED9EBA1</span>;
    <span class="k">if</span> (t &lt;= 59) <span class="k">return</span> <span class="s">0x8F1BBCDC</span>;
    <span class="k">return</span> <span class="s">0xCA62C1D6</span>;
}</code></pre>"""

PROJECTS = [
    dict(
        slug="semantic-segmentation-for-mars-terrain-analysis",
        title="Mars terrain segmentation",
        page_title="Semantic Segmentation for Mars Terrain Analysis",
        kind="Computer vision · Research",
        lede="A segmentation pipeline that teaches models to tell rock from sand on Mars, plus a 3D reconstruction of the terrain from rover images.",
        facts=[("Type", "Research project"), ("When", "May – Dec 2024"), ("Role", "Solo"), ("Stack", "PyTorch · DeepLabV3 · COLMAP")],
        actions=[("Code", "fab fa-github", "https://github.com/hokwaichan/Mars-DeepLabV3"),
                 ("Read the paper", "fas fa-file-pdf", R + "content/papers/Semantic Segmentation for Mars Terrain Analysis.pdf")],
        hero=shot("images/model-example.png", "Segmentation masks over Mars rover images"),
        sections=[
            ("why", "Why it matters", p(
                "A rover that drives itself has to know what is in front of it: solid rock, loose sand, a ridge, a hole. "
                "Mars images are hard for models trained on Earth photos. The contrast is low, and very different surfaces share the same texture.")),
            ("built", "What I built", ticks([
                "Fine-tuned <b>DeepLabV3</b> as the main model and compared it with <b>LRASPP</b> and <b>SAM</b>.",
                "Trained on <b>S5Mars</b>, 6,000 rover images with ground-truth masks, using custom data loaders and one unified label set.",
                "Cleaned and augmented the data, and added synthetic Mars-like scenes generated with <b>Infinigen</b>.",
                "Aligned the rover's top and bottom camera views and rebuilt the terrain in 3D with <b>COLMAP</b> and SLAM techniques.",
                "Tracked every training run in TensorBoard.",
            ])),
            ("results", "Results", '<p class="callout"><b>74% validation accuracy</b> across Mars terrain classes, from rocks and sand to ridges and holes.</p>'
             + p("COLMAP turned sequences of flat rover photos into a 3D point cloud of the terrain, adding depth to what the segmentation masks show.")
             + shot("images/colmap-example.png", "3D reconstruction of Mars terrain made with COLMAP")),
            ("learned", "What I learned", p(
                "Fine-tuning a large model for a narrow domain is mostly data work: loaders, label unification, cleaning and synthetic data. "
                "I also learned how 3D reconstruction recovers structure from ordinary 2D images, and how computer vision applies to planetary exploration.")),
        ],
    ),
    dict(
        slug="distortion-generation-and-restoration",
        title="Distortion generation & restoration",
        page_title="Distortion Generation and Restoration",
        kind="Deep learning · Research",
        lede="A tool that warps images in controlled ways, and a neural network trained to predict each warp so it can be reversed.",
        facts=[("Type", "Research project"), ("When", "Dec 2024 – May 2025"), ("Stack", "OpenCV · PyTorch · ResNet")],
        actions=[("Code", "fab fa-github", "https://github.com/hokwaichan/Distortion-Generation-and-Restoration")],
        hero=shot("images/example1.png", "An original image beside its distorted version"),
        sections=[
            ("idea", "The idea", p(
                "To undo a distortion, a model has to know exactly how every pixel moved. Real photos don't come with that answer, so I generated it: "
                "take a clean image, warp it with a known displacement map, and train a network to recover the map.")),
            ("generate", "Generating distortions", ticks([
                "Wrote <b>radial</b>, <b>vortex</b> and <b>smooth random field</b> distortions; the random fields use Perlin noise.",
                "Automated the whole pipeline with <b>OpenCV</b>, so a large dataset can be produced in one run.",
                "Saved each UV displacement map next to its image as the ground truth for supervised training.",
            ]) + shots([("images/example2.png", "A second image and its distorted version"),
                        ("images/example3.png", "A third image showing another kind of distortion")])),
            ("model", "The model", p(
                "<b>UVNet</b> is a ResNet-based regression model. It takes the warped RGB image and predicts the displacement field. "
                "I measured it with L1 loss, MSE and PSNR, and plotted predicted fields next to the true ones to check them by eye.",
                "The dataset and models were prepared for the team's internal use and its ICIP conference submission.")),
            ("learned", "What I learned", p(
                "UV mapping and displacement fields, procedural noise, and how to frame a regression problem when the target is a whole image-sized field instead of a single label.")),
        ],
    ),
    dict(
        slug="inspiralor",
        title="Inspiralor",
        page_title="Inspiralor",
        kind="Full stack · Personal project",
        lede="Everyone has a project they gave up on. Inspiralor is a place to post yours so someone else can pick it up.",
        facts=[("Type", "Personal project"), ("Role", "Solo, full stack"), ("Stack", "Next.js · TypeScript · SQL")],
        actions=[("Visit the site", "fas fa-arrow-up-right-from-square", "https://inspiralor.vercel.app"),
                 ("Code", "fab fa-github", "https://github.com/Inspiralor/Inspiralor")],
        hero=GLYPH["inspiralor"],
        sections=[
            ("idea", "The idea", p(
                "Ideas get abandoned all the time, in code, design, art and business. Inspiralor lets people post those ideas with files, images and a description, "
                "so others can explore them, adopt one and bring it back to life.")
             + wide([
                ("images/home.jpg", "Inspiralor homepage: revive, adopt, remix and revive unfinished ideas"),
                ("images/about.jpg", "Inspiralor About page: the mission and the team"),
            ])),
            ("features", "Features", ticks([
                "Submit a project with files, images and a description.",
                "Browse and search everything that has been abandoned.",
                "Adopt a project and take it over.",
                "User profiles with a way to contact the owner.",
                "Real-time chat between users.",
            ])),
            ("learned", "What I learned", p(
                "Building the whole thing alone meant owning every layer: Next.js pages and API routes, the SQL schema, file uploads, sign-in, profiles and live chat.")),
        ],
    ),
    dict(
        slug="voluntree",
        title="Voluntree",
        page_title="Voluntree · Volunteer Management System",
        kind="Full stack · Team of 8",
        lede="A volunteer management system that helps people find nonprofits to help, and helps nonprofits find people.",
        facts=[("Type", "Team project"), ("Team", "8 developers"), ("Stack", "Meteor · React · MongoDB · TestCafe")],
        actions=[("Visit the site", "fas fa-arrow-up-right-from-square", "https://ube-dev.github.io/"),
                 ("Code", "fab fa-github", "https://github.com/Ube-Dev/Voluntree")],
        hero=shot("images/landing-page.png", "Voluntree landing page"),
        sections=[
            ("problem", "The problem", p(
                "People who want to volunteer often don't know where to start, and small organizations have no easy place to post what they need. "
                "Voluntree puts both sides in one place.")),
            ("features", "Features", ticks([
                "Account registration and profiles for volunteers and organizations.",
                "Organizations post volunteer opportunities; volunteers search and filter them.",
                "Messaging between volunteers and organizations.",
                "Statistics and event management for organizations.",
            ]) + wide([
                ("images/find-events.jpg", "Voluntree Find Events: filter by category and browse the latest events"),
                ("images/event.jpg", "Voluntree event page: Walk for Alzheimer's, with the host, time, needed skills and a Register button"),
                ("images/org-dashboard.jpg", "Voluntree organization dashboard with the profile and charts of volunteers and hours served by month"),
                ("images/log-hours.jpg", "Voluntree QR code a volunteer shows the event organizer to log their hours"),
            ])),
            ("flow", "How it works", p(
                "A volunteer finds an event by category or search, registers, and on the day shows the organizer a QR code to log their hours, which "
                "then appear on their profile. An organization gets a dashboard with its profile, its events and charts of volunteers and hours served "
                "by month.")),
            ("team", "How we worked", p(
                "Eight of us built it together with issue-based planning and continuous integration, so every change was tested before it merged.")),
            ("learned", "What I learned", p(
                "Full-stack web development, user experience design and database management, plus what it takes to keep eight people moving in the same direction: "
                "clear communication, splitting the work well, and disciplined version control.")),
        ],
    ),
    dict(
        slug="manoa-trade-your-stuff",
        title="Mānoa Trade Your Stuff",
        page_title="Mānoa Trade Your Stuff",
        kind="Full stack · ICS 314",
        lede="A marketplace where UH Mānoa students, faculty and staff can buy, sell and trade campus things.",
        facts=[("Type", "Team project"), ("Course", "ICS 314"), ("Stack", "Meteor · React · MongoDB · TestCafe")],
        actions=[("Visit the site", "fas fa-arrow-up-right-from-square", "https://manoa-trade-your-stuff.github.io/"),
                 ("Code", "fab fa-github", "https://github.com/manoa-trade-your-stuff")],
        hero=GLYPH["manoa"],
        sections=[
            ("about", "About", p(
                "Textbooks, dorm furniture, lab gear: a lot of what students need is already on campus. We built a marketplace just for the UH Mānoa community.")),
            ("features", "Features", ticks([
                "Browse and search listings, sorted into categories.",
                "Create and manage your own listings.",
                "User profiles.",
                "Report inappropriate listings.",
                "Works on phones as well as desktops.",
            ]) + wide([
                ("images/landing.jpg", "Mānoa Trade Your Stuff homepage over a photo of the UH Mānoa campus"),
                ("images/add-item.jpg", "Mānoa Trade Your Stuff Add Item form: name, quantity, price, condition, category, image and description"),
            ])),
            ("mine", "My part", ticks([
                "<b>Profiles:</b> built the Add Profile, Edit Profile and Profile pages.",
                "<b>Browsing:</b> improved the item list, reorganized the Categories page and made the item list page load faster.",
            ])),
            ("learned", "What I learned", p(
                "Meteor and React on the front end, MongoDB for data, TestCafe for automated tests, and deployment. "
                "Working in a team taught me to resolve merge conflicts calmly, plan around milestones, and review each other's code.")),
        ],
    ),
    dict(
        slug="archers-quest",
        title="Archer's Quest",
        page_title="Archer's Quest",
        kind="Game · Unity",
        lede="A skill-based archery game where the training grounds you choose decide how you fight the final boss.",
        facts=[("Type", "Game"), ("Course", "Video Game Design"), ("Engine", "Unity · C#")],
        actions=[("Play / project site", "fas fa-gamepad", "https://ics691e.github.io/project2.github.io/"),
                 ("Code", "fab fa-github", "https://github.com/orgs/ics691E/repositories")],
        hero=shot("images/shooting.png", "Aiming a bow in Archer's Quest"),
        sections=[
            ("play", "How it plays", p(
                "You start with a basic bow and a quiver of arrows. Before the boss, you can visit only <b>two</b> of three training grounds, "
                "and each one gives you a different skill or item. Choose based on how you like to play, or on what you expect the boss to throw at you.")
             + ticks([
                "<b>Catch the Capsule:</b> timing and precision against moving targets.",
                "<b>Maze Runner:</b> navigation and quick decisions.",
                "<b>Shooting Arena:</b> aiming and shooting practice.",
            ]) + p("A hub arena links the grounds: step on a coloured pad to teleport to one.")
             + wide([
                ("images/arena.jpg", "Archer's Quest hub: the archer in a stone arena with coloured teleport pads"),
                ("images/archer.jpg", "Archer's Quest: the hooded archer character facing the camera"),
            ])),
            ("boss", "The boss", p(
                "The final fight tests everything you picked up along the way. Two players with different choices face the same boss in different ways.")
             + shot("images/combat.png", "Fighting the final boss in Archer's Quest")),
            ("feedback", "What playtesting taught us", ticks([
                "Six fields plus a boss field was too much to build: each field is really its own small game.",
                "Aiming without a crosshair is very hard, and really needs a mouse.",
                "Teleporting between fields caused too many accidents and needed work.",
            ])),
        ],
    ),
    dict(
        slug="digital-ammo-counter",
        title="Digital ammo counter",
        page_title="Digital Ammunition Counter",
        kind="Hardware · Machine learning · Team of 3",
        lede="Counting ammunition by hand is slow, inconsistent and easy to get wrong. We built a digital counter for the 25th Infantry Division.",
        facts=[("Type", "Team project"), ("Team", "3"), ("For", "25th Infantry Division"), ("Stack", "Arduino · TensorFlow · Python")],
        actions=[],
        hero=shot("images/IMG_4180.jpg", "Digital ammunition counter prototype"),
        sections=[
            ("problem", "The problem", p(
                "Soldiers count rounds by hand. It takes time, two people rarely get the same number, and mistakes are easy to make.")),
            ("built", "What we built", ticks([
                "An <b>Arduino</b> counting device that uses <b>infrared sensors</b> to count rounds and shows the total on an <b>LCD</b>.",
                "A first <b>TensorFlow</b> object detection model for recognizing ammunition in images.",
            ]) + shots([("images/IMG_4181.jpg", "Inside the counter prototype"),
                        ("images/IMG_4182.jpg", "Testing the counter"),
                        ("images/IMG_4183.jpg", "Counter prototype with its display"),
                        ("images/IMG_4184.jpg", "Counter prototype from another angle")])),
            ("learned", "What I learned", p(
                "Arduino programming, object detection with TensorFlow, checking data quality before training, and evaluating a model honestly.")),
        ],
    ),
    dict(
        slug="national-science-foundation-geopaths-impact",
        title="NSF Geopaths · GP-IMPACT",
        page_title="NSF Geopaths · GP-IMPACT",
        kind="Web design · Leadership",
        lede="Two years with the National Science Foundation Geopaths program at Kapiʻolani Community College, building event pages and helping run STEM events.",
        facts=[("When", "Aug 2021 – Dec 2022"), ("Role", "Web designer & volunteer"), ("Tools", "Elementor")],
        actions=[("KCC STEM site", "fas fa-arrow-up-right-from-square", "https://kccstem.com/")],
        hero=shot("images/KapCC-STEM-Long-Logo.png", "Kapiʻolani Community College STEM logo"),
        sections=[
            ("role", "What I did", ticks([
                "Designed and built the event pages for the KCC STEM website with Elementor.",
                "Kept the pages easy to use, good-looking, and easy to find in search.",
                "Helped organize the STEM Expo and the Student Undergraduate Research Fair (SURF).",
                "Took on other work for my faculty mentor as it came up.",
            ]) + shots([("images/stem1.png", "KCC STEM event"),
                        ("images/stem2.png", "KCC STEM event page"),
                        ("images/stem3.png", "KCC STEM community event")])),
            ("learned", "What I learned", p(
                "Leadership, web design, user experience and SEO. Most of all, balancing what a site needs technically with what its visitors actually need, "
                "a habit that has stayed with me in every project since.")),
        ],
    ),
    dict(
        slug="sha-1",
        title="SHA-1 from scratch",
        page_title="SHA-1 Implementation in C",
        kind="C · Cryptography",
        lede="The SHA-1 hash function, implemented in plain C from the FIPS 180-1 specification.",
        facts=[("When", "Spring 2022"), ("Course", "ICS 212"), ("Language", "C")],
        actions=[("Code", "fab fa-github", "https://github.com/hokwaichan/FIPS180-1-SecureHash")],
        hero=GLYPH["sha"],
        sections=[
            ("what", "What SHA-1 does", p(
                "SHA-1 takes input of any size, a password or a whole file, and produces a fixed 160-bit digest. NIST published it in 1993, and it was used for years "
                "to check file integrity and sign data. It is no longer considered safe against collision attacks, but it is still a clear way to learn how hash functions are built.")),
            ("how", "How it works", ticks([
                "<b>Padding:</b> append a 1 bit, then 0 bits, then the original length, so the message is a multiple of 512 bits.",
                "<b>Initialization:</b> set five 32-bit registers, A to E, to fixed starting values.",
                "<b>Processing:</b> split the message into 512-bit blocks, expand each into words, and run 80 rounds of logical operations and rotations over the registers.",
            ])),
            ("code", "A look at the code", p("Each block of 20 rounds uses its own logic function and constant:") + SHA_CODE),
            ("learned", "What I learned", p(
                "Bit manipulation in C, reading a formal specification closely, and what makes a hash function hard to reverse.")),
        ],
    ),
    dict(
        slug="pokemon-gui",
        title="Pokémon GUI",
        page_title="Pokémon GUI",
        kind="Java · GUI",
        lede="A desktop interface for a Pokémon species hierarchy program, built in Java with Swing.",
        facts=[("Language", "Java"), ("Library", "Swing"), ("Data structures", "Stack · Priority queue")],
        actions=[("Code", "fab fa-github", "https://github.com/hokwaichan/PokeGUI")],
        hero=shot("images/pokeGui.png", "The Pokémon GUI window"),
        sections=[
            ("assignment", "The assignment", p(
                "Take an existing command-line program that models a hierarchy of Pokémon species, and give it a graphical interface with buttons, text fields and windows.")),
            ("how", "How it works", p(
                "Built with Java's Swing library. The heart of the program is sorting the Pokémon you have caught and encountered: a <b>stack</b> and a "
                "<b>priority queue</b> keep both lists in order as you play.")),
            ("learned", "What I learned", p(
                "How to lay out a 2D interface in Swing, how to pick the right data structure for each kind of sort, and how to work with different data formats.")),
        ],
    ),
]

# ---------------------------------------------------------------------------
# Projects added in late 2026. To add another project:
#   1. add a dict to PROJECTS (its detail page) and an entry to CARDS (its card),
#   2. put its slug in one of the CATEGORIES lists,
#   3. put a cover image in content/projects/<slug>/images/, then run this script.
# ---------------------------------------------------------------------------

def glyph(lines, h=240):
    return (f'<div class="shot glyph reveal" aria-hidden="true" style="min-height:{h}px;font-size:1rem">'
            + "".join(lines) + "</div>")


GLYPH["pc-remote"] = glyph([
    '<span class="c">$ start.bat</span>',
    '<span><span class="k">PC Remote</span> is running</span>',
    '<span>cpu <span class="s">12%</span> · gpu <span class="s">8%</span> · ram <span class="s">41%</span></span>',
    '<span class="c">// open it on your phone</span>'])
GLYPH["pocket-budget"] = glyph([
    '<span class="c">// safe to spend today</span>',
    '<span class="big">$42.18</span>',
    '<span><span class="k">budget</span> left ÷ <span class="k">days</span> left − <span class="s">spent today</span></span>'])

PLAY = "fas fa-play"
VISIT = "fas fa-arrow-up-right-from-square"
CODE = "fab fa-github"

PROJECTS += [
    # ---------------- games ----------------
    dict(
        slug="rune-realm",
        title="Rune Realm",
        page_title="Rune Realm",
        kind="Game · First-person spell-casting",
        lede="A first-person spell-casting game in the browser. Raiders pour out of the fortress across the river, and you hold the village of Millbrook "
             "with nine spells, cast by making hand signs at your webcam or by pressing the number keys.",
        facts=[("When", "Dec 2026"), ("Type", "Personal project"), ("Stack", "Three.js · Rapier · MediaPipe")],
        actions=[("Play now", PLAY, "https://rune-realm.vercel.app"), ("Code", CODE, "https://github.com/hokwaichan/rune-realm")],
        hero=shot("images/cover.jpg", "Rune Realm: a Nuclear Blast going off in the village, throwing two houses into the air in pieces"),
        sections=[
            ("play", "The game", p(
                "Waves of raiders come from the fortress across the river, and you defend Millbrook on foot. "
                "Everything is breakable: buildings come apart piece by piece, people ragdoll, and fire spreads. "
                "The villagers are breakable too, so you have to mind your aim.")
                + wide([
                    ("images/village.jpg", "Rune Realm: the road into Millbrook before the first wave, with the spell bar along the bottom"),
                    ("images/collapse.jpg", "Rune Realm: a house breaking apart after a fireball, with pieces flying into the sky"),
                ])),
            ("spells", "Nine spells, cast by hand", ticks([
                "Fireball, Chain Lightning, Earth Spikes, Force Push, Water Wave, Tornado and Black Hole, each on its own hand sign: a fist, a finger gun, a claw, an open palm and so on.",
                "Two ultimates, <b>Nuclear Blast</b> and <b>Void Collapse</b>, need a lot of mana before they start charging. Nuclear Blast is cast with both hands in a triangle.",
                "Hold a sign to charge a spell and let go to fire it. Signs read the same however your hand is tilted, and a V sign or a thumbs up casts nothing, so you can rest your hand.",
            ]) + wide([
                ("images/tornado.jpg", "Rune Realm: a glowing tornado spinning up the village road"),
                ("images/title.jpg", "Rune Realm title card, The Siege of Millbrook, listing the controls and the nine spells"),
            ])),
            ("webcam", "The webcam", p(
                "The <b>MediaPipe hand landmarker</b> reads your hand signs from the webcam. It all runs in the browser, so no video leaves your computer. "
                "The webcam is optional: without it, you cast with the number keys 1 to 9.",
                "The default graphics are tuned to stay smooth on a laptop. Adding <code>?quality=high</code> to the address turns on sharper shadows, "
                "ambient occlusion, denser grass, 2K textures and more detailed trees.")),
            ("built", "How it's built", ticks([
                "<b>three.js</b> for the 3D graphics and <b>Rapier</b> for the physics.",
                "<b>three-pinata</b> breaks the buildings into pieces, and <b>ez-tree</b> grows the trees. Textures and sky are public-domain (CC0) files from Poly Haven.",
                "Built with Vite and tested with Vitest. Every push to <code>main</code> redeploys the live site on Vercel.",
            ])),
        ],
    ),
    dict(
        slug="skyshard-online",
        title="Skyshard Online",
        page_title="Skyshard Online",
        kind="Game · 3D action MMORPG",
        lede="A 3D action MMORPG prototype that runs in the browser. Climb a chain of floating sky-isles, fight monsters and beat each floor's guardian, alone or with other players.",
        facts=[("When", "Nov 2026"), ("Type", "Personal project"), ("Stack", "Three.js · WebGL2 · Node.js")],
        actions=[("Play now", PLAY, "https://skyshard-online.onrender.com")],
        hero=shot("images/cover.jpg", "Skyshard Online: the character screen over a village on a floating isle"),
        sections=[
            ("play", "The game", p(
                "Each sky-isle is guarded by a colossal warden. Defeat it and an ascension portal opens to the next floor. "
                "Four themed floors (Verdant Isle, Ember Steppe, Frostveil Heights and Twilight Reach) repeat with rising difficulty, "
                "and your level, gold and floor are saved in the browser.")),
            ("look", "Making it look real", ticks([
                "Three.js <b>PBR materials</b>, an HDRI sky with image-based lighting, soft shadows, bloom, ACES tone mapping, height fog and a procedural cloud sea.",
                "Photo-textured terrain blended per pixel, about <b>26,000 wind-swept grass blades</b>, procedurally grown trees and photo-scanned rocks.",
                "<b>Motion-captured characters</b> with idle, run, five sword techniques, hit reactions and a dodge roll. Strike frames are detected automatically, so the blade lands on the hit.",
            ]) + wide([
                ("images/world.jpg", "Skyshard Online: the player beside the floor's waypoint crystal in the starting village, with the minimap and skill bar"),
                ("images/combat.jpg", "Skyshard Online: the player swinging a sword in the village square"),
            ])),
            ("combat", "Combat and bosses", ticks([
                "A 3-hit combo on the left mouse button, three sword skills (Rising Arc, Cyclone and Lunge Strike) on 1, 2 and 3, a potion on 4, and a dodge roll with invulnerability frames on Q.",
                "Floor guardians with a full fight pattern: roar, stalking, claw swipe, punch, a telegraphed leaping slam, and an enrage phase.",
                "Third-person camera: WASD moves relative to the camera, Shift sprints, Space jumps, and the mouse wheel zooms.",
            ])),
            ("online", "Playing together", p(
                "An authoritative <b>Node.js WebSocket server</b> with no dependencies simulates the monsters and bosses, resolves hits, "
                "and syncs players, chat and floor progress. Without the server, the game falls back to offline play with simulated adventurers.",
                "It runs on Render's free plan, so the first visit after a quiet spell takes 30 to 60 seconds while the server wakes up.")),
        ],
    ),
    dict(
        slug="emberfall",
        title="Emberfall",
        page_title="Emberfall",
        kind="Game · Pixel-art RPG",
        lede="A top-down 16-bit fantasy RPG with sword and magic that runs in the browser, with accounts, cloud saves and a shared online world.",
        facts=[("When", "Nov 2026"), ("Type", "Personal project"), ("Stack", "JavaScript · Canvas · Postgres")],
        actions=[],
        hero=shot("images/cover.jpg", "Emberfall: the hero beside a pond in the forest, with the map and quest log"),
        sections=[
            ("world", "The world", p(
                "You start in Dawnhold, the Town of Beginnings: a round plaza with a clock tower, a palace, and a market street with eight stalls. "
                "Every house can be entered. The east road leads on to Riverbend and the wider world, with caves, forests and bosses along the way.")),
            ("play", "How it plays", ticks([
                "Attack, spin, sprint, dash, parry, four skills and a weapon swap. The same attack button mines rock and chops trees.",
                "Gear, bag, stats, skills and crafting menus, plus food that heals or gives timed buffs.",
                "Keyboard, gamepad, or handheld-style touch controls on phones, in portrait (game on top, like a DS) or landscape.",
            ])),
            ("online", "Online and permadeath", p(
                "Players have accounts and cloud saves, and share one world over WebSockets: positions, attacks and chat sync through Postgres. "
                "Death is permanent. A fallen hero's save is deleted and their name goes into the Hall of the Fallen.")),
            ("art", "One art style", p(
                "All the art is in one 16-bit fantasy style, run through a Python art pipeline. A build script assembles the game into a single "
                "<code>index.html</code>, and the starting town is painted procedurally by its own script.",
                "Each area started as a full-screen mockup that set the look before any code: towns, a waterfall valley, a dragon fight, the gear menu and the world map.")
                + wide([
                    ("images/town.jpg", "Emberfall art mockup: a town square with a fountain, market stalls and townsfolk"),
                    ("images/dragon.jpg", "Emberfall art mockup: the hero facing a red dragon breathing fire in a lava cave"),
                    ("images/knights.jpg", "Emberfall art mockup: a forest valley with a waterfall, a bridge and a mine entrance"),
                    ("images/menu.jpg", "Emberfall art mockup: the gear menu with equipment slots, stats and the bag"),
                    ("images/worldmap.jpg", "Emberfall art mockup: the world map with towns, a crypt and Dragon Peak"),
                    ("images/aetherhold.jpg", "Emberfall art mockup: Aetherhold, a walled town with a glowing well"),
                ])),
        ],
    ),
    dict(
        slug="3d-chess",
        title="3D Chess",
        page_title="3D Chess",
        kind="Game · 3D",
        lede="Chess on a board floating in space, against a computer opponent drawn as a pencil-sketch giant who moves the pieces by hand.",
        facts=[("When", "Oct 2026"), ("Type", "Personal project"), ("Stack", "Three.js · chess.js · WebSockets")],
        actions=[("Play now", PLAY, "https://hokwaichan.github.io/3D-Chess/"), ("Code", CODE, "https://github.com/hokwaichan/3D-Chess")],
        hero=shot("images/cover.jpg", "3D chess board in space with the sketched giant opponent behind it"),
        sections=[
            ("modes", "Three ways to play", ticks([
                "<b>Against the computer</b> on easy, medium or hard, as either side.",
                "<b>Two players</b> on one screen.",
                "<b>Online</b> with a friend, using a room code and a small Node.js WebSocket server.",
            ])),
            ("engine", "The chess engine", p(
                "The computer's search runs in a <b>Web Worker</b>, so the scene keeps animating while it thinks. Each level sets a search depth and a "
                "time limit, from depth 1 in half a second up to depth 4 in three seconds, with a quiescence search so it doesn't stop in the middle of a trade. "
                "On the easier levels it picks at random among moves close to the best one, so games don't repeat. chess.js checks the rules.")),
            ("scene", "The scene", p(
                "Everything is generated when the page loads, with no image files: the stars and their tints, the nebula and the spiral galaxy. "
                "The opponent is built from simple shapes and drawn as a translucent pencil sketch, reaching over to move its own pieces.",
                "Drag to orbit the board and scroll to zoom. Click a piece and its legal squares light up; click one to move.")
                + shot("images/game.jpg", "3D Chess: playing black against the computer, with the mode, difficulty and side menu at top left")),
        ],
    ),
    dict(
        slug="mahjong-table",
        title="Mahjong Table",
        page_title="Mahjong Table",
        kind="Game · Multiplayer",
        lede="Four-player Hong Kong-style mahjong in the browser. Host a table, share the link, and play with friends, with no accounts, installs or game server.",
        facts=[("When", "Nov 2026"), ("Type", "Personal project"), ("Stack", "JavaScript · MQTT · Web Crypto")],
        actions=[("Play now", PLAY, "https://mahjong-table-two.vercel.app")],
        hero=shot("images/cover.jpg", "Mahjong Table lobby: host a new table or join with a code"),
        sections=[
            ("play", "A game with friends", ticks([
                "Host a table and send the link. Each friend who opens it takes a seat.",
                "<b>Bots</b> fill empty seats, hand a seat back when a friend joins late, and play for anyone who disconnects until they return.",
                "Table chat with one-tap reactions, a shuffle and dice animation, and a hand you can drag into your own order.",
                "Laid out like a real table, and it fits on one phone screen.",
            ]) + wide([
                ("images/table.jpg", "Mahjong Table: a hosted table with its invite link, one player seated and three seats waiting"),
                ("images/shuffle.jpg", "Mahjong Table: the shuffle animation at the start of a hand"),
                ("images/game.jpg", "Mahjong Table: a hand in progress against three bots, with the player's tiles along the bottom"),
            ])),
            ("turn", "A turn", p(
                "On your turn, tap a tile, then tap the gold Discard button above it (or tap the tile again). When someone else discards, "
                "buttons appear for Win, Kong, Pung, Chow or Pass, and you have 20 seconds to choose.")),
            ("rules", "Real rules", p(
                "136 tiles, chow from the left, pung and kong from anyone, and claim priority of win, then kong or pung, then chow. "
                "Winning hands include Seven Pairs and Thirteen Orphans, scored in faan (capped at 13) and paid at 2 to the power of the faan.")),
            ("tech", "No game server", p(
                "The game logic runs in the host's browser. Moves travel through a public <b>MQTT</b> relay over secure WebSockets, with fallback brokers, "
                "and each player only receives their own hand. Every message is encrypted with <b>AES-GCM</b> using a key derived from the table code, "
                "so the relay only sees scrambled data. If the host refreshes, the game resumes from local storage.",
                "The trade-off is that the host has to keep the tab open: if the host leaves, the table pauses until they come back. "
                "Flower and season tiles and robbing a kong aren't in yet.")),
        ],
    ),
    dict(
        slug="red-sector",
        title="Red Sector",
        page_title="Red Sector",
        kind="Game · WebGL2",
        lede="A first-person tactical shooter against AI bots, written in raw WebGL2 with no libraries, in one HTML file.",
        facts=[("When", "Nov 2026"), ("Type", "Personal project"), ("Stack", "WebGL2 · GLSL · JavaScript")],
        actions=[("Play now", PLAY, "https://hokwaichan.github.io/red-sector/"), ("Code", CODE, "https://github.com/hokwaichan/red-sector")],
        hero=shot("images/cover.jpg", "Red Sector title screen over a sandstone level"),
        sections=[
            ("play", "Playing", p(
                "Each round drops you into a maze of sandstone walls and crates with a rifle and a minimap. Clear the bots to finish the round. "
                "WASD moves, Shift walks quietly so the bots can't hear you, Space jumps (you can climb the crates), the mouse aims and fires, and R reloads.")
                + wide([
                    ("images/round.jpg", "Red Sector: the start of round 1, with three enemies, the minimap and a bot down the corridor"),
                    ("images/level.jpg", "Red Sector: looking up a sandstone corridor with the rifle, health and ammo"),
                ])),
            ("bots", "The bots", ticks([
                "<b>Patrol</b> the map with grid pathfinding (breadth-first search).",
                "<b>Spot</b> you with a field-of-view cone and a line-of-sight raycast. Crates are short, so you can see over them, and so can they.",
                "<b>Engage</b> after a reaction delay: three-round bursts while strafing, keeping their distance, and retreating when hurt.",
                "<b>Hear</b> gunshots and running footsteps, then hunt your last known position and search before giving up.",
                "Every round adds bots and makes them faster and more accurate.",
            ])),
            ("render", "Rendering", ticks([
                "Shadow mapping with a depth texture and hardware comparison (3×3 PCF).",
                "Instanced rendering for the whole world, the bots, tracers and particles.",
                "Procedural sandstone, crate and floor textures written in GLSL 300 es, and a separate pass for the rifle.",
            ])),
        ],
    ),
    dict(
        slug="neon-drift",
        title="Neon Drift",
        page_title="Neon Drift",
        kind="Game · WebGL2",
        lede="A synthwave runner: steer between neon pillars, dodge the blocks and grab the gold. Raw WebGL2, no libraries, one HTML file.",
        facts=[("When", "Nov 2026"), ("Type", "Personal project"), ("Stack", "WebGL2 · GLSL")],
        actions=[("Play now", PLAY, "https://hokwaichan.github.io/neon-drift/"), ("Code", CODE, "https://github.com/hokwaichan/neon-drift")],
        hero=shot("images/cover.jpg", "Neon Drift: a ship racing over a neon grid towards a synthwave sun"),
        sections=[
            ("play", "Playing", p(
                "The track scrolls towards a setting synthwave sun. Steer with the arrow keys or A and D, or drag on a touch screen; "
                "Space or a tap starts and retries. A block ends the run, the speed climbs the longer you last, and your best score is saved in the browser.")
                + shot("images/run.jpg", "Neon Drift mid-run: the ship between glowing pillars, with the score and speed at the top")),
            ("render", "Rendering", ticks([
                "Instanced rendering (<code>drawArraysInstanced</code>) for every block, pillar, orb and particle.",
                "A full-screen-triangle sky drawn from <code>gl_VertexID</code>, with no vertex buffer.",
                "An anti-aliased grid using <code>fwidth</code>, neon edges drawn in the shader, and distance fog.",
            ])),
        ],
    ),
    # ---------------- learning apps ----------------
    dict(
        slug="mintmark",
        title="Mintmark",
        page_title="Mintmark",
        kind="Learning app · Full stack",
        lede="A mobile-first app for learning English words through real sentences, from everyday examples to famous lines from films, books and speeches.",
        facts=[("When", "Oct 2026 – now"), ("Type", "Personal project"), ("Stack", "Next.js · TypeScript · Neon Postgres")],
        actions=[("Try it", VISIT, "https://mintmark-english.vercel.app")],
        hero=shot("images/cover.jpg", "Mintmark welcome screen with Mint, the highlighter mascot"),
        sections=[
            ("what", "What it does", p(
                "Every word comes with example sentences, famous quotes, a translation in the learner's own language, common mistakes and a memory hook. "
                "Mint, a highlighter, is the mascot.") + ticks([
                "<b>Today:</b> the daily goal, streak and a word of the day.",
                "<b>Words:</b> topic lists, the full word bank, and saved words and sentences.",
                "<b>Dictionary:</b> tap any word anywhere to look it up and save it.",
                "<b>Practice:</b> spaced-repetition review, weak words, listening, speaking, writing, 58 grammar lessons from A1 to C1, and reading.",
            ]) + phones([
                ("images/today.jpg", "Mintmark Today screen: daily goal, this week's streak and the word of the day"),
                ("images/word.jpg", "Mintmark word page for 'decision' with its meanings, pronunciation and an Add to my deck button"),
                ("images/practice.jpg", "Mintmark Practice screen: weak words, listening, speaking, grammar, reading, writing, word partners and sound pairs"),
                ("images/reading.jpg", "Mintmark graded reading: a short story with the share of words already known and new words to learn"),
            ])),
            ("practice", "Practice that targets the hard parts", p(
                "Beyond flashcards, the drills go after what learners actually get wrong. <b>Word partners</b> teaches collocations "
                "(you <i>lose</i> your temper, you <i>make</i> a decision). <b>Sound pairs</b> plays one of two similar words, such as pass and path, "
                "and asks which one you heard. <b>Grammar bites</b> are 2 to 3 minute lessons grouped by level, and every reading shows how much of the "
                "text you already know before you start.")
                + phones([
                    ("images/partners.jpg", "Mintmark Word partners quiz: pick the word that completes 'your temper'"),
                    ("images/grammar.jpg", "Mintmark Grammar bites: a tip of the day and short lessons on the present perfect"),
                ])),
            ("languages", "Five interface languages", p(
                "It was built first for Cantonese speakers in Hong Kong, and now runs in 繁體中文, 简体中文, 日本語, 한국어 and English. "
                "Simplified Chinese is converted from the Hong Kong text with OpenCC. Japanese and Korean meanings come from Wiktionary and "
                "sentence translations from Tatoeba, and missing translations are made on demand and stored.")),
            ("stack", "How it's built", ticks([
                "Next.js 16 (App Router) with TypeScript and Tailwind CSS 4.",
                "Neon Postgres with the Drizzle ORM, and embedded PGlite for local development.",
                "Better Auth for email and password sign-in with a 6-digit code, plus Google.",
                "Hosted on Vercel, and installable on a phone as a PWA.",
            ])),
        ],
    ),
    dict(
        slug="hibi-japanese",
        title="Hibi 日々",
        page_title="Hibi Japanese",
        kind="Learning app",
        lede="A Japanese learning app from zero to JLPT N4, made for Cantonese speakers who read Traditional Chinese, and styled like a kanji practice notebook.",
        facts=[("When", "Nov 2026"), ("Type", "Personal project"), ("Stack", "JavaScript · FSRS · Claude")],
        actions=[("Try it", VISIT, "https://hibi-japanese-ochre.vercel.app")],
        hero=shot("images/cover.jpg", "Hibi's Today screen: kana in notebook squares and the daily session"),
        sections=[
            ("inside", "What's inside", ticks([
                "A daily session scheduled with the <b>FSRS-4.5</b> spaced-repetition algorithm: reviews first, then new items.",
                "All 208 hiragana and katakana, each with a picture keyword and notes on look-alikes such as シ and ツ.",
                "1,373 words in 129 lessons, with false-friend warnings (手紙, 勉強) and Traditional forms (学 → 學).",
                "<b>754 kanji</b> with stroke order, Cantonese readings (粵), on and kun readings, and the words you already know that use them.",
                "55 grammar patterns, graded stories with tap-to-look-up, and a dictionary of about 23,000 words.",
            ]) + phones([
                ("images/learn.jpg", "Hibi Learn tab: kana lessons in order, starting with the vowels and the K row"),
                ("images/practice.jpg", "Hibi Practice tab: picture vocab, dictation and shadowing"),
                ("images/read.jpg", "Hibi Read tab: short graded stories at N5 level"),
                ("images/dictionary.jpg", "Hibi Dictionary: search 23,120 words by kanji, kana, romaji, English or Traditional Chinese"),
            ])),
            ("study", "A day of study", ticks([
                "The <b>daily session</b> opens with what's due for review, rated Again, Hard, Good or Easy, and then a few new items. A week strip shows which days you studied.",
                "<b>Picture vocab</b> covers 359 words in sets of 12: a word list, picture-first flashcards and a 10-question quiz.",
                "<b>Practice</b> adds dictation, shadowing with speech scoring, a 60-second kana sprint and lesson flashcards. None of it changes your review schedule.",
                "<b>Read</b> has graded stories where tapping a word shows its dictionary form (行きます → 行く), and you can paste in any Japanese text to read the same way.",
            ])),
            ("claude", "Claude features", p(
                "The full version runs on claude.ai and adds a tutor that knows what you've learned, new stories written from your own vocabulary, "
                "fresh example sentences and speech scoring. The public website runs the same app with those features hidden.")),
            ("design", "Design", p(
                "Every character sits in its own 原稿用紙 square, like a practice notebook. Romaji sits under each kana sound, so learners can see "
                "exactly which letters go with which character.")),
        ],
    ),
    dict(
        slug="nihongo-nest",
        title="Nihongo Nest",
        page_title="Nihongo Nest",
        kind="Learning app · Full stack",
        lede="A cozy Japanese app for beginners: kana, 160+ words, 45 travel phrases and the first 40 kanji, in short lessons, games and flashcards.",
        facts=[("When", "Oct 2026"), ("Type", "Personal project"), ("Stack", "React · TypeScript · Supabase")],
        actions=[("Try it", VISIT, "https://japanese-learning-pearl.vercel.app")],
        hero=shot("images/cover.jpg", "Nihongo Nest sign-in screen with its bird mascot"),
        sections=[
            ("learn", "Lessons and practice", ticks([
                "A winding path of 8 units and 41 lessons, each going from intro cards to exercises to results.",
                "Kana charts with audio, example words and a writing pad.",
                "Practice games: a kana speed quiz, listening, vocabulary match, fill in the blank and a mistakes review.",
                "Flip cards scheduled with an SM-2-style algorithm, and a searchable dictionary and phrasebook.",
                "Every screen and explanation in English and 繁體中文.",
            ]) + phones([
                ("images/home.jpg", "Nihongo Nest home: daily goal, continue learning, words due for review and the word of the day"),
                ("images/learn.jpg", "Nihongo Nest Learn path: Unit 1, Hiragana, with the first lessons along a winding path"),
                ("images/kana.jpg", "Nihongo Nest hiragana chart with romaji under each character"),
                ("images/practice.jpg", "Nihongo Nest Practice: kana speed quiz, listening challenge and vocabulary match, each with easy, normal and hard"),
                ("images/phrasebook.jpg", "Nihongo Nest phrasebook: greetings with furigana, English and audio"),
                ("images/dictionary.jpg", "Nihongo Nest dictionary: 207 entries with filters for basics, numbers, food and travel"),
            ])),
            ("start", "First visit", p(
                "Piyo, the bird mascot, walks new learners through a short setup: the interface language, their name, why they're learning (travel, "
                "anime and games, work, or just for fun), a daily goal, and where to start (complete beginner, or already knowing some kana). The home "
                "screen then shows the streak, XP and daily-goal ring, the next lesson, words due for review and a word of the day. Badges, levels and "
                "an avatar live on the profile.")),
            ("accounts", "Accounts and sync", p(
                "Sign-in uses Supabase Auth: Google, or email and password confirmed with a 6-digit code. "
                "Progress is stored in one Postgres row per user, so it follows you across devices.")),
            ("stack", "How it's built", p("React and TypeScript on Vite, with Zustand for state and Tailwind CSS.")),
        ],
    ),
    dict(
        slug="tradeschool",
        title="TradeSchool",
        page_title="TradeSchool",
        kind="Learning app",
        lede="Learn trading from beginner to intermediate with interactive lessons, real charts and risk-free paper trading. Educational only, with simulated money.",
        facts=[("When", "Oct – Nov 2026"), ("Type", "Personal project"), ("Stack", "React · TypeScript · Lightweight Charts")],
        actions=[("Try it", VISIT, "https://hokwaichan.github.io/Learn-Trading/"), ("Code", CODE, "https://github.com/hokwaichan/Learn-Trading")],
        hero=shot("images/cover.jpg", "TradeSchool home screen with lessons, a daily challenge and a paper account"),
        sections=[
            ("learn", "What you can do", ticks([
                "86 short lessons, quizzes, a chart-pattern trainer and a glossary.",
                "Charts, futures, options and market replay, all with a simulated $10,000 account.",
                "A backtester, a trade journal and analytics.",
                "English and 繁體中文, on a phone, tablet or desktop.",
            ])),
            ("tour", "A tour", p(
                "18 modules run from the basics (what markets are, order types, the spread) through candlesticks, market structure, chart patterns, "
                "indicators, strategies and risk management to futures and options. Lessons teach with pictures, interactive charts and short text; "
                "each one has a short quiz, each module ends with a 10-question test, and the trainer brings back the questions you missed using spaced repetition.")
                + wide([
                    ("images/lesson.jpg", "TradeSchool lesson on candlestick bodies and wicks, with a labelled candle diagram"),
                    ("images/trainer.jpg", "TradeSchool trainer: a short drill asking what to do when a stock moves after you buy"),
                ])
                + p("The practice side uses live crypto prices with paper money: a chart workspace with indicators, drawings and order entry; futures with "
                    "leverage, margin and liquidation; a simulated option chain with a strategy builder; replay, which trades past prices candle by candle "
                    "with the future hidden; and a backtester for rule-based strategies with no code. Every paper trade lands in the journal, and "
                    "Ctrl+K searches screens, symbols, lessons and glossary terms.")
                + wide([
                    ("images/charts.jpg", "TradeSchool chart screen: BTC/USDT candles, an order ticket and the positions table"),
                    ("images/options.jpg", "TradeSchool options screen: a chart above a simulated option chain and the strategy builder"),
                    ("images/replay.jpg", "TradeSchool replay: choose a symbol, date and speed to practise on a past day"),
                    ("images/backtest.jpg", "TradeSchool backtester: pick a strategy such as an EMA crossover and run it"),
                ])),
            ("built", "How it's built", p(
                "Everything runs in the browser, with no backend needed. Progress and paper accounts are saved locally, and an optional sign-in "
                "syncs them between devices through Neon Auth and the Neon Data API.",
                "Under the hood: React, Vite, Zustand and TradingView's Lightweight Charts. Vitest covers the logic, a Playwright smoke run drives every "
                "screen in a real browser, and an axe accessibility audit checks every screen in both themes.")),
        ],
    ),
    # ---------------- websites & web apps ----------------
    dict(
        slug="squadup",
        title="Squadup",
        page_title="Squadup",
        kind="Web app · Full stack",
        lede="Plan the whole night out with one link. The host offers a few nights and places, friends RSVP and vote, "
             "and the same link holds the plan, the chat, the photos and the bill.",
        facts=[("When", "Dec 2026"), ("Type", "Personal project"), ("Stack", "Next.js · Postgres · Tailwind CSS")],
        actions=[("Visit the app", VISIT, "https://squadup-party.vercel.app"), ("Sample invite", VISIT, "https://squadup-party.vercel.app/e/maya-25")],
        hero=shot("images/cover.jpg", "Squadup homepage: plan the whole night out with one link, with a route from picking a night to splitting the bill"),
        sections=[
            ("host", "Hosting a party", p(
                "A host signs in with an email code or Google and creates a party in four steps: its name, up to 5 nights picked on a calendar, "
                "up to 4 stops with places to vote on, and the details. A stop can be dinner, drinks, karaoke, bowling or an escape room. "
                "Then they share the link, watch the votes, and confirm the night and each place.")
                + shot("images/host.jpg", "Squadup host page: the party as a big ticket, with calendar pages to confirm a night and a guest list printed like a receipt")),
            ("guests", "Joining from the link", p(
                "Guests answer Going, Maybe or Can't make it, with no app or account. After that they vote and get five tabs:")
                + ticks([
                    "<b>Plan</b>: the night and its stops, the votes, who's coming and what to bring. Once things are confirmed, it adds calendar links and directions.",
                    "<b>Chat</b>: messages, photos and places to talk over.",
                    "<b>Places</b>: search for places near the party and add them to a vote.",
                    "<b>Photos</b>: a shared album of the night.",
                    "<b>Bill</b>: receipts, who owes whom, and links to pay each person.",
                ]) + wide([
                    ("images/plan.jpg", "Squadup plan tab: votes for the night and for dinner, next to the list of who's coming"),
                    ("images/places.jpg", "Squadup places tab: karaoke places in a list and as numbered pins on a map"),
                ]) + phones([
                    ("images/phone-plan.jpg", "Squadup on a phone: voting for a night and a dinner place"),
                    ("images/phone-chat.jpg", "Squadup on a phone: the group chat, with a karaoke place shared in it"),
                    ("images/phone-bill.jpg", "Squadup on a phone: the bill, showing who owes you"),
                ])),
            ("bill", "Splitting the bill", p(
                "Anyone in the party can add a receipt for something they paid. It's split evenly between the people who were there, or by item, "
                "where each person ticks what they had and tax and tip are shared in proportion. Shares are in whole cents that add up to the exact total.",
                "The Bill tab works out the fewest payments that settle everyone, with pay buttons for Venmo, PayPal and Cash App.")
                + shot("images/bill.jpg", "Squadup bill tab: what you're owed, next to a dinner receipt where each person ticks what they had")),
            ("built", "How it's built", ticks([
                "<b>Next.js 16</b>, React 19 and Tailwind CSS 4 on Vercel, with plain <b>Postgres</b> and photo storage on Neon.",
                "Open pages ask the server for changes every 4 seconds. That costs one tiny query, and the full party is sent only when something changed.",
                "Guests are recognised by a signed cookie, and only people who RSVP'd can see the guest list, votes, chat, photos and bill.",
                "Place search uses Foursquare, and maps use MapLibre with OpenFreeMap.",
                "16 languages, and light or dark mode to match the device.",
            ])),
        ],
    ),
    dict(
        slug="slowly-tech",
        title="Slowly Tech",
        page_title="Slowly Tech",
        kind="Website · Small business",
        lede="The website for Slowly Tech: patient, in-home tech help for seniors on Oʻahu, in English, Cantonese and Mandarin.",
        facts=[("When", "Nov 2026"), ("Role", "Design and development"), ("Stack", "HTML · Vercel Functions · Neon Postgres")],
        actions=[("Visit the site", VISIT, "https://slowly-tech.vercel.app")],
        hero=shot("images/cover.jpg", "Slowly Tech homepage: tech help at home for seniors"),
        sections=[
            ("site", "The public site", ticks([
                "One static page with no build step: services, prices, how a visit works, booking, about, and questions, in three languages.",
                "The booking form turns a visitor's choices into a pre-filled text message or email.",
                "Its illustrations are drawn by a script in the repo, and there's a printable flyer to match.",
            ]) + wide([
                ("images/services.jpg", "Slowly Tech services: phones and tablets, video calls, scam checks, wifi and printers, photo backup and health apps"),
                ("images/how.jpg", "Slowly Tech: how a visit works, in three steps"),
                ("images/prices.jpg", "Slowly Tech prices: remote help, a home visit and the monthly Tech Buddy plan"),
                ("images/flyer.jpg", "The top of the printable Slowly Tech flyer, in English and Chinese"),
            ])),
            ("design", "Designed for older eyes and hands", p(
                "The audience is seniors and their families, so the page stays calm: large type, high contrast, one idea per section, and plain words "
                "instead of tech terms. Booking is a four-step form that asks one thing at a time (what you need, which days, what time, how to reach you), "
                "and a language switch in the header changes every line between English, Traditional Chinese and Simplified Chinese. The services list speaks to real worries, such as "
                "spotting fake calls and texts, and setting up telehealth and Med-QUEST.")),
            ("behind", "Behind the page", p(
                "A small private area runs as <b>Vercel serverless functions</b> on a <b>Neon Postgres</b> database: an admin dashboard with the client list, "
                "notes, CSV import, analytics and a map, and accounts where clients see their own details and visit log.",
                "Client data lives only in the database. Every API route checks the session on the server, and a client can only ever read their own record.")),
        ],
    ),
    dict(
        slug="gather-church",
        title="Gather",
        page_title="Gather",
        kind="Web app · Full stack",
        lede="A church connection app: churches post events, members see what's happening, and anyone can find a church near them, in four languages.",
        facts=[("When", "Oct 2026"), ("Status", "Trial, on sample data"), ("Stack", "Next.js · Supabase · Leaflet")],
        actions=[("Visit the app", VISIT, "https://gather-church-sigma.vercel.app")],
        hero=shot("images/cover.jpg", "Gather homepage: gather with your church family"),
        sections=[
            ("what", "What it does", ticks([
                "<b>Events</b> are public or members-only, and always shown in the church's own time zone.",
                "<b>A church directory</b> by state and city or on a map. Real Hawaiʻi churches come from OpenStreetMap as unclaimed listings until a church registers.",
                "<b>Membership</b> by invite code, or by asking to join and waiting for approval.",
                "<b>Church admins</b> manage members, roles, invites, events and their church profile. A platform admin approves churches.",
            ])),
            ("roles", "Five roles", p(
                "A <b>visitor</b> sees public events, church pages and the directory. A <b>member</b> also sees their churches' members-only events. "
                "<b>Church staff</b> create events and approve ordinary members, a <b>church admin</b> also handles roles, invites and the church profile, "
                "and the <b>platform admin</b> approves or suspends churches. An event's address can stay hidden until someone RSVPs.")),
            ("languages", "Four languages", p(
                "Every screen is in English, Traditional Chinese, Japanese and Korean. Churches write events in the languages they use; "
                "if a reader's language is missing, another is shown with an “original language” label.")
                + wide([
                    ("images/japanese.jpg", "Gather homepage in Japanese"),
                    ("images/about.jpg", "Gather About page: helping churches gather"),
                ])),
            ("stack", "How it's built", p(
                "Next.js 16 with TypeScript, Tailwind CSS and shadcn/ui, next-intl for the languages, and Supabase for sign-in, file storage and a Postgres "
                "database with <b>row-level security</b> for the five roles. Maps use Leaflet with OpenStreetMap, tests use Vitest and Playwright, and it all "
                "runs on free tiers.",
                "Next on the list: RSVPs, reminders and emails, then donations.")),
        ],
    ),
    # ---------------- tools ----------------
    dict(
        slug="relay",
        title="Relay",
        page_title="Relay",
        kind="Developer tool",
        lede="Watch an AI agent team at work: who is doing what, who is waiting on whom, every message and tool call, as a live graph, a pixel-art office and a timeline.",
        facts=[("When", "Nov 2026"), ("Type", "Personal project"), ("Stack", "JavaScript · Python")],
        actions=[],
        hero=shot("images/cover.jpg", "Relay showing a lead agent and five specialists as a team graph"),
        sections=[
            ("see", "What you see", ticks([
                "<b>Team graph:</b> the lead in the middle and the team around it, with messages travelling along the lines as labelled dots.",
                "<b>Pixel office:</b> agents walk to their desks when busy, type for edits, read for searches and run commands, then wander to the lounge when idle. All the art is drawn in code.",
                "<b>One line that answers the question</b>, such as who has been waiting on whom and for how long.",
                "Totals for tasks, messages, tool calls, tokens and run time, plus an agent panel, a filterable activity log and a timeline per agent.",
            ]) + wide([
                ("images/graph.jpg", "Relay team graph mid-run: the lead Atlas in the middle, five specialists around it, the task list and the activity log"),
                ("images/pixels.jpg", "Relay pixel office: agents at their desks and in the lounge, with the agent panel on the right"),
            ])),
            ("replay", "Replaying a real session", p(
                "Each Claude Code session becomes a team: the main session is the lead, every helper agent is a team member, each turn or helper job is a task, "
                "and every tool call is a bar on the timeline. Times are real, but quiet stretches longer than 45 seconds (you away, a permission prompt left open) "
                "are squeezed to 4 seconds and marked with a dotted line, so a long session replays in minutes at 1×, 4×, 16× or 64×, and the scrubber jumps to any moment.")),
            ("simulate", "Simulated teams", p(
                "The Team screen edits a simulated team (each agent's name, role, model and tools, who leads, and the mission's tasks) and saves it in the browser. "
                "Two presets are included: a feature squad shipping a dark-mode toggle, where a test fails once and gets fixed, and a research desk choosing a vector database. "
                "The same team and seed always play out the same way, and teams import and export as JSON. Space starts or pauses, S steps, R resets and 1 to 4 set the speed.")),
            ("run", "How it works", p(
                "Plain HTML, CSS and JavaScript with no build step and no dependencies. It can play a simulated team, or a small optional Python server "
                "reads the Claude Code sessions on your computer and shows every running session live, with each session's helper agents around it.")),
        ],
    ),
    dict(
        slug="pc-remote",
        title="PC Remote",
        page_title="PC Remote",
        kind="Tool · Python",
        lede="Monitor and control a Windows PC from your phone's browser.",
        facts=[("When", "Nov 2026"), ("Type", "Personal project"), ("Stack", "Python · FastAPI · psutil")],
        actions=[],
        hero=GLYPH["pc-remote"],
        sections=[
            ("features", "What it does", ticks([
                "Live CPU, memory, NVIDIA GPU, network and disk, what's open on screen, and whether someone is using the PC.",
                "A screenshot or a live view of the screen.",
                "Running programs grouped by name, with a button to end them.",
                "Media keys, volume, lock, screen off, sleep, restart and shut down, plus a two-way shared clipboard.",
                "One-tap buttons for your own scripts, set in a JSON file.",
            ])),
            ("safe", "Kept private", p(
                "Access needs a token. Instead of opening a port on the router, it's reached from anywhere through <b>Tailscale</b>, so only your own devices "
                "can connect. Added to the phone's home screen, it works like an app.")
                + ticks([
                    "After 5 wrong tokens, that device is blocked for 5 minutes.",
                    "Buttons only run the commands listed in <code>actions.json</code>; there's no box for running anything else.",
                    "Core Windows processes and Microsoft Defender can't be ended from the phone.",
                ])),
            ("limits", "Known limits", p(
                "Volume buttons press the volume keys, about 10% a tap, so there's no exact slider. GPU stats need an NVIDIA card, and CPU temperature isn't shown "
                "because Windows doesn't expose it without admin tools. Screenshots come back black while the PC is locked or showing an admin prompt.")),
        ],
    ),
    dict(
        slug="pocket-budget",
        title="Pocket",
        page_title="Pocket budget tracker",
        kind="Mobile app · React Native",
        lede="An offline-first budget tracker for your phone. All data stays on the device: no accounts and no server.",
        facts=[("When", "Nov 2026"), ("Type", "Personal project"), ("Stack", "Expo · React Native · TypeScript")],
        actions=[],
        hero=GLYPH["pocket-budget"],
        sections=[
            ("features", "Features", ticks([
                "<b>Safe to spend today:</b> what's left in the monthly budget divided by the days remaining, minus what you've already spent today.",
                "Quick add for expenses and income, with a category, note and date.",
                "A monthly budget per category with progress bars, and alerts at 80% and 100%.",
                "A spending-by-category donut chart and the full transaction history.",
            ])),
            ("screens", "The screens", p(
                "The repo also has a clickable one-file prototype of the screens, shown here. Home leads with the safe-to-spend number "
                "and a donut of where the money went, History groups transactions by day, and Budgets shows each category's bar and how much is left per day. "
                "A round + button opens quick add from anywhere. Everything is saved on the device with AsyncStorage.")
                + phones([
                    ("images/home.jpg", "Pocket home: safe to spend today, income and spending, a category donut and recent transactions"),
                    ("images/history.jpg", "Pocket history: transactions grouped by day with category icons"),
                    ("images/budgets.jpg", "Pocket budgets: a progress bar per category with what's left per day"),
                ])),
            ("next", "What's next", p("Recurring transactions, CSV import from bank statements, month-over-month insights and savings goals.")),
        ],
    ),
]

# Cards on projects.html. img is relative to the project's folder; glyph (inner HTML) replaces the image.
CARDS = {
    "rune-realm": dict(img="images/cover.jpg", alt="Rune Realm: a Nuclear Blast throwing houses into the air", kind="Spell-casting · 3D · 2026",
                       text="Defend a village with nine spells cast by hand signs at your webcam. Buildings break apart piece by piece and fire spreads.",
                       chips=["Three.js", "Rapier", "MediaPipe"]),
    "skyshard-online": dict(img="images/combat.jpg", alt="Skyshard Online: a player in the village on a floating isle", kind="3D action MMORPG · 2026",
                            text="Climb floating sky-isles and beat each floor's guardian, alone or with friends. Realistic Three.js rendering and a Node.js WebSocket server.",
                            chips=["Three.js", "WebGL2", "Node.js", "WebSockets"]),
    "emberfall": dict(img="images/dragon.jpg", alt="Emberfall: a red dragon breathing fire in a boss fight", kind="Pixel-art RPG · 2026",
                      text="A 16-bit sword-and-magic RPG with touch and gamepad controls, cloud saves and a shared online world with permadeath.",
                      chips=["JavaScript", "Canvas", "Postgres"]),
    "3d-chess": dict(img="images/cover.jpg", alt="3D chess board floating in space", kind="3D · 2026",
                     text="Play the computer, a friend, or someone online, on a board floating in space. The AI searches in a Web Worker.",
                     chips=["Three.js", "chess.js", "WebSockets"]),
    "mahjong-table": dict(img="images/game.jpg", alt="Mahjong Table: a game in progress with four walls of tiles", kind="Multiplayer · 2026",
                          text="Hong Kong-style mahjong for four: share a link and bots fill the empty seats. Runs in the host's browser over an encrypted relay.",
                          chips=["JavaScript", "MQTT", "AES-GCM"]),
    "red-sector": dict(img="images/level.jpg", alt="Red Sector: aiming a rifle down a sandstone corridor", kind="FPS · WebGL2 · 2026",
                       text="A first-person shooter with bots that patrol, hear your footsteps and hunt you down. Raw WebGL2, no libraries.",
                       chips=["WebGL2", "GLSL", "Game AI"]),
    "neon-drift": dict(img="images/run.jpg", alt="Neon Drift: a ship racing towards a synthwave sun", kind="Runner · WebGL2 · 2026",
                       text="A synthwave runner with an anti-aliased neon grid and instanced rendering, in one HTML file.",
                       chips=["WebGL2", "GLSL"]),
    "archers-quest": dict(img="images/combat.png", alt="Boss fight in Archer's Quest", kind="Unity · 2024",
                          text="Choose two of three training grounds, earn the skills they teach, then take them into a boss fight.",
                          chips=["Unity", "C#"]),
    "mintmark": dict(img="images/thumb.jpg", alt="Three Mintmark screens: today's plan, practice and a word card", kind="Full stack · 2026",
                     text="Learn English vocabulary through real sentences and famous quotes. An installable app in five interface languages, built first for Hong Kong learners.",
                     chips=["Next.js", "TypeScript", "Neon", "PWA"]),
    "hibi-japanese": dict(img="images/thumb.jpg", alt="Three Hibi screens: learn, practice and read", kind="Japanese · 2026",
                          text="Zero to JLPT N4 for Cantonese speakers: FSRS reviews, 754 kanji with Cantonese readings, graded stories and a Claude tutor.",
                          chips=["JavaScript", "FSRS", "Claude"]),
    "nihongo-nest": dict(img="images/thumb.jpg", alt="Three Nihongo Nest screens: home, kana chart and phrasebook", kind="Japanese · 2026",
                         text="Kana, beginner words, travel phrases and first kanji in short lessons and games, in English and 繁體中文.",
                         chips=["React", "TypeScript", "Supabase"]),
    "tradeschool": dict(img="images/charts.jpg", alt="TradeSchool candlestick chart with indicators", kind="Trading · 2026",
                        text="86 lessons, real charts and paper trading with simulated money, all in the browser, in English and 繁體中文.",
                        chips=["React", "TypeScript", "Charts"]),
    "squadup": dict(img="images/thumb.jpg", alt="Squadup host page: a birthday dinner as a big ticket, above calendar pages with votes", kind="Full stack · 2026",
                    text="Plan a night out from one link: friends RSVP, vote on the night and places, chat, share photos and split the bill. In 16 languages.",
                    chips=["Next.js", "Postgres", "Tailwind"]),
    "slowly-tech": dict(img="images/cover.jpg", alt="Slowly Tech homepage", kind="Small business · 2026",
                        text="In-home tech help for seniors on Oʻahu, in three languages. A static site with a private admin dashboard on Neon Postgres.",
                        chips=["HTML", "Vercel", "Neon"]),
    "gather-church": dict(img="images/cover.jpg", alt="Gather homepage", kind="Full stack · 2026",
                          text="Churches post events, members follow along, and visitors find a church on the map. Four languages, with Supabase row-level security.",
                          chips=["Next.js", "Supabase", "Leaflet"]),
    "inspiralor": dict(img="images/home.jpg", alt="Inspiralor homepage: revive, adopt and remix unfinished ideas", glyph='<span class="c">// abandoned ideas, adopted</span>'
                             '<span><span class="k">project</span>.status = <span class="s">"abandoned"</span></span>'
                             '<span><span class="k">you</span>.adopt(project)</span>'
                             '<span><span class="k">project</span>.status = <span class="s">"alive"</span> ✦</span>',
                       kind="Full stack · Solo",
                       text="A place to post the projects you gave up on, so someone else can pick them up. Uploads, profiles, search and real-time chat.",
                       chips=["Next.js", "TypeScript", "SQL"]),
    "voluntree": dict(img="images/landing-page.png", alt="Voluntree landing page", kind="Full stack · Team of 8",
                      text="Volunteers search for opportunities; organizations post events and track their numbers.",
                      chips=["Meteor", "React", "MongoDB"]),
    "manoa-trade-your-stuff": dict(img="images/landing.jpg", alt="Mānoa Trade Your Stuff homepage over a photo of the UH Mānoa campus", glyph='<span class="big">⇄</span>'
                                         '<span><span class="k">buy</span> · <span class="k">sell</span> · <span class="k">trade</span></span>'
                                         '<span class="c">// for the UH Mānoa campus</span>',
                                   kind="Full stack · ICS 314",
                                   text="A campus marketplace for UH students. I built the profile pages and reworked how items are listed and browsed.",
                                   chips=["Meteor", "React", "TestCafe"]),
    "national-science-foundation-geopaths-impact": dict(img="images/thumb.jpg", alt="KCC STEM event cards: Open House, SURF and a superconductivity conference", kind="Web design · Leadership · 2021–22",
                                                        text="Designed the event pages for the KCC STEM website and helped run the STEM Expo and SURF research fair.",
                                                        chips=["Elementor", "SEO"]),
    "relay": dict(img="images/pixels.jpg", alt="Relay pixel-art office view of the team", kind="Developer tool · 2026",
                  text="See an AI agent team at work as a live graph, a pixel-art office and a timeline, from a simulation or your own Claude Code sessions.",
                  chips=["JavaScript", "Python"]),
    "pc-remote": dict(glyph='<span class="c">$ start.bat</span>'
                            '<span><span class="k">PC Remote</span> is running</span>'
                            '<span>cpu <span class="s">12%</span> · gpu <span class="s">8%</span> · ram <span class="s">41%</span></span>',
                      kind="Python · 2026",
                      text="Check CPU, GPU and apps, see the screen, and control media and power from your phone. Token access over Tailscale.",
                      chips=["Python", "FastAPI", "psutil"]),
    "pocket-budget": dict(img="images/thumb.jpg", alt="Three Pocket Budget screens: budgets, home and history", glyph='<span class="c">// safe to spend today</span><span class="big">$42.18</span>'
                                '<span><span class="k">budget</span> left ÷ <span class="k">days</span> left</span>',
                          kind="React Native · 2026",
                          text="Shows what's safe to spend today from your monthly budget. Offline-first; the data never leaves the phone.",
                          chips=["Expo", "React Native", "TypeScript"]),
    "semantic-segmentation-for-mars-terrain-analysis": dict(img="images/model-example.png", alt="Segmentation masks over Mars rover images",
                                                            kind="Computer vision · Research · 2024",
                                                            text="Rovers need to know rock from sand. I fine-tuned DeepLabV3, LRASPP and SAM on Mars imagery, reached 74% validation accuracy, and rebuilt scenes in 3D with COLMAP.",
                                                            chips=["PyTorch", "DeepLabV3", "SAM", "COLMAP"]),
    "distortion-generation-and-restoration": dict(img="images/thumb.jpg", alt="An original landscape beside its warped version", kind="Deep learning · 2024–25",
                                                  text="A pipeline that warps images in controlled ways, and a ResNet model trained to predict the warp so it can be undone.",
                                                  chips=["OpenCV", "PyTorch", "ResNet"]),
    "digital-ammo-counter": dict(img="images/thumb.jpg", alt="The ammo counter prototype: wiring, breadboard and display", kind="Hardware · ML · Team of 3",
                                 text="Counting rounds by hand is slow and error-prone. We built an Arduino counter with infrared sensors for the 25th Infantry Division.",
                                 chips=["Arduino", "TensorFlow", "Python"]),
    "sha-1": dict(glyph='<span class="c">$ ./sha1 "abc"</span><span class="s">a9993e36 4706816a</span>'
                        '<span class="s">ba3e2571 7850c26c</span><span class="s">9cd0d89d</span>',
                  kind="C · Cryptography · 2022",
                  text="The FIPS 180-1 hash in plain C: padding, the five registers and all 80 rounds, written for ICS 212.",
                  chips=["C", "Bitwise ops"]),
    "pokemon-gui": dict(img="images/pokeGui.png", alt="Pokémon GUI window", kind="Java · GUI",
                        text="A Swing interface for a Pokémon species hierarchy, sorting caught and encountered Pokémon with a stack and a priority queue.",
                        chips=["Java", "Swing"]),
}

# Sections of projects.html, in order: (id, filter label, heading, one-line intro, slugs).
CATEGORIES = [
    ("games", "Games", "Games",
     "Browser games, from raw WebGL2 to an online 3D MMORPG. Most are playable right now.",
     ["rune-realm", "skyshard-online", "emberfall", "3d-chess", "mahjong-table", "red-sector", "neon-drift", "archers-quest"]),
    ("learning", "Learning apps", "Learning apps",
     "Apps for learning languages and trading, built around spaced repetition and real examples.",
     ["mintmark", "hibi-japanese", "nihongo-nest", "tradeschool"]),
    ("web", "Websites & web apps", "Websites & web apps",
     "Sites and full-stack apps for nights out, a small business, churches, volunteers and campus life.",
     ["squadup", "slowly-tech", "gather-church", "inspiralor", "voluntree", "manoa-trade-your-stuff", "national-science-foundation-geopaths-impact"]),
    ("tools", "Tools", "Tools",
     "Small utilities I built for myself and kept using.",
     ["relay", "pc-remote", "pocket-budget"]),
    ("ml", "ML & research", "Machine learning & research",
     "Computer vision research, and a hardware prototype with a model inside.",
     ["semantic-segmentation-for-mars-terrain-analysis", "distortion-generation-and-restoration", "digital-ammo-counter"]),
    ("core", "C & Java", "C & Java",
     "Coursework that goes back to the fundamentals.",
     ["sha-1", "pokemon-gui"]),
]


def nav():
    return f"""    <a class="skip" href="#main">Skip to content</a>

    <nav class="nav" aria-label="Main">
      <div class="wrap">
        <a href="{R}index.html" class="mark" aria-label="Hok Wai Chan, home">hwc<span>.dev</span></a>
        <div class="nav-links" id="nav-links">
          <a href="{R}index.html#experience" data-nav="experience">Experience</a>
          <a href="{R}projects.html" data-nav="projects">Projects</a>
          <a href="{R}papers.html" data-nav="papers">Research</a>
          <a href="{R}life.html" data-nav="life">Life</a>
          <a href="{R}index.html#contact">Contact</a>
          <a href="{R}content/resume/Resume.pdf" target="_blank" class="only-mobile">Résumé</a>
        </div>
        <div class="nav-end">
          <a href="{R}content/resume/Resume.pdf" class="btn btn-ghost btn-sm" target="_blank"><i class="fas fa-file-arrow-down"></i> Résumé</a>
          <button class="theme-btn" type="button" aria-label="Switch to light theme" title="Switch to light theme"><i class="fas fa-sun" aria-hidden="true"></i><i class="fas fa-moon" aria-hidden="true"></i></button>
          <button class="menu-btn" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="nav-links"><i class="fas fa-bars"></i></button>
        </div>
      </div>
    </nav>"""


def page(proj, nxt):
    facts = "".join(f"<div><span>{esc(k)}</span><b>{esc(v)}</b></div>" for k, v in proj["facts"])
    actions = ""
    for i, (label, icon, url) in enumerate(proj["actions"]):
        cls = "btn btn-primary" if i == 0 else "btn btn-ghost"
        target = ' target="_blank" rel="noopener"' if url.startswith("http") else ' target="_blank"'
        actions += f'<a class="{cls}" href="{esc(url)}"{target}><i class="{icon}"></i> {esc(label)}</a>'
    actions_html = f'<div class="detail-actions">{actions}</div>' if actions else ""
    toc = "".join(f'<a href="#{sid}">{esc(t)}</a>' for sid, t, _ in proj["sections"])
    body = ""
    for n, (sid, t, content) in enumerate(proj["sections"], 1):
        body += f'\n          <h2 id="{sid}" class="reveal"><span class="n">{n:02d}</span>{esc(t)}</h2>\n          <div class="reveal">{content}</div>'
    desc = proj["lede"]
    return f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{esc(proj['page_title'])} · Hok Wai Chan</title>
    <meta name="description" content="{esc(desc)}" />
    <meta property="og:title" content="{esc(proj['page_title'])} · Hok Wai Chan" />
    <meta property="og:description" content="{esc(desc)}" />
    <meta property="og:image" content="https://github.com/hokwaichan.png" />
    <meta name="theme-color" content="#0a0e13" />
    <link rel="icon" href="https://github.com/hokwaichan.png" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css" />
    <link rel="stylesheet" href="{R}styles/main.css" />
    <script src="{R}js/theme.js"></script>
  </head>
  <body data-page="projects">
{nav()}

    <header class="page-head">
      <canvas class="net" aria-hidden="true"></canvas>
      <div class="wrap" data-enter>
        <a href="{R}projects.html" class="back"><i class="fas fa-arrow-left"></i> All projects</a>
        <p class="eyebrow">{esc(proj['kind'])}</p>
        <h1>{esc(proj['title'])}</h1>
        <p class="lede">{esc(proj['lede'])}</p>
        <div class="facts">{facts}</div>
        {actions_html}
      </div>
    </header>

    <main id="main">
      <section class="detail">
        <div class="wrap">
          <nav class="toc" aria-label="On this page">{toc}</nav>
          <article class="prose">
          {proj['hero']}{body}
          <a class="next" href="../{nxt['slug']}/"><div><span>Next project</span><b>{esc(nxt['title'])}</b></div><i class="fas fa-arrow-right"></i></a>
          </article>
        </div>
      </section>
    </main>

    <footer>
      <div class="wrap"><span>© <span data-year>2026</span> Hok Wai Chan</span><a href="https://github.com/hokwaichan" target="_blank" rel="noopener">github.com/hokwaichan</a></div>
    </footer>

    <script src="{R}js/main.js"></script>
  </body>
</html>
"""


def card(proj, wide):
    c = CARDS[proj["slug"]]
    base = f"content/projects/{proj['slug']}/"
    if "glyph" in c and "img" not in c:   # a photo, when there is one, wins over the code art
        visual = f'<div class="img glyph" aria-hidden="true">{c["glyph"]}</div>'
    else:
        visual = f'<div class="img"><img src="{base}{c["img"]}" alt="{esc(c["alt"])}" loading="lazy" /></div>'
    chips = "".join(f'<span class="chip">{esc(x)}</span>' for x in c["chips"])
    cls = "card wide reveal" if wide else "card reveal"
    return f"""              <a class="{cls}" href="{base}">
                <span class="go" aria-hidden="true"><i class="fas fa-arrow-right"></i></span>
                {visual}
                <div class="body">
                  <span class="kind">{esc(c["kind"])}</span>
                  <h3>{esc(proj["title"])}</h3>
                  <p>{esc(c["text"])}</p>
                  <div class="chips">{chips}</div>
                </div>
              </a>"""


def wide_slots(n):
    """Which cards span two columns, so a 3-column grid has no empty cells."""
    if n % 3 == 1 and n > 1:
        return {0, n - 1}
    if n % 3 == 2:
        return {0}
    return set()


by_slug = {pr["slug"]: pr for pr in PROJECTS}
ordered = [s for _, _, _, _, slugs in CATEGORIES for s in slugs]
missing = set(by_slug) ^ set(ordered)
assert not missing, f"every project needs exactly one category: {missing}"
assert set(CARDS) == set(by_slug), f"every project needs a card: {set(CARDS) ^ set(by_slug)}"
assert len(ordered) == len(set(ordered)), "a project is listed in two categories"
PROJECTS = [by_slug[s] for s in ordered]

# projects.html: filter buttons and one section per category
buttons = ['            <button class="filter on" type="button" data-filter="all" aria-pressed="true">All</button>']
blocks = []
for cid, label, heading, intro, slugs in CATEGORIES:
    buttons.append(f'            <button class="filter" type="button" data-filter="{cid}" aria-pressed="false">{esc(label)}</button>')
    wides = wide_slots(len(slugs))
    cards = "\n".join(card(by_slug[s], i in wides) for i, s in enumerate(slugs))
    blocks.append(f"""          <section class="cat" id="{cid}" data-cat="{cid}" aria-labelledby="{cid}-title">
            <div class="cat-head reveal"><h2 id="{cid}-title">{esc(heading)}</h2><span class="rule"></span><span class="cat-n">{len(slugs):02d}</span></div>
            <p class="cat-intro reveal">{esc(intro)}</p>
            <div class="grid">
{cards}
            </div>
          </section>""")
generated = ('          <div class="filters" role="group" aria-label="Filter projects by category">\n'
             + "\n".join(buttons) + "\n          </div>\n\n" + "\n\n".join(blocks))
pp = ROOT / "projects.html"
page_src = pp.read_text(encoding="utf-8")
new_src, n = re.subn(r"(<!-- projects:start -->).*?(\n\s*<!-- projects:end -->)",
                     lambda m: m.group(1) + "\n" + generated + m.group(2), page_src, flags=re.S)
assert n == 1, "projects.html needs the <!-- projects:start --> / <!-- projects:end --> markers"
pp.write_text(new_src, encoding="utf-8", newline="\n")
print("wrote projects.html", len(PROJECTS), "projects in", len(CATEGORIES), "categories")

# home page: the project count
ip = ROOT / "index.html"
home = ip.read_text(encoding="utf-8")
total = len(PROJECTS)
home = re.sub(r'<b data-count="\d+">\d+</b><span>projects shipped', f'<b data-count="{total}">{total}</b><span>projects shipped', home)
home = re.sub(r"All \d+ projects", f"All {total} projects", home)
ip.write_text(home, encoding="utf-8", newline="\n")

for i, proj in enumerate(PROJECTS):
    nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    out = ROOT / "content" / "projects" / proj["slug"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(proj, nxt), encoding="utf-8", newline="\n")
    print("wrote", out.relative_to(ROOT))
