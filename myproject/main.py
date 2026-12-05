"""Lootbyte dashboard views for the existing myproject Django project."""

"""
LOOTBYTE — single-file Django dashboard prototype
=================================================
Run:
    pip install django
    python main.py migrate
    python main.py runserver 0.0.0.0:8000

This is a visual/interaction prototype. Sample projects, quests, bytes and ships
are demo data. Connect Django models and authentication before using real users.
"""

import os
import sys
from django.conf import settings

from django.http import HttpResponse, HttpResponseRedirect
from django.urls import path
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils.html import escape

# Replace these demo values with your authenticated user's database profile.
DEMO_USER = {"handle": "@Harman.D", "bytes": 0, "ships": 0, "avatar": "H"}
PROJECTS = [
    {"name": "HD-Tab", "description": "A smart desktop companion built with a Raspberry Pi.", "tag": "Hardware", "author": "@Harman.D", "bytes": 120, "emoji": "🖥️"},
    {"name": "Cut-Pad", "description": "A custom macro pad for faster video editing workflows.", "tag": "Electronics", "author": "@Harman.D", "bytes": 85, "emoji": "⌨️"},
    {"name": "VYRA", "description": "A compact smart speaker with a custom interface.", "tag": "Hardware", "author": "@Harman.D", "bytes": 60, "emoji": "🔊"},
    {"name": "Pixel Garden", "description": "A tiny creative coding experiment from the community.", "tag": "Software", "author": "@pixelbuilder", "bytes": 35, "emoji": "🌱"},
    {"name": "Study Buddy", "description": "A simple tool to make study sessions more focused.", "tag": "Software", "author": "@mira", "bytes": 25, "emoji": "📚"},
    {"name": "Mini Rover", "description": "A small robot exploring its first obstacle course.", "tag": "Robotics", "author": "@circuitkid", "bytes": 95, "emoji": "🤖"},
]
QUESTS = [
    {"title": "Ship your first project", "detail": "Publish a project to the Lootbyte community.", "reward": 50, "icon": "🚀", "progress": 0},
    {"title": "Write a dev log", "detail": "Share an update about what you're building.", "reward": 20, "icon": "📝", "progress": 0},
    {"title": "Explore the community", "detail": "Check out three projects made by other builders.", "reward": 15, "icon": "🔎", "progress": 1},
]

def page(request):
    active = request.GET.get("page", "home")
    if active not in {"home", "projects", "shop", "notifications", "admin"}:
        active = "home"

    # Small demo-only session interaction for the quest button.
    completed = request.session.get("completed_quests", [])
    user = dict(DEMO_USER)
    user["bytes"] += sum(QUESTS[i]["reward"] for i in completed if 0 <= i < len(QUESTS))

    project_cards = "".join(f"""
      <article class="project-card">
        <div class="project-art">{p['emoji']}</div>
        <div class="project-meta"><span class="tag">{escape(p['tag'])}</span><span class="byte-tag">✦ {p['bytes']} bytes</span></div>
        <h3>{escape(p['name'])}</h3>
        <p>{escape(p['description'])}</p>
        <div class="card-bottom"><span>{escape(p['author'])}</span><a href="?page=projects">View project ↗</a></div>
      </article>""" for p in PROJECTS[:4])

    quest_cards = ""
    for i, q in enumerate(QUESTS):
        done = i in completed
        quest_cards += f"""
        <div class="quest-card {'is-done' if done else ''}">
          <div class="quest-icon">{q['icon']}</div>
          <div class="quest-copy"><strong>{escape(q['title'])}</strong>
            <p>{escape(q['detail'])}</p>
            <span class="reward">✦ {q['reward']} bytes</span>
          </div>
          <form method="post" action="/quest/{i}/">
            <input type="hidden" name="csrfmiddlewaretoken" value="{escape(request.META.get('CSRF_COOKIE', ''))}">
            <button class="quest-action" {'disabled' if done else ''}>{'✓ Done' if done else 'Claim'}</button>
          </form>
        </div>"""

    nav_items = [
        ("home", "🚀", "Home"), ("projects", "🗂️", "Projects"),
        ("shop", "🛒", "Shop"), ("notifications", "🔔", "Notifications")
    ]
    nav_html = "".join(
        f'<a class="nav-link {"active" if active == key else ""}" href="/?page={key}"><span class="nav-icon">{icon}</span><span>{label}</span></a>'
        for key, icon, label in nav_items
    )

    if active == "home":
        main_content = f"""
          <section class="welcome-row">
            <div><div class="eyebrow">YOUR BUILDING SPACE</div><h1>Welcome back, builder<span class="sun-dot">.</span></h1>
              <p class="muted">A little progress every day adds up. What are you making?</p></div>
            <a class="primary-button" href="/?page=projects">Explore projects <span>↗</span></a>
          </section>
          <section class="stats-grid">
            <div class="stat-card"><span class="stat-icon">🪙</span><span class="stat-label">YOUR BALANCE</span><strong>{user['bytes']}</strong><small>bytes available</small></div>
            <div class="stat-card"><span class="stat-icon">🚢</span><span class="stat-label">PROJECT SHIPS</span><strong>{user['ships']}</strong><small>projects shipped</small></div>
            <div class="stat-card"><span class="stat-icon">⚡</span><span class="stat-label">BUILDING STREAK</span><strong>0 days</strong><small>Start a new streak today</small></div>
            <div class="stat-card"><span class="stat-icon">🧩</span><span class="stat-label">QUESTS DONE</span><strong>{len(completed)}/{len(QUESTS)}</strong><small>keep collecting bytes</small></div>
          </section>
          <section class="section-block">
            <div class="section-heading"><div><div class="eyebrow">FROM THE COMMUNITY</div><h2>Projects worth a look</h2></div><a href="/?page=projects" class="text-link">See all projects ↗</a></div>
            <div class="project-grid">{project_cards}</div>
          </section>
          <section class="section-block devlog-panel">
            <div class="devlog-sticker">📓<b>DEV LOG<br>STREAK</b></div>
            <div class="devlog-info"><div class="eyebrow">YOUR BUILDING HABIT</div><h2>0 days in a row!</h2><p class="muted">Post a dev log to start tracking your progress.</p>
              <div class="week"><span>M</span><span>T</span><span>W</span><span>T</span><span>F</span><span>S</span><span>S</span></div>
            </div>
            <a class="soft-button" href="/?page=projects">Write a dev log</a>
          </section>
        """
    elif active == "projects":
        cards = "".join(f"""<article class="project-card"><div class="project-art">{p['emoji']}</div><div class="project-meta"><span class="tag">{escape(p['tag'])}</span><span class="byte-tag">✦ {p['bytes']} bytes</span></div><h3>{escape(p['name'])}</h3><p>{escape(p['description'])}</p><div class="card-bottom"><span>{escape(p['author'])}</span><a href="#">View project ↗</a></div></article>""" for p in PROJECTS)
        main_content = f"""<section class="welcome-row"><div><div class="eyebrow">MADE BY THE COMMUNITY</div><h1>Project gallery<span class="sun-dot">.</span></h1><p class="muted">Discover experiments, works in progress and things people are proud to ship.</p></div><button class="primary-button" onclick="alert('Connect this button to your project submission form!')">＋ Submit a project</button></section><div class="filter-row"><button class="filter active">✨ Featured</button><button class="filter">Hardware</button><button class="filter">Software</button><button class="filter">Robotics</button></div><div class="project-grid all-projects">{cards}</div>"""
    elif active == "shop":
        main_content = """<section class="welcome-row"><div><div class="eyebrow">SPEND YOUR EARNED BYTES</div><h1>The Byte Shop<span class="sun-dot">.</span></h1><p class="muted">Your hard work deserves some loot. Browse rewards from the community.</p></div></section><div class="shop-grid"><article class="shop-card"><div class="shop-art">🎟️</div><span class="tag">DIGITAL REWARD</span><h3>20 Byte Coupon</h3><p>A little boost for your Lootbyte wallet.</p><strong>✦ 20 bytes</strong><button onclick="alert('Connect checkout and inventory to redeem this item.')">Redeem reward</button></article><article class="shop-card"><div class="shop-art">🏅</div><span class="tag">PROFILE ITEM</span><h3>Early Lootbyter</h3><p>Show the community you were here early.</p><strong>✦ 100 bytes</strong><button onclick="alert('Connect checkout and inventory to redeem this item.')">Redeem reward</button></article><article class="shop-card"><div class="shop-art">🎨</div><span class="tag">CUSTOMIZATION</span><h3>Golden Profile Theme</h3><p>Give your profile a little extra shine.</p><strong>✦ 150 bytes</strong><button onclick="alert('Connect checkout and inventory to redeem this item.')">Redeem reward</button></article></div>"""
    elif active == "notifications":
        main_content = """<section class="welcome-row"><div><div class="eyebrow">YOUR ACTIVITY</div><h1>Notifications<span class="sun-dot">.</span></h1><p class="muted">Updates, rewards and little reminders from Lootbyte.</p></div></section><div class="empty-state"><div>🔔</div><h2>You're all caught up!</h2><p>When something happens, you'll see it here.</p></div>"""
    else:
        main_content = """<section class="welcome-row"><div><div class="eyebrow">LOOTBYTE MANAGEMENT</div><h1>Admin panel<span class="sun-dot">.</span></h1><p class="muted">A private workspace for trusted reviewers and administrators.</p></div><span class="admin-pill">STAFF AREA</span></section><div class="admin-grid"><div class="admin-tile"><span>📥</span><h3>Pending reviews</h3><p>Projects waiting for approval.</p><strong>0 pending</strong></div><div class="admin-tile"><span>👥</span><h3>Members</h3><p>Review member accounts and access.</p><strong>Demo data</strong></div><div class="admin-tile"><span>🪙</span><h3>Byte transactions</h3><p>Review rewards and wallet activity.</p><strong>Demo data</strong></div></div><p class="admin-note">This is only a visual placeholder. Protect this route with Django permissions before connecting real moderation tools.</p>"""

    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Lootbyte — Build something awesome</title>
    <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;500;600;700;800;900;1000&display=swap" rel="stylesheet">
    <style>
    :root{{--ink:#30200d;--amber:#f6aa20;--amber-dark:#e8950d;--cream:#fff4d6;--panel:#fff9e9;--peach:#ffdda0;--muted:#907b59;--line:#f1dfb9}}
    *{{box-sizing:border-box}}body{{margin:0;background:#fff0b0;color:var(--ink);font-family:'Nunito',system-ui,sans-serif;min-height:100vh}}
    body:before{{content:"";position:fixed;inset:0;z-index:-1;background:radial-gradient(ellipse at 8% 0%,#fff9ca 0 17%,transparent 17.2%),radial-gradient(ellipse at 4% 66%,#ffe37b 0 17%,transparent 17.2%),linear-gradient(155deg,#fff4bd 0%,#ffed9b 55%,#f8b53a 100%)}}
    a{{color:inherit;text-decoration:none}}button{{font:inherit;cursor:pointer}}.app{{display:grid;grid-template-columns:250px minmax(0,1fr) 310px;gap:22px;max-width:1900px;margin:auto;padding:24px;min-height:100vh}}
    .sidebar{{display:flex;flex-direction:column;min-height:calc(100vh - 48px);padding:10px 0 0 4px;position:sticky;top:24px;align-self:start}}
    .brand{{display:flex;align-items:center;gap:9px;margin:10px 0 44px 3px;font-weight:1000;font-size:27px;letter-spacing:-1.8px;text-shadow:2px 3px 0 #f4ad1d,-1px -1px 0 #1c1308,1px 1px 0 #1c1308}}
    .brand-mark{{width:49px;height:49px;border:3px solid #2c1c09;background:#ffbd31;border-radius:15px 17px 17px 15px;display:grid;place-items:center;transform:rotate(-9deg);font-size:24px;box-shadow:3px 4px 0 #2b1d0c}}
    .nav{{display:flex;flex-direction:column;gap:17px}}.nav-link{{width:126px;min-height:94px;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:2px;border-radius:30px;font-weight:1000;font-size:17px;text-shadow:1px 2px 0 white,-1px -1px 0 white,1px -1px 0 white,-1px 1px 0 white;transition:.18s}}
    .nav-link:hover{{transform:translateY(-3px);background:#ffefbd}}.nav-link.active{{background:#30200d;color:#fff3cf;text-shadow:none}}.nav-icon{{font-size:39px;line-height:1.1;filter:drop-shadow(0 2px 0 #e59b16)}}
    .profile-chip{{margin-top:auto;display:flex;align-items:center;gap:10px;background:#fff8df;border:1px solid #f5df9d;border-radius:28px;padding:10px 12px;width:max-content;max-width:100%;box-shadow:0 5px 15px #b77b2520}}
    .avatar{{width:43px;height:43px;border:3px solid #30200d;border-radius:12px;background:#f9c14d;display:grid;place-items:center;font-weight:1000;font-size:20px}}
    .profile-name{{font-weight:1000;font-size:14px}}.profile-balance{{font-size:12px;font-weight:800;color:#76603c}}
    .main-panel,.right-panel{{background:rgba(255,249,231,.91);border:1px solid rgba(255,255,255,.75);border-radius:38px;padding:30px;min-width:0;box-shadow:0 12px 35px #d59a3510}}
    .main-panel{{min-height:calc(100vh - 48px)}}.right-panel{{padding:20px;display:flex;flex-direction:column;gap:18px;min-height:calc(100vh - 48px)}}
    .welcome-row{{display:flex;justify-content:space-between;align-items:center;gap:20px;margin:3px 0 26px}}.eyebrow{{font-size:10px;letter-spacing:1.7px;font-weight:1000;color:#b07b24}}h1{{font-size:clamp(27px,3vw,39px);line-height:1.1;letter-spacing:-1.4px;margin:5px 0 7px;font-weight:1000}}.sun-dot{{color:#f1a713}}.muted{{color:var(--muted);font-size:13px;font-weight:700;margin:0}}
    .primary-button,.soft-button{{border:0;border-radius:16px;padding:13px 17px;background:#f5aa1b;color:#291b09;font-weight:1000;white-space:nowrap;box-shadow:0 4px 0 #d58a0c;transition:.15s}}.primary-button:hover,.soft-button:hover{{transform:translateY(-2px);box-shadow:0 6px 0 #d58a0c}}.primary-button span{{margin-left:8px}}
    .stats-grid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:32px}}.stat-card{{background:#ffe0aa;border-radius:23px;padding:17px;min-height:135px;display:flex;flex-direction:column;align-items:flex-start}}.stat-icon{{font-size:24px;margin-bottom:7px}}.stat-label{{font-size:9px;font-weight:1000;letter-spacing:1px;color:#9b702f}}.stat-card strong{{font-size:27px;line-height:1.1;margin:4px 0}}.stat-card small{{font-size:11px;color:#8e7148;font-weight:800}}
    .section-block{{margin:25px 0}}.section-heading{{display:flex;justify-content:space-between;align-items:end;margin-bottom:15px}}h2{{font-size:23px;letter-spacing:-.6px;margin:3px 0 0;font-weight:1000}}.text-link{{font-size:12px;font-weight:1000;color:#a66e0d}}
    .project-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:13px}}.project-card{{background:#ffdfa9;border-radius:23px;padding:13px;min-width:0;transition:.18s}}.project-card:hover{{transform:translateY(-3px);box-shadow:0 9px 18px #c88d2720}}.project-art{{height:94px;border-radius:16px;background:linear-gradient(135deg,#ffecc6,#f7c96d);display:grid;place-items:center;font-size:42px;margin-bottom:11px}}.project-meta{{display:flex;justify-content:space-between;gap:8px;align-items:center}}.tag{{background:#fff4d7;color:#93651d;border-radius:20px;padding:4px 9px;font-size:9px;font-weight:1000}}.byte-tag{{font-size:10px;font-weight:1000;color:#9b6a12}}.project-card h3,.shop-card h3{{font-size:16px;margin:7px 0 3px;font-weight:1000}}.project-card p,.shop-card p{{font-size:11px;color:#856d4c;line-height:1.45;font-weight:700;margin:0 0 12px}}.card-bottom{{display:flex;justify-content:space-between;align-items:center;border-top:1px solid #edca8d;padding-top:9px;font-size:10px;font-weight:900}}.card-bottom a{{color:#9a650b}}
    .devlog-panel{{display:flex;align-items:center;gap:18px;background:#ffe0aa;border-radius:25px;padding:19px}}.devlog-sticker{{width:85px;height:85px;border-radius:22px;background:#f5b32b;display:grid;place-content:center;text-align:center;font-size:27px;transform:rotate(-5deg);box-shadow:3px 4px 0 #b77b20}}.devlog-sticker b{{font-size:11px;line-height:1.05}}.devlog-info{{flex:1}}.devlog-info h2{{font-size:23px}}.week{{display:flex;gap:8px;margin-top:12px}}.week span{{width:19px;height:19px;border-radius:50%;background:#fff2c8;font-size:8px;display:grid;place-items:center;color:#9b7c43;font-weight:900}}.soft-button{{font-size:11px;padding:10px 12px;background:#fff3d3;box-shadow:none}}
    .quest-header{{display:flex;align-items:center;justify-content:center;gap:13px;background:#f5aa19;border-radius:25px;padding:17px 10px;min-height:95px}}.quest-header .quest-emoji{{font-size:38px}}.quest-header h2{{font-size:29px;text-shadow:2px 3px 0 #fff,-2px -2px 0 #fff,2px -2px 0 #fff,-2px 2px 0 #fff;color:#2b1b08}}.right-panel>h3{{font-size:12px;letter-spacing:1.4px;color:#a8792d;margin:4px 4px 0}}.quest-list{{display:flex;flex-direction:column;gap:12px}}.quest-card{{background:#ffdfa9;border-radius:22px;padding:14px;display:grid;grid-template-columns:38px 1fr;gap:10px;align-items:start}}.quest-icon{{font-size:27px;background:#ffedc9;border-radius:13px;width:38px;height:38px;display:grid;place-items:center}}.quest-copy strong{{font-size:12px;font-weight:1000}}.quest-copy p{{font-size:10px;color:#8a714d;line-height:1.4;margin:3px 0 7px;font-weight:700}}.reward{{font-size:10px;font-weight:1000;color:#a66c09}}.quest-card form{{grid-column:2}}.quest-action{{border:0;background:#f4aa1b;border-radius:10px;padding:7px 12px;font-size:10px;font-weight:1000}}.quest-action:disabled{{background:#d7c49f;color:#77664b;cursor:default}}.is-done{{opacity:.75}}
    .side-bottom{{margin-top:auto;background:#fff1c9;border-radius:20px;padding:15px}}.side-bottom strong{{font-size:12px}}.side-bottom p{{font-size:10px;color:#92794e;font-weight:700;line-height:1.5}}.progress-track{{height:8px;background:#f1d9a4;border-radius:10px;overflow:hidden}}.progress-fill{{height:100%;background:#efaa1b;border-radius:10px;width:34%}}
    .filter-row{{display:flex;gap:8px;flex-wrap:wrap;margin:5px 0 20px}}.filter{{border:1px solid #f0d7a5;background:#fff4d9;border-radius:20px;padding:8px 13px;font-size:11px;font-weight:900;color:#81643a}}.filter.active{{background:#30200d;color:#fff0c9;border-color:#30200d}}.all-projects{{grid-template-columns:repeat(3,minmax(0,1fr))}}.shop-grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}}.shop-card{{background:#ffdfa9;border-radius:23px;padding:15px}}.shop-art{{height:130px;background:#ffedc9;border-radius:17px;display:grid;place-items:center;font-size:55px;margin-bottom:13px}}.shop-card>strong{{display:block;color:#9a650b;font-size:12px;margin:8px 0}}.shop-card button{{width:100%;border:0;background:#f3aa1b;border-radius:12px;padding:10px;font-size:11px;font-weight:1000}}.empty-state{{margin:60px auto;text-align:center;background:#ffdfa9;border-radius:25px;padding:50px 20px;max-width:480px}}.empty-state div{{font-size:45px}}.empty-state p{{font-size:13px;color:#92794e}}.admin-pill{{background:#30200d;color:#ffe8ad;padding:9px 13px;border-radius:20px;font-size:10px;font-weight:1000}}.admin-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:13px}}.admin-tile{{background:#ffdfa9;border-radius:22px;padding:20px}}.admin-tile>span{{font-size:28px}}.admin-tile h3{{font-size:15px;margin:10px 0 4px}}.admin-tile p,.admin-note{{font-size:11px;color:#8b714c;line-height:1.5;font-weight:700}}.admin-tile strong{{font-size:11px;color:#a16c0b}}.admin-note{{background:#fff0c9;padding:14px;border-radius:14px;margin-top:20px}}
    @media(max-width:1200px){{.app{{grid-template-columns:190px minmax(0,1fr)}}.right-panel{{grid-column:2;min-height:auto}}.quest-list{{display:grid;grid-template-columns:repeat(2,1fr)}}.side-bottom{{margin-top:0}}.sidebar{{grid-row:1 / span 2}}}}
    @media(max-width:760px){{.app{{display:flex;flex-direction:column;padding:12px;gap:12px}}.sidebar{{position:static;min-height:auto;padding:0}}.brand{{margin:4px 0 10px;font-size:23px}}.nav{{flex-direction:row;gap:5px;justify-content:space-between}}.nav-link{{width:25%;min-height:68px;border-radius:18px;font-size:11px}}.nav-icon{{font-size:25px}}.profile-chip{{display:none}}.main-panel,.right-panel{{padding:18px;border-radius:25px;min-height:auto}}.stats-grid{{grid-template-columns:repeat(2,1fr)}}.project-grid,.all-projects{{grid-template-columns:repeat(2,minmax(0,1fr))}}.right-panel{{order:3}}.quest-list{{grid-template-columns:1fr}}.shop-grid{{grid-template-columns:1fr 1fr}}.welcome-row{{align-items:flex-start;flex-direction:column}}.devlog-panel{{flex-wrap:wrap}}.devlog-info{{min-width:150px}}.admin-grid{{grid-template-columns:1fr}}}}
    @media(max-width:430px){{.project-grid,.all-projects,.shop-grid{{grid-template-columns:1fr}}.section-heading{{align-items:flex-start;gap:10px;flex-direction:column}}.devlog-sticker{{width:65px;height:65px}}.week{{gap:4px}}}}
    </style></head><body><div class="app">
      <aside class="sidebar"><a class="brand" href="/"><span class="brand-mark">₿</span><span>LOOTBYTE</span></a><nav class="nav">{nav_html}</nav>
      <a class="nav-link {'active' if active == 'admin' else ''}" style="margin-top:14px;min-height:65px;width:126px" href="/?page=admin"><span class="nav-icon" style="font-size:25px">🛡️</span><span>Admin</span></a>
      <div class="profile-chip"><div class="avatar">{user['avatar']}</div><div><div class="profile-name">{escape(user['handle'])}</div><div class="profile-balance">{user['bytes']} bytes&nbsp; | &nbsp;{user['ships']} ships</div></div></div></aside>
      <main class="main-panel">{main_content}</main>
      <aside class="right-panel"><div class="quest-header"><span class="quest-emoji">📜</span><h2>Quests</h2></div><h3>YOUR DAILY ADVENTURES</h3><div class="quest-list">{quest_cards}</div><div class="side-bottom"><strong>✨ Keep your momentum going</strong><p>Complete quests, share what you're building and earn bytes to spend in the shop.</p><div class="progress-track"><div class="progress-fill"></div></div></div></aside>
    </div></body></html>"""
    return HttpResponse(html)

@csrf_exempt  # Demo-only: replace with normal CSRF protection in the production app.
@require_POST
def claim_quest(request, quest_id):
    try:
        index = int(quest_id)
    except ValueError:
        return HttpResponse("Invalid quest", status=400)
    if 0 <= index < len(QUESTS):
        completed = request.session.get("completed_quests", [])
        if index not in completed:
            completed.append(index)
            request.session["completed_quests"] = completed
    return HttpResponseRedirect("/")

git c