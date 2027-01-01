#!/usr/bin/env python3
"""Shared Tokyo Marathon dashboard — one tab per runner, planned vs actual, Strava-synced.
Visual design adapted from Stevie's "Sub-3:15 Build" single-page layout."""
import os, sys, json, html, base64, re
from datetime import date, datetime

import pandas as pd
import streamlit as st

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "data")
STATIC = os.path.join(os.path.dirname(__file__), "static")
sys.path.insert(0, ROOT)

st.set_page_config(page_title="Tokyo 2027 · Team dashboard", page_icon="🏃",
                   layout="wide", initial_sidebar_state="expanded")

# Custom "Add to Home Screen" icon for iOS/Android. Streamlit's own frontend already ships a
# real apple-touch-icon link in the true document <head> (pointing at their logo), and
# st.markdown can only inject into the page body — iOS reads the head tag first, so the
# body-injected one loses. Fix: components.html runs unsandboxed (same-origin), so its script
# can reach window.parent.document.head directly, remove Streamlit's icon tags, and add ours.
def _icon_data_uri(filename):
    path = os.path.join(STATIC, filename)
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


_apple_icon = _icon_data_uri("apple-touch-icon.png")
_icon_192 = _icon_data_uri("icon-192.png")
if _apple_icon:
    import streamlit.components.v1 as components
    components.html(
        f"""<script>
        (function() {{
            var doc = window.parent.document;
            doc.querySelectorAll('link[rel="apple-touch-icon"], link[rel="apple-touch-icon-precomposed"], '
                + 'link[rel="icon"], link[rel="shortcut icon"]').forEach(function(el) {{ el.remove(); }});
            function addLink(rel, href, extra) {{
                var l = doc.createElement('link');
                l.rel = rel; l.href = href;
                if (extra) for (var k in extra) l.setAttribute(k, extra[k]);
                doc.head.appendChild(l);
            }}
            addLink('apple-touch-icon', {_apple_icon!r});
            addLink('icon', {_icon_192 or _apple_icon!r}, {{type: 'image/png', sizes: '192x192'}});
            function addMeta(name, content) {{
                var m = doc.createElement('meta');
                m.name = name; m.content = content;
                doc.head.appendChild(m);
            }}
            addMeta('apple-mobile-web-app-capable', 'yes');
            addMeta('apple-mobile-web-app-title', 'Tokyo 2027');
            addMeta('apple-mobile-web-app-status-bar-style', 'black-translucent');
            addMeta('theme-color', '#ce2e3b');
        }})();
        </script>""",
        height=0,
    )

# Auto-reload every 10 min. Streamlit doesn't re-run an idle tab's script just because new
# data landed on the server (the GitHub Actions sync writes fresh progress files in the
# background every few hours) — it only re-runs on interaction or a page reload. Without this,
# an open tab silently goes stale until someone clicks something.
st.components.v1.html(
    """<script>setInterval(function() { window.parent.location.reload(); }, 600000);</script>""",
    height=0,
)

# FILL THE SCREEN, 1 Jan 2027. This used to cap the page at 1180px and centre it, which
# made sense when everything was stacked in one column. It does not now: the reference is
# behind a left-hand menu, so a section gets the whole width to lay its cards out across,
# and the 33-week plan in particular is a table that was being squeezed into half of a
# 27-inch monitor. Streamlit renames/nests this container across versions, so every known
# selector is targeted, with !important.
st.markdown(
    """<style>
    .block-container, .stMainBlockContainer,
    div[data-testid="stAppViewContainer"] .main .block-container,
    div[data-testid="stMainBlockContainer"] {
        max-width: none !important;
        margin-left: 0 !important;
        margin-right: 0 !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
    }
    </style>""",
    unsafe_allow_html=True,
)

# ---- workout type -> chip class + label (mirrors Stevie's palette) ----
TYPE_LABEL = {"rest": "Rest", "recovery": "Recovery", "easy": "Easy", "long": "Long",
              "quality": "Quality", "race": "Race", "tt": "Time trial"}
TYPE_CLASS = {"rest": "t-rest", "recovery": "t-recovery", "easy": "t-easy", "long": "t-long",
              "quality": "t-quality", "race": "t-race", "tt": "t-quality"}
# progress status -> dot colour (Substituted = same as Done: a logged cross-training
# session, e.g. football, that satisfied the day counts as full consistency, not a lesser
# outcome — see sync/match.py)
STATUS_COLOR = {"Done": "var(--good)", "Substituted": "var(--pA)", "Replaced": "var(--pD)",
                 "Partial": "var(--warn)", "Missed": "var(--bad)"}
# Strava's activity type is "Soccer" (API-level, used for matching in sync/strava.py) —
# never shown to the user as that. Display label + emoji for cross-training substitutions.
CROSS_LABEL = {"Soccer": "Football", "WeightTraining": "Weight training", "Workout": "Workout",
               "Hike": "Hike", "Walk": "Walk", "Ride": "Cycling", "Swim": "Swim",
               "MartialArts": "Martial arts"}
CROSS_EMOJI = {"Soccer": "⚽", "WeightTraining": "🏋️", "Workout": "💪", "Hike": "🥾",
               "Walk": "🚶", "Ride": "🚴", "Swim": "🏊", "MartialArts": "🥋"}

STYLE = """<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&display=swap');
/* Restyled 1 Jan 2027 to match the reel he sent: near-black navy ground, large soft
   electric-blue glows, translucent hairline-bordered cards, and high-contrast serif
   italic headings against a plain sans body. Dark only - see .streamlit/config.toml. */
.sv{--paper:#05070f;--surface:rgba(14,22,43,.72);--surface-2:rgba(10,17,36,.82);--ink:#e4ebf8;
  --muted:#8a9ab8;--faint:#5d6a86;--line:rgba(96,140,220,.18);--line-strong:rgba(96,140,220,.34);
  --accent:#3b82f6;--accent-ink:#7cb0ff;--accent-soft:rgba(59,130,246,.14);--bad:#f2545b;
  --pA:#6aa6e8;--pB:#34d3a6;--pC:#e0a848;--pD:#a98bf0;--good:#34d3a6;--warn:#e0a848;--radius:16px;
  --font-serif:"Instrument Serif",Iowan Old Style,Georgia,serif;
  --font-mono:"Cascadia Code",ui-monospace,"SF Mono","Segoe UI Mono",Menlo,Consolas,monospace;}
/* the glow. fixed, behind everything, never scrolls - it is a light source, not a texture */
.stApp::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;
  background:
    radial-gradient(1100px 680px at 18% -8%, rgba(37,99,235,.40), transparent 62%),
    radial-gradient(900px 560px at 88% 6%, rgba(59,130,246,.26), transparent 60%),
    radial-gradient(760px 520px at 62% 102%, rgba(120,60,180,.16), transparent 64%);}
.stApp{background:var(--paper);}
.sv{position:relative;z-index:1;}
/* Streamlit's own chrome - the page title, the expander, the refresh button - is not
   inside .sv, so it keeps its default look unless it is styled here too. Without this the
   page reads as two designs stacked: a serif dashboard under a stock Streamlit heading. */
.stApp h1{font-family:"Instrument Serif",Iowan Old Style,Georgia,serif!important;
  font-style:italic!important;font-weight:400!important;letter-spacing:0!important;
  font-size:42px!important;color:#f2f6ff!important;}
.stApp [data-testid="stExpander"] details{background:rgba(14,22,43,.72);
  border:1px solid rgba(96,140,220,.18);border-radius:16px;
  backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  box-shadow:0 16px 40px -22px rgba(0,0,0,.9);}
.stApp [data-testid="stExpander"] summary:hover{color:#7cb0ff;}
.stApp .stButton>button{background:rgba(59,130,246,.14);color:#cfe1ff;
  border:1px solid rgba(96,140,220,.34);border-radius:12px;font-weight:600;
  transition:background .15s ease,border-color .15s ease;}
.stApp .stButton>button:hover{background:rgba(59,130,246,.26);border-color:#3b82f6;color:#fff;}
.stApp [data-baseweb="tab-list"]{gap:2px;}
.stApp [data-baseweb="tab-highlight"]{background:#3b82f6;}
/* ---- SCROLLABLE PANEL CARDS, 1 Jan 2027 ----------------------------------
   Everything that used to hide behind thirteen tabs is now on one page as a
   card, and each card scrolls inside itself so the page stays one screen tall
   instead of a kilometre of stacked reference. The header never scrolls - it is
   the handle you find the card by when six of them are open at once. */
.sv .pcard{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);margin-bottom:16px;
  box-shadow:0 1px 0 rgba(255,255,255,.05) inset, 0 16px 40px -22px rgba(0,0,0,.9);
  display:flex;flex-direction:column;overflow:hidden;}
.sv .pcard>.ph{padding:15px 20px 12px;border-bottom:1px solid var(--line);flex:0 0 auto;
  background:linear-gradient(180deg,rgba(59,130,246,.07),transparent);}
.sv .pcard>.ph h3{margin:0 0 1px;}
.sv .pcard>.ph .sub{font-size:13px;margin:0;color:var(--muted);}
.sv .pcard>.pb{padding:16px 20px 18px;overflow-y:auto;overscroll-behavior:auto;flex:1 1 auto;}
.sv .pcard>.pb>.sec:first-child{padding-top:0;border-top:0;margin-top:0;}
/* the scrollbar is part of the design here, not an afterthought - six of these are
   visible at once and a default grey bar would be the loudest thing on the page */
.sv .pb{scrollbar-width:thin;scrollbar-color:rgba(96,140,220,.38) transparent;}
.sv .pb::-webkit-scrollbar{width:10px;}
.sv .pb::-webkit-scrollbar-track{background:transparent;}
.sv .pb::-webkit-scrollbar-thumb{background:rgba(96,140,220,.32);border-radius:10px;
  border:3px solid transparent;background-clip:content-box;}
.sv .pcard:hover .pb::-webkit-scrollbar-thumb{background:rgba(124,176,255,.58);background-clip:content-box;}
.sv .pcard.tall>.pb{max-height:calc(100vh - 168px);min-height:420px;}
/* a nested scroll box is miserable on a phone: below the breakpoint the columns
   stack and every panel reverts to flowing at its natural height */
@media (max-width:1100px){
  .sv .pcard>.pb{max-height:none!important;min-height:0;}
}
/* A panel is half the page wide, so the inner grids have to respond to the CARD,
   not the viewport: the 820px media query never fires in a 460px column and the
   columns end up three words wide. auto-fit against a real minimum does it on
   container width instead, which is what was actually meant all along. */
.sv .pcard .grid2,.sv .pcard .grid3{grid-template-columns:repeat(auto-fit,minmax(215px,1fr));}
.sv .pcard .facts{grid-template-columns:repeat(auto-fit,minmax(118px,1fr));}
/* Filling the screen costs something: a paragraph set across 1500px is unreadable
   however good the type is. Running prose keeps a sane measure; tables, grids and
   the day rows still take the full width, because width is what they wanted. */
.sv p.sub{max-width:96ch;}
.sv .pcard p.sub{max-width:none;}
.sv .pcard table.data{font-size:13px;}
.sv .pcard table.data th,.sv .pcard table.data td{padding:6px 6px;}
.sv .pcard table.data td:first-child{min-width:74px;}
.sv .pcard .gate{grid-template-columns:54px 1fr;row-gap:5px;align-items:start;}
.sv .pcard .gate .target{grid-column:2;text-align:left;}
.sv .pcard .gate .id{padding-top:1px;}
.sv{color:var(--ink);font-size:15px;line-height:1.5;}
.sv .mono{font-family:var(--font-mono);font-variant-numeric:tabular-nums;}
.sv .eyebrow{font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;font-weight:600;color:var(--accent-ink);}
/* the signature of the reference: a high-contrast serif ITALIC heading over sans body */
.sv h2{font-family:var(--font-serif);font-style:italic;font-size:30px;font-weight:400;
  letter-spacing:0;margin:0;color:#f2f6ff;text-wrap:balance;}
.sv h3{font-family:var(--font-serif);font-style:italic;font-size:21px;font-weight:400;
  margin:0 0 12px;color:#eaf1ff;letter-spacing:0;}
.sv .sub{color:var(--muted);font-size:14.5px;margin:2px 0 0;}
.sv .facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:1px;
  background:var(--line);border:1px solid var(--line);border-radius:var(--radius);
  overflow:hidden;margin:16px 0 4px;box-shadow:0 16px 40px -24px rgba(0,0,0,.9);}
.sv .fact{background:var(--surface);padding:15px 17px;backdrop-filter:blur(14px);}
.sv .fact .k{font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--faint);}
.sv .fact .v{font-size:27px;font-weight:300;margin-top:4px;letter-spacing:-.02em;color:#f2f6ff;
  font-variant-numeric:tabular-nums;}
.sv .fact .v small{font-size:12px;font-weight:400;color:var(--muted);margin-left:2px;}
.sv .sec{padding:22px 0 6px;border-top:1px solid var(--line);margin-top:18px;}
.sv .sec-head{display:flex;align-items:baseline;gap:12px;margin-bottom:16px;flex-wrap:wrap;}
.sv .grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px;}
.sv .grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;}
@media (max-width:820px){.sv .grid2,.sv .grid3{grid-template-columns:1fr;}}
.sv .card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  padding:18px 20px;backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  box-shadow:0 1px 0 rgba(255,255,255,.05) inset, 0 16px 40px -22px rgba(0,0,0,.9);}
.sv .card p{margin:0;font-size:14px;}
.sv table.data{width:100%;border-collapse:collapse;}
.sv table.data th,.sv table.data td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);}
.sv table.data th{font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--faint);font-weight:600;}
.sv table.data td.num{text-align:right;font-family:var(--font-mono);font-weight:600;font-variant-numeric:tabular-nums;}
.sv .zone-dot{display:inline-block;width:8px;height:8px;border-radius:2px;margin-right:8px;vertical-align:middle;}
.sv ul.tight{margin:0;padding-left:18px;}
.sv ul.tight li{margin:5px 0;font-size:14px;}
.sv .tmpl .row{display:grid;grid-template-columns:46px 1fr;gap:12px;padding:7px 0;border-bottom:1px solid var(--line);}
.sv .tmpl .row:last-child{border-bottom:0;}
.sv .tmpl .d{font-family:var(--font-mono);font-weight:700;color:var(--muted);font-size:13px;}
.sv .tmpl .s{font-size:13.5px;}
.sv .gates{display:flex;flex-direction:column;gap:9px;}
.sv .gate{display:grid;grid-template-columns:64px 1fr auto;gap:12px;align-items:center;padding:11px 14px;
  border:1px solid var(--line);border-radius:11px;background:var(--surface);}
.sv .gate.decisive{border-color:var(--accent);background:var(--accent-soft);}
.sv .gate .id{font-family:var(--font-mono);font-weight:700;font-size:15px;}
.sv .gate .id small{display:block;font-size:10px;color:var(--faint);font-weight:500;}
.sv .gate .what{font-weight:650;font-size:14px;}
.sv .gate .blurb{color:var(--muted);font-size:12.5px;}
.sv .gate .target{text-align:right;font-family:var(--font-mono);font-weight:700;font-size:14px;color:var(--accent-ink);}
.sv .badge-dec{display:inline-block;font-size:10px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;
  color:var(--accent-ink);border:1px solid var(--accent);border-radius:20px;padding:1px 8px;margin-left:6px;}
.sv .legend{display:flex;flex-wrap:wrap;gap:8px 14px;margin:12px 0;}
.sv .legend span{font-size:12px;color:var(--muted);display:inline-flex;align-items:center;gap:6px;}
.sv .chip{display:inline-block;font-size:11px;font-weight:650;padding:1px 7px;border-radius:5px;white-space:nowrap;}
.sv .phase-group{margin-top:22px;}
.sv .phase-bar{display:flex;align-items:center;gap:12px;margin-bottom:10px;}
.sv .phase-tag{font-family:var(--font-mono);font-weight:700;font-size:12px;color:#fff;padding:3px 9px;border-radius:6px;}
.sv .phase-bar h3{font-size:16px;font-weight:750;margin:0;}
.sv .phase-bar .rng{color:var(--faint);font-size:12.5px;font-family:var(--font-mono);}
.sv details.week{border:1px solid var(--line);border-radius:11px;background:var(--surface);margin-bottom:8px;overflow:hidden;}
.sv details.week[open]{border-color:var(--line-strong);}
.sv details.current-week{border-color:var(--good);border-width:2px;
  background:color-mix(in srgb,var(--good) 10%,var(--surface));
  box-shadow:0 0 0 3px color-mix(in srgb,var(--good) 15%,transparent);}
.sv .now-chip{display:inline-block;font-size:10px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;
  color:#fff;background:linear-gradient(135deg,var(--good),color-mix(in srgb,var(--good) 70%,black));
  border-radius:20px;padding:2px 9px;margin-left:2px;
  animation:popIn .4s ease both;}
.sv details.week>summary{list-style:none;cursor:pointer;padding:12px 16px;display:grid;
  grid-template-columns:42px 92px 1fr auto;gap:14px;align-items:center;}
.sv details.week>summary::-webkit-details-marker{display:none;}
.sv details.week>summary:hover{background:var(--surface-2);}
.sv summary .wk{font-family:var(--font-mono);font-weight:700;font-size:15px;}
.sv summary .wk small{display:block;font-size:10px;color:var(--faint);font-weight:500;}
.sv summary .dt{font-family:var(--font-mono);font-size:12px;color:var(--muted);}
.sv summary .keys{font-size:13.5px;}
.sv summary .keys .mut{color:var(--muted);}
.sv summary .vol{text-align:right;font-family:var(--font-mono);}
.sv summary .vol .n{font-weight:700;font-size:15px;}
.sv summary .vol .n b{color:var(--accent-ink);}
.sv summary .vol small{display:block;font-size:10.5px;color:var(--faint);}
/* Keep the week's dates on mobile — they're how you find the week you're after. The
   column is narrowed and the gap tightened rather than dropped, so "12 Oct / 18 Oct"
   still stacks on two lines without squeezing the session text. */
@media (max-width:820px){.sv details.week>summary{grid-template-columns:34px 54px 1fr auto;gap:9px;padding:12px 12px;}
  .sv summary .dt{display:block;font-size:10.5px;line-height:1.3;}
  .sv summary .wk{font-size:14px;}.sv summary .keys{font-size:12.5px;}}
.sv .down-chip{color:var(--warn);border:1px solid var(--warn);border-radius:20px;font-size:10px;padding:0 7px;
  text-transform:uppercase;letter-spacing:.05em;}
.sv .gate-chip{color:var(--accent-ink);border:1px solid var(--accent);border-radius:20px;font-size:10px;font-weight:700;padding:0 7px;}
.sv .days{border-top:1px solid var(--line);padding:4px 16px 12px;}
.sv .day{display:grid;grid-template-columns:44px 80px 50px 1fr auto;gap:12px;align-items:center;padding:8px 0;
  border-bottom:1px solid var(--line);}
.sv .day:last-child{border-bottom:0;}
.sv .day .dow{font-family:var(--font-mono);font-size:12px;color:var(--muted);font-weight:600;}
.sv .day .dist{font-family:var(--font-mono);font-weight:700;font-size:13.5px;text-align:right;}
.sv .day .dist.rest{color:var(--faint);font-weight:500;}
.sv .day .desc{font-size:13.5px;}
/* Trip-booking reminders. Deliberately below the session text and visually quieter than
   it: these are errands with deadlines, not training, and the run stays the headline. */
.rem-wrap{margin-top:6px;display:flex;flex-direction:column;gap:4px;}
.rem{font-size:12.5px;line-height:1.45;padding:6px 9px;border-radius:6px;
     background:rgba(234,179,8,.10);border-left:3px solid #eab308;color:inherit;opacity:.92;}
.ce-sub + .rem-wrap{margin-top:9px;}
.sv .day .tags{display:flex;gap:6px;justify-content:flex-end;flex-wrap:wrap;align-items:center;}
.sv .tag{font-size:10.5px;font-weight:600;padding:1px 6px;border-radius:5px;white-space:nowrap;
  border:1px solid var(--line-strong);color:var(--muted);}
.sv .tag.str{color:var(--pA);border-color:color-mix(in srgb,var(--pA) 45%,var(--line));}
.sv .tag.mp{color:var(--pB);border-color:color-mix(in srgb,var(--pB) 45%,var(--line));}
.sv .tag.act{color:var(--good);border-color:color-mix(in srgb,var(--good) 50%,var(--line));}
.sv .tag.shoe{color:var(--mut);border-color:var(--line);opacity:.85;}
.sv .tag.shoe.race{color:var(--accent-ink);border-color:var(--accent);opacity:1;font-weight:700;}
.sv .tag.sub{color:var(--pA);border-color:color-mix(in srgb,var(--pA) 50%,var(--line));}
.sv .tag.rep{color:var(--pD);border-color:color-mix(in srgb,var(--pD) 50%,var(--line));}
.sv .tag.nosub{color:var(--muted);border-color:var(--line-strong);border-style:dashed;}
.sv .sdot{width:9px;height:9px;border-radius:50%;flex:0 0 auto;}
@media (max-width:820px){.sv .day{grid-template-columns:40px 46px 1fr;}.sv .day .type-chip,.sv .day .tags{display:none;}}
.sv .t-rest{background:transparent;color:var(--faint);border:1px dashed var(--line-strong);}
.sv .t-recovery{background:color-mix(in srgb,var(--pA) 14%,transparent);color:var(--pA);}
.sv .t-easy{background:var(--surface-2);color:var(--muted);border:1px solid var(--line);}
.sv .t-long{background:var(--accent-soft);color:var(--accent-ink);}
.sv .t-quality{background:color-mix(in srgb,var(--pC) 16%,transparent);color:var(--pC);}
.sv .t-race{background:var(--accent);color:#fff;}
.sv .wsum{display:flex;gap:16px;flex-wrap:wrap;padding:10px 16px 2px;font-size:12.5px;color:var(--muted);}
.sv .wsum b{color:var(--ink);font-family:var(--font-mono);}
.sv .wsum .flag{font-weight:600;}
.sv .banner{padding:.7rem 1rem;border-radius:12px;background:var(--accent-soft);
  border-left:4px solid var(--accent);font-size:13.5px;margin:4px 0 14px;}
.sv .t-tbd{background:color-mix(in srgb,var(--pD) 16%,transparent);color:var(--pD);}
.sv .trip-day{display:grid;grid-template-columns:44px 78px 108px 1fr;gap:12px;padding:9px 0;
  border-bottom:1px solid var(--line);align-items:baseline;}
.sv .trip-day:last-child{border-bottom:0;}
.sv .trip-day .dow{font-family:var(--font-mono);font-size:12px;color:var(--muted);font-weight:600;}
.sv .trip-day .dt{font-family:var(--font-mono);font-size:12px;color:var(--muted);}
.sv .trip-day .ttl{font-size:13.5px;}
.sv .trip-day .ttl b{font-weight:650;}
.sv .trip-day .ttl .dtl{display:block;color:var(--muted);font-size:12.5px;margin-top:2px;}
@media (max-width:820px){.sv .trip-day{grid-template-columns:38px 1fr;}.sv .trip-day .dt,.sv .trip-day .chip{display:none;}}

/* ---- Gantt chart ---- */
.sv .gantt-wrap{overflow-x:auto;padding-bottom:10px;}
.sv table.gantt{border-collapse:collapse;table-layout:fixed;}
.sv table.gantt td{padding:0;}
.sv .g-corner{position:sticky;left:0;background:var(--paper);z-index:2;}
.sv .g-head{height:32px;font-size:8.5px;color:var(--faint);text-align:center;font-family:var(--font-mono);
  line-height:1.3;border-bottom:1px solid var(--line);}
.sv .g-head-race{color:var(--accent-ink);font-weight:800;}
.sv .g-head-today{background:var(--accent-soft);}
.sv .g-leglabel{font-size:11px;font-weight:650;white-space:nowrap;padding-right:8px !important;
  position:sticky;left:0;background:var(--paper);z-index:1;overflow:hidden;text-overflow:ellipsis;}
.sv .g-bar{height:22px;border-radius:5px;font-size:9px;font-weight:700;color:#fff;text-align:center;
  overflow:hidden;white-space:nowrap;}
.sv .g-bar-race{outline:2px solid var(--ink);outline-offset:-2px;}

/* ---- glam: progress rings, tier/streak badges, celebratory pills ---- */
.sv{--glam-grad:linear-gradient(135deg,var(--accent),#ff9a56);
    --glam-gold:linear-gradient(135deg,#ffe29a,#ffb347);
    --glam-glow:0 0 22px rgba(255,140,66,.4);}
.sv .glam-row{display:flex;gap:14px;flex-wrap:wrap;align-items:stretch;margin:12px 0 4px;}
.sv .ring-card{flex:1 1 180px;display:flex;align-items:center;gap:14px;padding:14px 18px;
  background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);}
.sv .ring{--pct:0;--ring-color:var(--accent);width:76px;height:76px;border-radius:50%;flex:0 0 auto;
  display:grid;place-items:center;position:relative;
  background:conic-gradient(var(--ring-color) calc(var(--pct)*1%), var(--line) 0);
  animation:ringFade .7s ease both;}
.sv .ring::before{content:"";position:absolute;inset:7px;border-radius:50%;background:var(--surface);}
.sv .ring-val{position:relative;z-index:1;font-family:var(--font-mono);font-weight:800;font-size:16px;line-height:1;}
.sv .ring-txt{display:flex;flex-direction:column;gap:2px;}
.sv .ring-title{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);font-weight:700;}
.sv .ring-cap{font-size:12.5px;color:var(--muted);}
.sv .tier-badge{display:inline-block;margin-top:2px;padding:2px 11px;border-radius:999px;font-size:10.5px;
  font-weight:800;letter-spacing:.05em;text-transform:uppercase;color:#fff;background:var(--glam-grad);
  box-shadow:0 2px 10px rgba(255,140,66,.35);width:fit-content;}
.sv .streak-card{flex:1 1 180px;display:flex;align-items:center;gap:12px;padding:14px 18px;
  background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);}
.sv .streak-badge{display:inline-flex;align-items:center;gap:6px;padding:6px 16px;border-radius:999px;
  font-weight:800;font-size:15px;background:var(--glam-gold);color:#3d2a00;box-shadow:0 2px 14px rgba(255,179,71,.45);
  animation:ringFade .7s ease both;}
.sv .streak-sub{font-size:12.5px;color:var(--muted);}
.sv .race-progress{flex:1 1 260px;display:flex;flex-direction:column;justify-content:center;gap:8px;
  padding:14px 18px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);}
.sv .race-progress .rp-head{display:flex;justify-content:space-between;align-items:baseline;gap:10px;
  font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);font-weight:700;}
.sv .race-progress .rp-head b{color:var(--ink);font-family:var(--font-mono);font-size:12.5px;
  text-transform:none;letter-spacing:0;font-weight:700;}
.sv .bstrip{display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:10px;
  margin:14px 0 4px;}
.sv .bs{padding:9px 11px 10px;border:1px solid var(--line);border-radius:11px;background:var(--card);}
.sv .bs.now{border-color:var(--accent);box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 16%,transparent);}
.sv .bs.future{opacity:.45;}
.sv .bs-n{font-size:.72rem;font-weight:700;letter-spacing:.03em;text-transform:uppercase;
  color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.sv .bs-p{font-size:1.32rem;font-weight:800;line-height:1.15;font-variant-numeric:tabular-nums;}
.sv .bs-bar{height:5px;border-radius:999px;background:var(--line);overflow:hidden;margin:5px 0 5px;}
.sv .bs-bar i{display:block;height:100%;border-radius:999px;background:var(--glam-grad);
  animation:ringFade .7s ease both;}
.sv .bs-s{font-size:.68rem;color:var(--muted);font-variant-numeric:tabular-nums;}
.sv .bs.good .bs-p{color:var(--good);} .sv .bs.good .bs-bar i{background:var(--good);}
.sv .bs.ok   .bs-p{color:var(--warn);} .sv .bs.ok   .bs-bar i{background:var(--warn);}
.sv .bs.bad  .bs-p{color:var(--bad);}  .sv .bs.bad  .bs-bar i{background:var(--bad);}
.sv .blocks{display:flex;flex-direction:column;gap:14px;}
.sv .blk{padding:12px 14px;border:1px solid var(--line);border-radius:12px;background:var(--card);}
.sv .blk.now{border-color:var(--accent);box-shadow:0 0 0 2px color-mix(in srgb,var(--accent) 18%,transparent);}
.sv .blk.future{opacity:.5;}
.sv .blk-top{display:flex;align-items:baseline;gap:9px;margin-bottom:8px;}
.sv .blk-top b{font-size:.95rem;}
.sv .blk-pct{margin-left:auto;font-weight:700;font-variant-numeric:tabular-nums;}
.sv .blk-bar{height:8px;border-radius:999px;background:var(--line);overflow:hidden;}
.sv .blk-bar i{display:block;height:100%;border-radius:999px;background:var(--glam-grad);
  animation:ringFade .7s ease both;}
.sv .blk.good .blk-pct{color:var(--good);} .sv .blk.good .blk-bar i{background:var(--good);}
.sv .blk.ok   .blk-pct{color:var(--warn);} .sv .blk.ok   .blk-bar i{background:var(--warn);}
.sv .blk.bad  .blk-pct{color:var(--bad);}  .sv .blk.bad  .blk-bar i{background:var(--bad);}
.sv .blk-sub{font-size:.8rem;margin-top:7px;}
.sv .race-track{position:relative;height:14px;border-radius:999px;background:var(--line);overflow:hidden;}
.sv .race-fill{height:100%;border-radius:999px;background:var(--glam-grad);animation:ringFade .7s ease both;}
@keyframes ringFade{from{opacity:0;transform:scale(.85);}to{opacity:1;transform:scale(1);}}
@keyframes popIn{from{transform:scale(.7);opacity:0;}to{transform:scale(1);opacity:1;}}
@keyframes glowPulse{0%,100%{box-shadow:0 0 0 rgba(47,143,126,0);}50%{box-shadow:0 0 12px rgba(47,143,126,.45);}}
.sv .tag.act{background:linear-gradient(135deg,color-mix(in srgb,var(--good) 80%,white 20%),var(--good));
  color:#fff;border:none;animation:popIn .35s ease both, glowPulse 2.6s ease-in-out infinite;}
.sv .tag.sub{background:linear-gradient(135deg,color-mix(in srgb,var(--pA) 80%,white 20%),var(--pA));
  color:#fff;border:none;animation:popIn .35s ease both;}
.sv .tag.rep{background:linear-gradient(135deg,color-mix(in srgb,var(--pD) 80%,white 20%),var(--pD));
  color:#fff;border:none;animation:popIn .35s ease both;}
.sv .crushed-chip{display:inline-flex;align-items:center;gap:4px;padding:2px 10px;border-radius:999px;
  font-size:10px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;color:#3d2a00;
  background:var(--glam-gold);box-shadow:0 2px 10px rgba(255,179,71,.45);animation:popIn .4s ease both;}
@media (max-width:820px){.sv .glam-row{flex-direction:column;}}
.sv .celebrate{display:flex;align-items:center;gap:14px;padding:14px 20px;border-radius:var(--radius);
  background:linear-gradient(135deg,var(--accent),#ff9a56);color:#fff;margin:4px 0 14px;
  box-shadow:var(--glam-glow);animation:celebrateIn .5s cubic-bezier(.22,1,.36,1) both;}
.sv .celebrate .ce-emoji{font-size:30px;line-height:1;animation:bounce 1.6s ease-in-out infinite;}
.sv .celebrate .ce-title{font-weight:800;font-size:16px;}
.sv .celebrate .ce-sub{font-size:13px;opacity:.9;margin-top:2px;}
@keyframes celebrateIn{from{opacity:0;transform:translateY(-8px) scale(.97);}to{opacity:1;transform:translateY(0) scale(1);}}
@keyframes bounce{0%,100%{transform:translateY(0);}50%{transform:translateY(-4px);}}
.sv .celebrate.todo{background:linear-gradient(135deg,var(--pA),var(--pB));}
.sv .celebrate.sub{background:linear-gradient(135deg,var(--pA),color-mix(in srgb,var(--pA) 60%,black));}

/* ---- analytics ---- */
.sv .stat-row{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:1px;
  background:var(--line);border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;margin-bottom:16px;}
.sv .stat{background:var(--surface);padding:13px 16px;}
.sv .stat .k{font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--faint);}
.sv .stat .v{font-size:19px;font-weight:700;margin-top:3px;font-family:var(--font-mono);}
.sv .predict-card{display:flex;align-items:center;gap:20px;padding:20px 22px;background:var(--surface);
  border:1px solid var(--line);border-radius:var(--radius);flex-wrap:wrap;}
.sv .predict-time{font-family:var(--font-mono);font-weight:800;font-size:34px;color:var(--accent-ink);line-height:1;}
.sv .predict-meta{color:var(--muted);font-size:12.5px;}
.sv .acwr-band{position:relative;height:10px;border-radius:999px;background:linear-gradient(90deg,
  var(--pC) 0%, var(--good) 32%, var(--good) 56%, var(--pC) 78%, var(--accent) 100%);margin:10px 0 4px;}
.sv .acwr-marker{position:absolute;top:-4px;width:3px;height:18px;background:var(--ink);border-radius:2px;
  transform:translateX(-50%);}
.sv .heatmap-wrap{overflow-x:auto;padding-bottom:8px;}
.sv .heatmap{display:grid;grid-auto-flow:column;grid-template-rows:repeat(7,13px);gap:3px;width:max-content;}
.sv .hc{width:13px;height:13px;border-radius:3px;background:var(--line);}
.sv .heatmap-legend{display:flex;align-items:center;gap:5px;margin-top:8px;font-size:11px;color:var(--muted);}
.sv .heatmap-legend .hc{width:11px;height:11px;}
.sv .matrix-wrap{overflow-x:auto;padding-bottom:8px;}
.sv table.matrix{border-collapse:collapse;}
.sv table.matrix td{padding:1px;}
.sv .mx-lbl{font-size:10px;color:var(--muted);font-family:var(--font-mono);padding-right:8px !important;
  white-space:nowrap;position:sticky;left:0;background:var(--paper);}
.sv .mx-wk{font-size:8.5px;color:var(--faint);text-align:center;font-family:var(--font-mono);}
.sv .mx-cell{width:12px;height:12px;border-radius:2px;}
.sv .dp-row{display:flex;gap:6px;}
.sv .dp-cell{flex:1;padding:12px 4px;border-radius:10px;text-align:center;font-size:11px;font-weight:700;
  color:var(--ink);display:flex;flex-direction:column;gap:4px;}
.sv .dp-cell b{font-family:var(--font-mono);font-weight:800;font-size:12.5px;}
.sv .dp-cell.empty{background:var(--line);color:var(--faint);}
@media (max-width:820px){.sv .stat-row{grid-template-columns:repeat(2,1fr);}}
/* ---- TODAY home view. Mobile-first: this is what opening the app lands on, so it is
   sized for a thumb and a phone screen rather than for a desktop reading session. ---- */
.sv .today{background:var(--surface);border:1px solid var(--line-strong);border-radius:var(--radius);
  padding:16px 18px 18px;margin:4px 0 14px;position:relative;overflow:hidden;}
.sv .today::before{content:"";position:absolute;inset:0 auto 0 0;width:4px;background:var(--accent);}
.sv .today .when{display:flex;align-items:baseline;gap:9px;flex-wrap:wrap;margin-bottom:9px;}
.sv .today .dayname{font-size:21px;font-weight:800;letter-spacing:-.015em;}
.sv .today .meta{font-size:12px;color:var(--faint);font-family:var(--font-mono);}
.sv .today .headline{font-size:16.5px;font-weight:650;line-height:1.42;margin:0 0 4px;}
.sv .today .km{font-family:var(--font-mono);font-weight:800;font-size:15px;color:var(--accent-ink);}
.sv .today .done{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;font-weight:700;
  color:var(--good);margin-top:8px;}
/* The two primary tap targets. Anything that is not today's run or today's gym is
   deliberately smaller and further down the page. */
.sv .tiles{display:grid;grid-template-columns:1fr 1fr;gap:11px;margin:0 0 6px;}
@media (max-width:460px){.sv .tiles{grid-template-columns:1fr;}}
.sv .tile{border:1px solid var(--line);border-radius:var(--radius);background:var(--surface);
  padding:15px 16px 14px;min-height:112px;display:flex;flex-direction:column;gap:5px;}
.sv .tile.run{border-color:color-mix(in srgb,var(--pB) 45%,var(--line));
  background:color-mix(in srgb,var(--pB) 7%,var(--surface));}
.sv .tile.gym{border-color:color-mix(in srgb,var(--pD) 45%,var(--line));
  background:color-mix(in srgb,var(--pD) 7%,var(--surface));}
.sv .tile.off{opacity:.6;}
.sv .tile .ico{font-size:21px;line-height:1;}
.sv .tile .lbl{font-size:11px;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:var(--faint);}
.sv .tile .big{font-size:17px;font-weight:750;letter-spacing:-.01em;line-height:1.25;}
.sv .tile .note{font-size:12.5px;color:var(--muted);line-height:1.35;}
/* Detail views: one job per screen, so the run card and each gym block get the full width. */
.sv .detail{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  padding:16px 18px;margin-bottom:12px;}
.sv .detail h3{font-size:15px;font-weight:750;margin:0 0 9px;display:flex;align-items:center;gap:8px;}
.sv .detail .body{font-size:14.5px;line-height:1.55;}
.sv .detail .body b{font-weight:700;}
.sv .kv{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;font-size:13.5px;margin-top:11px;}
.sv .kv .k{color:var(--faint);font-size:11px;letter-spacing:.07em;text-transform:uppercase;
  font-weight:600;align-self:center;}
.sv .addon{display:flex;gap:10px;padding:9px 0;border-bottom:1px solid var(--line);font-size:14px;}
.sv .addon:last-child{border-bottom:0;}
.sv .addon .bul{color:var(--accent-ink);font-weight:800;}
.sv .ladder{background:color-mix(in srgb,var(--accent) 8%,var(--surface));
  border:1px solid var(--accent);border-radius:11px;padding:13px 15px;margin-bottom:12px;}
.sv .ladder .lbl{font-size:10.5px;letter-spacing:.09em;text-transform:uppercase;font-weight:700;
  color:var(--accent-ink);margin-bottom:6px;}
.sv .ladder .vals{display:flex;flex-wrap:wrap;gap:6px 18px;font-family:var(--font-mono);
  font-size:14px;font-weight:700;}
.sv .ladder .vals span small{display:block;font-family:inherit;font-size:9.5px;font-weight:600;
  letter-spacing:.06em;text-transform:uppercase;color:var(--faint);}
.sv .restday{text-align:center;padding:26px 18px;color:var(--muted);font-size:14.5px;}
.sv .restday .big{font-size:30px;margin-bottom:8px;}
/* ---- Tiles ARE the buttons: a link wrapping the whole card, so the tap target is the
   thing you are looking at rather than a separate box underneath it. ---- */
.sv a.tile{text-decoration:none;color:inherit;display:flex;flex-direction:column;gap:5px;
  -webkit-tap-highlight-color:transparent;transition:transform .08s ease,box-shadow .12s ease;}
.sv a.tile:active{transform:scale(.985);}
.sv a.tile:hover{box-shadow:0 2px 14px rgba(0,0,0,.10);}
.sv .tile .tile-top{display:flex;align-items:center;gap:8px;}
.sv .tile .tile-top .ico{font-size:19px;line-height:1;}
.sv .tile .tile-top .cnt{margin-left:auto;font-size:11px;font-weight:700;color:var(--faint);
  font-family:var(--font-mono);}
.sv .tile .go{margin-top:auto;padding-top:9px;font-size:12px;font-weight:750;
  letter-spacing:.03em;color:var(--accent-ink);}
.sv .tile.off .go{color:var(--faint);}
/* ---- Back link, top and bottom: on a long checklist the bottom one is the one you
   actually reach for. ---- */
.sv a.back{display:block;text-align:center;text-decoration:none;font-weight:700;font-size:15px;
  color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:13px;
  padding:15px 16px;margin-bottom:14px;}
.sv a.back.bottom{margin:16px 0 4px;}
.sv a.back:active{background:var(--surface-2);}
/* ---- The view header, and the numbered steps under it. ---- */
.sv .vhead{margin:2px 0 14px;}
.sv .vtitle{font-size:21px;font-weight:800;letter-spacing:-.015em;}
.sv .vmeta{font-size:13px;color:var(--muted);margin-top:3px;}
.sv .vmeta b{color:var(--accent-ink);font-family:var(--font-mono);}
.sv .grp{font-size:10.5px;letter-spacing:.11em;text-transform:uppercase;font-weight:750;
  color:var(--faint);margin:18px 0 8px;padding-bottom:5px;border-bottom:1px solid var(--line);}
.sv .step{display:grid;grid-template-columns:30px 1fr;gap:12px;align-items:start;
  background:var(--surface);border:1px solid var(--line);border-radius:12px;
  padding:13px 15px;margin-bottom:8px;}
.sv .step .s-num{font-family:var(--font-mono);font-weight:800;font-size:13px;
  color:var(--accent-ink);background:var(--accent-soft);border-radius:8px;
  text-align:center;line-height:30px;height:30px;}
.sv .step .s-title{font-size:15px;font-weight:700;line-height:1.35;}
.sv .step .s-title .dose{font-family:var(--font-mono);font-weight:700;font-size:13px;
  color:var(--accent-ink);white-space:nowrap;margin-left:4px;}
.sv .step .s-detail{font-size:13.5px;color:var(--muted);line-height:1.5;margin-top:4px;}
.sv .detail.warn{border-color:var(--warn);background:color-mix(in srgb,var(--warn) 9%,var(--surface));}
/* Reference that is worth having to hand but is not a thing you DO: collapsed. */
.sv details.drop{border:1px solid var(--line);border-radius:12px;background:var(--surface);
  padding:0 15px;margin-top:10px;overflow:hidden;}
.sv details.drop>summary{list-style:none;cursor:pointer;padding:14px 0;font-weight:700;
  font-size:14.5px;}
.sv details.drop>summary::-webkit-details-marker{display:none;}
.sv details.drop[open]>summary{border-bottom:1px solid var(--line);margin-bottom:10px;}
.sv details.drop table.data{margin-bottom:12px;}
</style>"""

# Streamlit's own chrome, which .sv CSS cannot reach: the nav buttons are the primary
# controls on the phone home view, so they get a thumb-sized target. Tabs get horizontal
# scrolling rather than wrapping, because 13 wrapped tabs ate half a phone screen.
CHROME = """<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&display=swap');
/* The masthead. st.title() rendered a stock Streamlit heading with an emoji in front of
   it, which is the one thing on the page that did not belong to the design. It is now
   hand-set HTML, and the font is imported HERE rather than only in STYLE, because CHROME
   is injected before the title paints - otherwise the first frame is Georgia. */
.mast{display:flex;align-items:baseline;flex-wrap:wrap;gap:0 14px;margin:0 0 2px;}
.mast .m1{font-family:"Instrument Serif",Iowan Old Style,Georgia,serif;font-style:italic;
  font-weight:400;font-size:46px;line-height:1.04;letter-spacing:-.005em;color:#f2f6ff;}
.mast .m2{font-size:12px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;
  color:#8a9ab8;}
.mast-rule{height:1px;border:0;margin:14px 0 18px;
  background:linear-gradient(90deg,rgba(96,140,220,.42),rgba(96,140,220,0));}
@media (max-width:820px){.mast .m1{font-size:31px;}.mast .m2{font-size:11px;}}
/* ---- THE LEFT-HAND MENU, 1 Jan 2027 -------------------------------------
   The page used to put every reference section on one scroll. That is the right
   answer for two or three things and the wrong one for twelve: the useful part -
   today's session, this week, whether the load is safe - was buried under a
   kilometre of material you consult once a month. The home view now carries only
   what you open the page to find out, and everything else is one click away in
   this menu. It is plain <a href="?s=..."> links, not st.button, so the browser's
   back button works and a section can be bookmarked. */
[data-testid="stSidebar"]{background:#070b17;border-right:1px solid rgba(96,140,220,.18);}
[data-testid="stSidebar"]>div{padding-top:1.1rem;}
.navwrap{display:flex;flex-direction:column;gap:2px;}
.navwrap .nh{font-size:10px;font-weight:700;letter-spacing:.17em;text-transform:uppercase;
  color:#5d6a86;margin:14px 0 6px 11px;}
.navwrap .nh:first-child{margin-top:0;}
.navwrap a{display:flex;align-items:baseline;gap:9px;text-decoration:none;
  padding:9px 11px;border-radius:10px;color:#a8b8d4;font-size:14.5px;font-weight:500;
  border:1px solid transparent;transition:background .12s ease,color .12s ease;}
.navwrap a:hover{background:rgba(59,130,246,.10);color:#dce8ff;}
.navwrap a.on{background:rgba(59,130,246,.16);border-color:rgba(96,140,220,.34);
  color:#ffffff;font-weight:600;}
.navwrap a .nk{font-size:11px;color:#5d6a86;margin-left:auto;font-weight:500;}
.navwrap a.on .nk{color:#7cb0ff;}
.navnote{margin:16px 11px 0;font-size:11.5px;line-height:1.5;color:#5d6a86;}
/* A section page is its own screen, so its heading gets room the home view can't spare. */
.sv .pagehead{margin:0 0 18px;}
.sv .pagehead h2{font-family:"Instrument Serif",Iowan Old Style,Georgia,serif;font-style:italic;
  font-weight:400;font-size:32px;color:#f2f6ff;margin:0;}
.sv .pagehead p{margin:5px 0 0;font-size:13.5px;color:#8a9ab8;max-width:72ch;}
div.stButton>button{min-height:52px;font-weight:700;font-size:15px;border-radius:13px;}
div.stButton>button p{font-size:15px;font-weight:700;}
@media (max-width:820px){
  .block-container{padding-top:2.2rem!important;padding-left:1rem!important;padding-right:1rem!important;}
  h1{font-size:1.45rem!important;}
  button[data-baseweb="tab"]{padding-left:9px!important;padding-right:9px!important;}
  button[data-baseweb="tab"] p{font-size:13px!important;}
}
</style>"""

TRIP_TAG = {"travel": ("Travel", "t-rest"), "city": ("Sightseeing", "t-recovery"),
            "snow": ("Snowboarding", "t-quality"), "tourist": ("Flexible", "t-tbd"),
            "rest": ("Rest", "t-easy"), "race": ("Race", "t-race")}

PHASE_COLORS = ["var(--pA)", "var(--pB)", "var(--pC)", "var(--pD)", "var(--accent)"]


def load_json(name, default=None):
    p = os.path.join(DATA, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def push_secrets_to_env():
    for k in ("STRAVA_CLIENT_ID", "STRAVA_CLIENT_SECRET", "STRAVA_REFRESH_TOKEN",
              "STRAVA_REFRESH_TOKEN_CAV", "STRAVA_REFRESH_TOKEN_JAMIE",
              "STRAVA_REFRESH_TOKEN_STEPHEN", "STRAVA_REFRESH_TOKEN_AMBER"):
        if k in st.secrets:
            os.environ[k] = str(st.secrets[k])


def refresh_runner(runner_id):
    push_secrets_to_env()
    # Reload the sync package before every sync. Streamlit only re-executes this script
    # when the repo updates; the sync/ modules it imported stay cached in the running
    # process. So after a push that changed the matching rules, every page load re-synced
    # with the OLD rules and overwrote the freshly committed progress file with old results.
    import importlib
    import sync.strava, sync.manual, sync.match, sync.run_sync
    for mod in (sync.strava, sync.manual, sync.match, sync.run_sync):
        importlib.reload(mod)
    return sync.run_sync.sync_runner(runner_id, write=True)


GITHUB_REPO = "cavan-black/tokyo-marathon-2027"


def commit_progress_to_github(runner_id, progress):
    """Persist a manual refresh back to the repo. Streamlit Cloud's filesystem is ephemeral —
    a local-only write (what sync_runner does) gets wiped the next time the app redeploys,
    which happens on every push to the repo, including the scheduled sync running again a
    few hours later. Without this, manual refreshes look like they worked but never survive."""
    token = st.secrets.get("GH_PAT")
    if not token:
        return False, "no GH_PAT secret set — see README"
    import requests
    path = f"data/progress_{runner_id}.json"
    api = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{path}"
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github+json"}
    try:
        r = requests.get(api, headers=headers, timeout=15)
        sha = r.json().get("sha") if r.status_code == 200 else None
        content = json.dumps(progress, indent=2, ensure_ascii=False)
        payload = {
            "message": f"chore: manual Strava refresh ({runner_id})",
            "content": base64.b64encode(content.encode("utf-8")).decode("ascii"),
            "branch": "main",
        }
        if sha:
            payload["sha"] = sha
        r2 = requests.put(api, headers=headers, json=payload, timeout=15)
        if r2.status_code in (200, 201):
            return True, None
        return False, f"GitHub API {r2.status_code}: {r2.text[:200]}"
    except Exception as e:
        return False, str(e)


def esc(s):
    return html.escape(str(s))


# ---------------- HTML builders (Stevie style) ----------------

TIERS = [(90, "Legend"), (75, "Elite"), (55, "Grinding"), (35, "Building"), (15, "Rookie"), (0, "Just started")]


def tier_for(pct):
    for min_p, label in TIERS:
        if pct >= min_p:
            return label
    return "Just started"


def ring_html(pct, big, title, caption, color="var(--accent)"):
    pct = max(0, min(100, round(pct)))
    return (f'<div class="ring-card"><div class="ring" style="--pct:{pct};--ring-color:{color}">'
            f'<div class="ring-val">{pct}%</div></div>'
            f'<div class="ring-txt"><div class="ring-title">{esc(title)}</div>'
            f'<div class="ring-cap">{esc(caption)}</div>'
            f'<div class="tier-badge">{esc(big)}</div></div></div>')


def block_rows(plan, wk_rows):
    """Consistency per training block, not pooled across the whole plan.

    One lifetime percentage is the wrong denominator here: the early weeks were
    missed because of travel and a holiday, and pooling means a perfect February
    can never undo a sparse August. Per block, each phase is judged on its own
    terms and the trend becomes visible.

    Only weeks that have actually started are counted, so an untouched future
    block reads as "not started" rather than 0%.
    """
    today = date.today()
    blocks = []
    for wk in plan["weeks"]:
        start = datetime.fromisoformat(wk["start"]).date()
        if not blocks or blocks[-1]["phase"] != wk["phase"]:
            blocks.append({"phase": wk["phase"], "w0": wk["week"], "w1": wk["week"],
                           "start": start, "done": 0, "partial": 0, "missed": 0,
                           "planned_km": 0.0, "actual_km": 0.0, "weeks_started": 0,
                           "quality_hit": 0, "quality_planned": 0})
        b = blocks[-1]
        b["w1"] = wk["week"]
        if start > today:                     # week hasn't begun
            continue
        r = wk_rows.get(str(wk["week"]))
        if not r:
            continue
        b["weeks_started"] += 1
        for k in ("done", "partial", "missed", "quality_hit", "quality_planned"):
            b[k] += r.get(k, 0) or 0
        b["planned_km"] += r.get("planned_km_due", 0) or 0
        b["actual_km"] += r.get("actual_km", 0) or 0
    for b in blocks:
        due = b["done"] + b["partial"] + b["missed"]
        b["due"] = due
        b["pct"] = (b["done"] / due * 100) if due else None
        b["km_pct"] = (b["actual_km"] / b["planned_km"] * 100) if b["planned_km"] else None
        b["current"] = b["start"] <= today and any(
            datetime.fromisoformat(w["start"]).date() > today
            for w in plan["weeks"] if b["w0"] <= w["week"] <= b["w1"]) or False
    # mark the block containing today
    cur = None
    for b in blocks:
        if b["weeks_started"]:
            cur = b
    for b in blocks:
        b["current"] = (b is cur)
    return blocks


SHORT_PHASE = {"Re-entry / Rebuild": "Rebuild", "Aerobic Base": "Base",
               "Marathon-Specific I": "Specific I", "Specific II / Peak": "Peak",
               "Taper & Race": "Taper"}


def blocks_strip_html(plan, wk_rows):
    """Every block's consistency at once, in the fixed hero above the subtabs.

    The ring shows only the block in progress, and the detailed table is buried
    in Analytics — neither answers "how am I trending across phases" at a glance,
    which is the question that matters when the early blocks are the weak ones.
    """
    rows = block_rows(plan, wk_rows)
    out = '<div class="bstrip">'
    for b in rows:
        name = SHORT_PHASE.get(b["phase"], b["phase"])
        span = f'wk {b["w0"]}–{b["w1"]}'
        if b["pct"] is None:
            out += (f'<div class="bs future"><div class="bs-n">{esc(name)}</div>'
                    f'<div class="bs-p">–</div><div class="bs-bar"><i style="width:0%"></i></div>'
                    f'<div class="bs-s">{esc(span)}</div></div>')
            continue
        pct = b["pct"]
        tone = "good" if pct >= 90 else ("ok" if pct >= 70 else "bad")
        out += (f'<div class="bs {tone}{" now" if b["current"] else ""}">'
                f'<div class="bs-n">{esc(name)}</div>'
                f'<div class="bs-p">{pct:.0f}%</div>'
                f'<div class="bs-bar"><i style="width:{pct:.1f}%"></i></div>'
                f'<div class="bs-s">{b["done"]}/{b["due"]} · {esc(span)}</div></div>')
    return out + "</div>"


def blocks_html(plan, wk_rows):
    rows = block_rows(plan, wk_rows)
    out = '<div class="blocks">'
    for b in rows:
        span = f'Wk {b["w0"]}' + (f'–{b["w1"]}' if b["w1"] != b["w0"] else "")
        if b["pct"] is None:
            out += (f'<div class="blk future"><div class="blk-top">'
                    f'<b>{esc(b["phase"])}</b><span class="mut">{esc(span)}</span></div>'
                    f'<div class="blk-bar"><i style="width:0%"></i></div>'
                    f'<div class="blk-sub mut">Not started</div></div>')
            continue
        pct = b["pct"]
        tone = "good" if pct >= 90 else ("ok" if pct >= 70 else "bad")
        bits = [f'<b>{b["done"]}</b> of {b["due"]} sessions']
        if b["missed"]:
            bits.append(f'{b["missed"]} missed')
        if b["partial"]:
            bits.append(f'{b["partial"]} partial')
        if b["km_pct"] is not None:
            bits.append(f'{b["actual_km"]:.0f} of {b["planned_km"]:.0f} km')
        if b["quality_planned"]:
            bits.append(f'{b["quality_hit"]}/{b["quality_planned"]} quality')
        out += (f'<div class="blk {tone}{" now" if b["current"] else ""}">'
                f'<div class="blk-top"><b>{esc(b["phase"])}</b>'
                f'<span class="mut">{esc(span)}</span>'
                f'<span class="blk-pct">{pct:.0f}%</span></div>'
                f'<div class="blk-bar"><i style="width:{pct:.1f}%"></i></div>'
                f'<div class="blk-sub mut">{esc(" · ".join(bits))}</div></div>')
    return out + "</div>"


def compute_streak(plan, wk_rows):
    """Consecutive on-track weeks ending at the most recent week that's actually started."""
    streak = 0
    started = False
    for wk in sorted(plan["weeks"], key=lambda w: -w["week"]):
        w = wk_rows.get(str(wk["week"]))
        if not w or w.get("planned_km_due", 0) <= 0:
            continue
        started = True
        if w.get("flag", "").startswith("✓"):
            streak += 1
        else:
            break
    return streak if started else 0


def race_progress_html(plan):
    """A linear progress bar spanning the whole training block, plan start -> race day."""
    m = plan["meta"]
    start = datetime.fromisoformat(m["start"]).date()
    race = datetime.fromisoformat(m["race"]).date()
    today = date.today()
    total = max((race - start).days, 1)
    elapsed = (today - start).days
    pct = max(0, min(100, elapsed / total * 100))
    if today >= race:
        sub = "🏁 Race day done!"
    else:
        cur_week = min(m["total_weeks"], max(1, elapsed // 7 + 1))
        sub = f'Week {cur_week} of {m["total_weeks"]} · {(race - today).days} days to race'
    return (f'<div class="race-progress"><div class="rp-head"><span>Training block</span><b>{esc(sub)}</b></div>'
            f'<div class="race-track"><div class="race-fill" style="width:{pct:.1f}%"></div></div></div>')


def glam_row_html(plan, progress, cur):
    wk_rows = progress.get("weeks", {})
    cur_w = wk_rows.get(str(cur), {})
    # Ring tracks progress toward the FULL week's target so it fills up gradually across
    # the week (day 2 of 7 isn't "100% done") — the under/over-target text flag elsewhere
    # still judges against km due so far, which is the right comparison for that message.
    planned = cur_w.get("planned_km", 0)
    week_pct = (cur_w.get("actual_km", 0) / planned * 100) if planned > 0 else 0
    week_ring = ring_html(week_pct, tier_for(week_pct), "This week",
                           f'{cur_w.get("actual_km",0):.0f} of {planned:.0f} km this week', "var(--good)")

    # Per block rather than pooled over the whole plan — a lifetime percentage can
    # never recover from a sparse opening phase, so it stops being informative.
    blks = [b for b in block_rows(plan, wk_rows) if b["pct"] is not None]
    cur_b = next((b for b in blks if b["current"]), blks[-1] if blks else None)
    if cur_b:
        consist_pct, label = cur_b["pct"], cur_b["phase"]
        cap = f'{cur_b["done"]} of {cur_b["due"]} sessions · wk {cur_b["w0"]}–{cur_b["w1"]}'
    else:
        consist_pct, label, cap = 0, "Consistency", "no sessions due yet"
    consist_ring = ring_html(consist_pct, tier_for(consist_pct), label, cap, "var(--accent)")

    progress_bar = race_progress_html(plan)
    return f'<div class="glam-row">{week_ring}{consist_ring}{progress_bar}</div>'


def _format_duration(secs):
    if not secs:
        return None
    secs = int(secs)
    h, rem = divmod(secs, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def _cross_summary(cross):
    """Roll a day's substitute-eligible cross-training up into the same shape sync/match.py
    stores in substituted_by, so both ends of a day-shifted substitution read identically."""
    acts = [c for c in (cross or []) if c.get("counts_as_substitute", True)]
    if not acts:
        return {}
    lead = max(acts, key=lambda a: a.get("moving_time_s") or 0)
    est = sum((a.get("estimated_km") or 0) for a in acts)
    return {"count": len(acts), "activity_type": lead.get("activity_type"),
            "name": lead.get("name"), "manual": any(a.get("manual") for a in acts),
            "moving_time_s": sum((a.get("moving_time_s") or 0) for a in acts),
            "distance_km": round(sum((a.get("distance_km") or 0) for a in acts), 2),
            "estimated_km": round(est, 1) if est else None}


def _sub_what(act):
    """What to call the activity that covered a session. A hand-entered one is shown under
    its own name and flagged: a typed-in session must never read as though a device
    measured it, however legitimate it is. See sync/manual.py."""
    raw = act.get("activity_type", "cross-training")
    label = CROSS_LABEL.get(raw, raw)
    if act.get("manual"):
        return f"{act.get('name') or label} ✎ by hand"
    return label


def _shifted_sub_text(info):
    """"3× walk · 2:10:00 · 14.2 km" — a day-shifted substitution is usually several
    activities (a rucking day gets logged in chunks), so the count and the day totals are
    the honest summary, not the single longest one."""
    what = _sub_what(info)
    n = info.get("count") or 1
    # don't lowercase a hand-written name — "BJJ sparring" is a name, "walk" is a category
    plural = what if info.get("manual") else what.lower()
    bits = [f"{n}× {plural}" if n > 1 else what]
    dur = _format_duration(info.get("moving_time_s"))
    if dur:
        bits.append(dur)
    km = info.get("distance_km") or 0
    if km >= 0.1:
        bits.append(f"{km:.1f} km")
    else:
        # An estimate is shown with a ~ and never without one. The tilde is the whole
        # point: it says this number was reckoned rather than recorded, so nobody reads
        # it back later as a measured distance.
        est = info.get("estimated_km") or 0
        if est >= 0.1:
            bits.append(f"~{est:.1f} km est.")
    return " · ".join(bits)


def celebration_html(plan, progress, include_todo=True):
    """Today's status: a call-to-action if the run's still to do, a dopamine hit with
    stats once it's logged. Silent on rest days — except a rest day that ended up
    hosting a different day's moved session (see sync/match.py's "replaces"), which
    gets its own celebration instead of being silently skipped."""
    today_iso = date.today().isoformat()
    d = progress.get("days", {}).get(today_iso)
    if not d:
        # No synced progress for this runner — either nobody has connected their Strava
        # yet, or the sync hasn't run since the plan was regenerated. Fall back to the
        # plan itself so every runner still gets told what today's session is; with no
        # activity data to judge against, it can only ever be "still to do".
        d = next((dd for wk in plan["weeks"] for dd in wk["days"]
                  if dd["date"] == today_iso), None)
        if not d:
            return ""
        d = {**d, "status": "Upcoming"}
    replaces = d.get("replaces")
    substitutes = d.get("substitutes")  # rest day whose cross-training covered another day
    if d.get("type") == "rest" and not (replaces and d.get("actual_km", 0) > 0.5) and not substitutes:
        return ""
    if substitutes and d.get("actual_km", 0) <= 0.5:
        info = _cross_summary(d.get("cross_activities"))
        emoji = CROSS_EMOJI.get(info.get("activity_type"), "🔁")
        title = f"{substitutes['dow']}'s session, covered today instead — still counts! 🔁"
        sub = f"{substitutes['session']} — {_shifted_sub_text(info)}"
        return (f'<div class="celebrate sub"><span class="ce-emoji">{emoji}</span>'
                f'<div><div class="ce-title">{esc(title)}</div><div class="ce-sub">{esc(sub)}</div></div></div>')
    if replaces and d.get("actual_km", 0) > 0.5:
        acts = d.get("activities") or []
        lead = max(acts, key=lambda a: a.get("distance_km", 0)) if acts else {}
        actual, pace = d.get("actual_km", 0), d.get("pace_str")
        dur = _format_duration(lead.get("moving_time_s"))
        title, emoji, cls = f"{replaces['dow']}'s session, done today instead — nice recovery! 🔁", "🔁", "celebrate sub"
        stats = [f'{actual:.1f} km']
        if pace: stats.append(f'{pace}/km')
        if dur: stats.append(dur)
        sub = f"{replaces['session']} — " + " · ".join(stats)
        return (f'<div class="{cls}"><span class="ce-emoji">{emoji}</span>'
                f'<div><div class="ce-title">{esc(title)}</div><div class="ce-sub">{esc(sub)}</div></div></div>')
    status = d.get("status")
    sess = d.get("session", "today's run")
    target = d.get("target_km", 0)
    if status in ("Done", "Partial"):
        acts = d.get("activities") or []
        lead = max(acts, key=lambda a: a.get("distance_km", 0)) if acts else {}
        actual, pace = d.get("actual_km", 0), d.get("pace_str")
        dur = _format_duration(lead.get("moving_time_s"))
        hr, elev = lead.get("avg_hr"), lead.get("elev_gain_m")
        stats = [f'{actual:.1f} km']
        if pace: stats.append(f'{pace}/km')
        if dur: stats.append(dur)
        if hr: stats.append(f'{round(hr)} bpm avg')
        if elev: stats.append(f'{round(elev)} m elev')
        if status == "Done":
            title, emoji, cls = "Nice work — today's session is done! 🎉", "🏅", "celebrate"
        else:
            title, emoji, cls = "Good start today — a bit more would seal it 💪", "⏱️", "celebrate"
        sub = f'{sess} — ' + " · ".join(stats)
    elif status == "Substituted":
        sub_by = d.get("substituted_by")  # covered by cross-training on a different day
        if sub_by:
            emoji, cls = CROSS_EMOJI.get(sub_by.get("activity_type"), "🔁"), "celebrate sub"
            title = f"Covered on {sub_by['dow']} instead — still counts! 🔁"
            sub = f'{sess} — {_shifted_sub_text(sub_by)} on {sub_by["dow"]}'
        else:
            cross = d.get("cross_activities") or []
            # the cardio one is what actually covered the session — see day_html
            lead = next((c for c in cross if c.get("counts_as_substitute", True)), cross[0] if cross else {})
            raw = lead.get("activity_type", "cross-training")
            what = _sub_what(lead)
            dur = _format_duration(lead.get("moving_time_s"))
            emoji = CROSS_EMOJI.get(raw, "🔁")
            title, cls = f"Substituted with {what} — still counts! 🔁", "celebrate sub"
            sub = f'{sess} — substituted with {what}' + (f' ({dur})' if dur else '')
    elif status in ("Upcoming", "Missed"):
        # "Missed" on TODAY only means "not run yet". sync/match.py deliberately treats
        # today as non-future so a run logged today can still claim an earlier missed
        # session (see _reconcile_replacements) — which left this card blank for the whole
        # of any day you opened the dashboard before heading out, exactly when it's wanted.
        # The Today hero at the top of the home view already states the session in full,
        # so the home view passes include_todo=False rather than printing it twice. The
        # other branches below are not duplicates - they add the splits, HR and elevation
        # of a run that has actually happened.
        if not include_todo:
            return ""
        title, emoji, cls = "Today's session", "🎯", "celebrate todo"
        sub = sess + (f' — {target:g} km planned' if target else '')
    else:
        return ""
    rem = "".join(f'<div class="rem">{esc(r)}</div>' for r in (d or {}).get("reminders", []))
    if rem:
        rem = f'<div class="rem-wrap">{rem}</div>'
    return (f'<div class="{cls}"><span class="ce-emoji">{emoji}</span>'
            f'<div><div class="ce-title">{esc(title)}</div>'
            f'<div class="ce-sub">{esc(sub)}</div>{rem}</div></div>')


def facts_html(plan, wk_rows):
    m = plan["meta"]
    race = datetime.fromisoformat(m["race"]).date()
    start = datetime.fromisoformat(m["start"]).date()
    days_to_go = (race - date.today()).days
    longest = max((d["target_km"] for wk in plan["weeks"] for d in wk["days"]), default=0)
    ndays = sum(1 for d in plan["weeks"][max(len(plan["weeks"]) // 2, 0)]["days"] if d["type"] != "rest")
    logged = sum(w.get("actual_km", 0) for w in wk_rows.values())
    cells = [
        ("Goal", f'{esc(m["goal"])} <small>{esc(m["mp_per_km"])} /km</small>'),
        ("Race day", f'{race.strftime("%a %d %b")} <small>{days_to_go} days to go</small>'),
        ("Plan starts", f'{start.strftime("%a %d %b")} <small>{start.year}</small>'),
        ("Duration", f'{m["total_weeks"]} <small>weeks · {ndays} days/wk</small>'),
        ("Peak volume", f'{m["peak_km"]} <small>km/wk</small>'),
        ("Longest run", f'{longest:g} <small>km</small>'),
        ("Km logged", f'{logged:.0f} <small>since start</small>'),
    ]
    inner = "".join(f'<div class="fact"><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v in cells)
    return (f'<div class="eyebrow">Tokyo Marathon 2027 · Team dashboard</div>'
            f'<h2 style="font-size:26px;margin:6px 0 2px">{esc(m["name"])} — {esc(m["goal"])}</h2>'
            f'<p class="sub">{esc(m.get("goal_note",""))}</p>'
            f'<div class="facts">{inner}</div>')


def section(title, sub, body):
    return (f'<div class="sec"><div class="sec-head"><h2>{esc(title)}</h2>'
            f'{f"<p class=sub>{esc(sub)}</p>" if sub else ""}</div>{body}</div>')


def panel(title, sub, body, height=420, tall=False):
    """One card on the single-page dashboard, scrolling inside itself.

    height is the pixel cap on the BODY, not the card: the header stays put so a
    half-scrolled card still says what it is. tall=True instead sticks the card to
    the viewport and lets it run the full column, which is what the plan wants.
    Both caps are lifted under 1100px - see the media query in STYLE.
    """
    cap = "" if tall else f"max-height:{height}px;"
    return (f'<div class="pcard{" tall" if tall else ""}">'
            f'<div class="ph"><h3>{esc(title)}</h3>'
            f'{f"<p class=sub>{esc(sub)}</p>" if sub else ""}</div>'
            f'<div class="pb" style="{cap}">{body}</div></div>')


# ---- NAVIGATION ------------------------------------------------------------------
# What belongs on the home view and what belongs behind the menu is a question about
# WHEN you look at a thing, not how important it is. The paces matter enormously and
# you read them once a month; today's session matters and you read it every morning.
# So the home view carries only what changes day to day and what you'd act on this
# morning; anything you consult rather than check is one click away.
NAV_GROUPS = [
    ("Every day", [("today", "Today")]),
    ("The plan", [("plan", "All 33 weeks"),
                  ("paces", "Paces & gates"),
                  ("training", "Training & gym")]),
    ("Numbers", [("load", "Analytics")]),
    ("Reference", [("fuel", "Fuel, diet & kit"),
                   ("majors", "Six Star Majors"),
                   ("ref", "Tips & research")]),
]
SECTION_KEYS = {k for _, items in NAV_GROUPS for k, _ in items}


def current_section():
    """Which section the menu has selected. Lives in the URL, not session_state, so the
    browser's back button works and a section can be bookmarked or sent to someone."""
    try:
        s = st.query_params.get("s", "")
    except Exception:
        return "today"
    return s if s in SECTION_KEYS else "today"


def nav_html(active):
    out = '<div class="navwrap">'
    for head, items in NAV_GROUPS:
        out += f'<div class="nh">{esc(head)}</div>'
        for key, label in items:
            href = "?" if key == "today" else f"?s={key}"
            on = ' class="on"' if key == active else ""
            out += f'<a href="{href}" target="_self"{on}>{esc(label)}</a>'
    return out + "</div>"


def page_head(title, sub=""):
    return (f'<div class="sv"><div class="pagehead"><h2>{esc(title)}</h2>'
            f'{f"<p>{esc(sub)}</p>" if sub else ""}</div></div>')


def render_cards(cards):
    """Lay reference cards across the full width — two columns, tallest-first balanced
    only by alternating, which is good enough and keeps the order readable."""
    if len(cards) == 1:
        st.markdown(STYLE + '<div class="sv">' + panel(*cards[0]) + "</div>",
                    unsafe_allow_html=True)
        return
    for col, grp in zip(st.columns(2, gap="medium"), [cards[0::2], cards[1::2]]):
        with col:
            st.markdown(STYLE + '<div class="sv">' + "".join(panel(*c) for c in grp)
                        + "</div>", unsafe_allow_html=True)


def this_week_html(plan, progress, cur):
    """The current week, day by day, on the home view.

    The 33-week plan answers "what is the shape of the build"; this answers "what is
    left between now and Sunday", which is the question you actually have standing in
    the kitchen. Same day cards as the full plan, so nothing has to be learned twice.
    """
    wk = next((w for w in plan["weeks"] if w["week"] == cur), None)
    if not wk:
        return ""
    days_map = progress.get("days", {})
    today_iso = date.today().isoformat()
    wsum = (progress.get("weeks", {}) or {}).get(str(cur), {})
    line = ""
    if wsum:
        flag = wsum.get("flag", "")
        fcolor = "var(--good)" if flag.startswith("\u2713") else "var(--warn)"
        line = (f'<div class="wsum"><span>Planned <b>{wsum["planned_km"]:.0f}k</b></span>'
                f'<span>Actual <b>{wsum["actual_km"]:.0f}k</b></span>'
                f'<span>Quality <b>{wsum["quality_hit"]}/{wsum["quality_planned"]}</b></span>'
                f'<span>Done <b>{wsum["done"]}</b></span>'
                f'{f"<span class=flag style=color:{fcolor}>{esc(flag)}</span>" if flag else ""}</div>')
    days = "".join(day_html(d, days_map.get(d["date"], {}), today_iso) for d in wk["days"])
    return line + f'<div class="days">{days}</div>'


def approach_html(plan):
    phases = []
    for wk in plan["weeks"]:
        if not phases or phases[-1][0] != wk["phase"]:
            phases.append([wk["phase"], wk["week"], wk["week"]])
        else:
            phases[-1][2] = wk["week"]
    plist = "".join(f'<li><b>{esc(p)}</b> <span class="mut">Wk {a}–{b}</span></li>' for p, a, b in phases)
    c = plan.get("content", {})
    cp = c.get("checkpoints", {}).get("intro", "")
    sc = c.get("strength", {}).get("intro", "")
    return ('<div class="grid3">'
            f'<div class="card"><h3>Phases</h3><ul class="tight">{plist}</ul></div>'
            f'<div class="card"><h3>Strength & life</h3><p>{esc(sc)}</p></div>'
            f'<div class="card"><h3>Checkpoints</h3><p>{esc(cp)}</p></div>'
            '</div>')


def paces_html(plan):
    c = plan.get("content", {})
    p = c.get("paces", {})
    dots = ["var(--pA)", "var(--muted)", "var(--accent-ink)", "var(--accent-ink)",
            "var(--pC)", "var(--pB)", "var(--pD)", "var(--faint)"]
    rows = ""
    for i, r in enumerate(p.get("rows", [])):
        dot = dots[i % len(dots)]
        rows += (f'<tr><td><span class="zone-dot" style="background:{dot}"></span>{esc(r[0])}</td>'
                 f'<td class="num">{esc(r[1])}</td><td class="num">{esc(r[2])}</td></tr>')
    note = f'<p class="sub" style="margin-top:10px">{esc(p["note"])}</p>' if p.get("note") else ""
    tbl = (f'<table class="data"><tr><th>Zone</th><th class="num">/km</th><th class="num">/mile</th></tr>{rows}</table>'
           f'{note}')
    # weekly structure template from a representative peak week
    peak = max(plan["weeks"], key=lambda w: w["target_km"])
    rowt = ""
    for d in peak["days"]:
        rowt += f'<div class="row"><div class="d">{esc(d["dow"])}</div><div class="s">{esc(d["session"])}</div></div>'
    tmpl = f'<h3>Weekly shape · Wk {peak["week"]} (peak)</h3><div class="tmpl">{rowt}</div>'
    goals = ""
    if c.get("goals"):
        g = c["goals"]
        gr = "".join("<tr>" + "".join(f'<td class="num">{esc(x)}</td>' if i else f"<td>{esc(x)}</td>"
                     for i, x in enumerate(row)) + "</tr>" for row in g["rows"])
        gh = "".join(f'<th class="num">{esc(h)}</th>' if i else f"<th>{esc(h)}</th>" for i, h in enumerate(g["headers"]))
        goals = f'<div class="card" style="margin-top:16px"><h3>Your goals</h3><table class="data"><tr>{gh}</tr>{gr}</table></div>'
    return f'<div class="grid2"><div class="card">{tbl}</div><div class="card">{tmpl}</div></div>{goals}'


def gates_html(plan):
    cp = plan.get("content", {}).get("checkpoints", {})
    rows = cp.get("rows", [])
    intro = f'<p class="banner">{esc(cp["intro"])}</p>' if cp.get("intro") else ""
    cards = ""
    for i, r in enumerate(rows):
        wkdate = r[0]
        test = r[1]
        target = r[-1]
        decisive = "half" in test.lower() or "half" in wkdate.lower()
        wk = wkdate.split("·")[0].strip() if "·" in wkdate else wkdate
        dt = wkdate.split("·", 1)[1].strip() if "·" in wkdate else ""
        badge = '<span class="badge-dec">Decisive</span>' if decisive else ""
        cards += (f'<div class="gate{" decisive" if decisive else ""}">'
                  f'<div class="id">G{i}<small>{esc(wk)}</small></div>'
                  f'<div><div class="what">{esc(test)}{badge}</div>'
                  f'<div class="blurb">{esc(dt)}</div></div>'
                  f'<div class="target">{esc(target)}</div></div>')
    notes = "".join(f"<li>{esc(n)}</li>" for n in cp.get("notes", []))
    notes = f'<ul class="tight" style="margin-top:14px">{notes}</ul>' if notes else ""
    return f'{intro}<div class="gates">{cards}</div>{notes}'


def day_html(d, pd_, today_iso):
    typ = d["type"]
    cls = TYPE_CLASS.get(typ, "t-easy")
    label = TYPE_LABEL.get(typ, typ.title())
    dist = "—" if d["type"] == "rest" or not d["target_km"] else f'{d["target_km"]:g}k'
    distcls = "dist rest" if dist == "—" else "dist"
    # progress overlay
    status = pd_.get("status")
    cross = pd_.get("cross_activities") or []
    # The activity that actually did the substituting is the cardio one — on a day with
    # both (gym + football), cross[0] could easily be the gym session, which never
    # substitutes for anything. Fall back to cross[0] for pre-split synced data.
    sub_act = next((c for c in cross if c.get("counts_as_substitute", True)), cross[0] if cross else {})
    sub_raw = sub_act.get("activity_type", "cross-training")
    # cardio-less activity sitting on an unfulfilled run day — shown, but it covers nothing
    non_sub = [c for c in cross if not c.get("counts_as_substitute", True)]
    replaced_by = pd_.get("replaced_by")  # this day's session was missed, done elsewhere instead
    replaces = pd_.get("replaces")        # this day (usually rest) hosted another day's session
    # cross-training on a *different* day that covered this session, and the mirror of it:
    # this (rest) day's cross-training covering another day — see sync/match.py
    sub_by = pd_.get("substituted_by")
    substitutes = pd_.get("substitutes")
    dot = ""
    if status in STATUS_COLOR:
        if status == "Substituted" and sub_by:
            title = f"Substituted — {_shifted_sub_text(sub_by)} on {sub_by['dow']}"
        elif status == "Substituted":
            title = f"Substituted — {_sub_what(sub_act)}"
        elif status == "Replaced" and replaced_by:
            title = f"Replaced — ran {replaced_by['dow']} instead"
        else:
            title = status
        dot = f'<span class="sdot" style="background:{STATUS_COLOR[status]}" title="{esc(title)}"></span>'
    tags = ""
    sess = d["session"]
    if "hard-day session" in sess:
        tags += '<span class="tag str">Str (hard day)</span>'
    if "easy-day session" in sess:
        tags += '<span class="tag str">Str (easy day)</span>'
    if "@ MP" in sess and "no MP" not in sess:
        tags += '<span class="tag mp">MP</span>'
    shoe = d.get("shoe")
    if shoe:
        cls = "shoe race" if shoe == "RACE SHOE" else "shoe"
        tags += f'<span class="tag {cls}">👟 {esc(shoe)}</span>'
    actual, pace = pd_.get("actual_km", 0), pd_.get("pace_str")
    if status == "Substituted" and sub_by:
        emoji = CROSS_EMOJI.get(sub_by.get("activity_type"), "🔁")
        tags += (f'<span class="tag sub">{emoji} {esc(sub_by["dow"])} instead — '
                 f'{esc(_shifted_sub_text(sub_by))}</span>')
    elif status == "Substituted":
        emoji = CROSS_EMOJI.get(sub_raw, "🔁")
        tags += f'<span class="tag sub">{emoji} Substituted — {esc(_sub_what(sub_act))}</span>'
    elif status == "Replaced" and replaced_by:
        km = replaced_by.get("actual_km", 0)
        tags += f'<span class="tag rep">↔ Ran {esc(replaced_by["dow"])} instead ({km:.1f}k)</span>'
        if replaces:  # a chain: this day's session moved on, and its run covered another day
            tags += (f'<span class="tag rep">↔ Covered {esc(replaces["dow"])}\'s session '
                     f'({actual:.1f}k)</span>')
    elif replaces:
        tags += f'<span class="tag rep">↔ Covered {esc(replaces["dow"])}\'s session ({actual:.1f}k)</span>'
    elif substitutes:
        tags += (f'<span class="tag sub">↔ Covered {esc(substitutes["dow"])}\'s session — '
                 f'{esc(_shifted_sub_text(_cross_summary(cross)))}</span>')
    elif actual:
        tags += f'<span class="tag act">✓ {actual:.1f}k{(" · " + pace) if pace else ""}</span>'
        swapped = pd_.get("swapped_with")
        if swapped:
            tags += (f'<span class="tag rep">↔ Swapped: {esc(swapped["dow"])}\'s '
                     f'{swapped["target_km"]:g}k</span>')
    elif non_sub and typ != "rest":
        # e.g. a gym session logged on a run day — say why it didn't cover the run rather
        # than showing a bare "Missed" with no explanation for the activity sitting there.
        nraw = non_sub[0].get("activity_type", "cross-training")
        tags += (f'<span class="tag nosub">{CROSS_EMOJI.get(nraw, "🏋️")} '
                 f'{esc(CROSS_LABEL.get(nraw, nraw))} — not cardio, doesn\'t cover the run</span>')
    rem = "".join(f'<div class="rem">{esc(r)}</div>' for r in d.get("reminders", []))
    if rem:
        rem = f'<div class="rem-wrap">{rem}</div>'
    return (f'<div class="day"><span class="dow">{esc(d["dow"])}</span>'
            f'<span class="chip type-chip {cls}">{esc(label)}</span>'
            f'<span class="{distcls}">{dist}</span>'
            f'<span class="desc">{esc(sess)}{rem}</span>'
            f'<span class="tags">{dot}{tags}</span></div>')


def weeks_html(plan, progress, cur):
    wk_rows = progress.get("weeks", {})
    days_map = progress.get("days", {})
    today_iso = date.today().isoformat()
    # phase groups
    groups = []
    for wk in plan["weeks"]:
        if not groups or groups[-1]["phase"] != wk["phase"]:
            groups.append({"phase": wk["phase"], "weeks": []})
        groups[-1]["weeks"].append(wk)
    out = ""
    for gi, g in enumerate(groups):
        color = PHASE_COLORS[gi % len(PHASE_COLORS)]
        a, b = g["weeks"][0]["week"], g["weeks"][-1]["week"]
        out += (f'<div class="phase-group"><div class="phase-bar">'
                f'<span class="phase-tag" style="background:{color}">{chr(65+gi)}</span>'
                f'<h3>{esc(g["phase"])}</h3><span class="rng">Wk {a}–{b}</span></div>')
        for wk in g["weeks"]:
            w = wk["week"]
            start = datetime.fromisoformat(wk["start"]).date()
            end = start + pd.Timedelta(days=6)
            # summary keys: pull the quality/long headline
            quality = next((d["session"] for d in wk["days"] if d["type"] in ("quality", "tt")), "")
            longrun = next((d for d in wk["days"] if d["type"] in ("long", "race")), None)
            lr = f'LR {longrun["target_km"]:g}k' if longrun else ""
            keys = esc(quality.split("  +")[0][:44]) if quality else '<span class="mut">easy week</span>'
            chips = ""
            foc = wk.get("focus", "")
            if "Cut-back" in foc or "recovery" in foc.lower():
                chips += '<span class="down-chip">down</span>'
            if "checkpoint" in foc.lower() or "tune-up" in foc.lower() or "RACE" in foc:
                chips += f'<span class="gate-chip">{esc(foc.split("(")[0][:16])}</span>'
            wsum_peek = wk_rows.get(str(w), {})
            total_sessions = wsum_peek.get("done", 0) + wsum_peek.get("partial", 0) + wsum_peek.get("missed", 0)
            # Volume is judged against the km that were actually RUNNABLE — planned minus
            # anything covered by cross-training. Substituted km can never show up as
            # running load, so leaving them in the denominator made any week containing a
            # substitution incapable of ever being "crushed", however well it was honoured.
            runnable = max(wsum_peek.get("planned_km", 1) - wsum_peek.get("substituted_km", 0), 0)
            # A deliberate week off (planned 0 km, every day a rest day) has no sessions to
            # tick, so the session-count guard below would deny it a chip no matter how
            # faithfully it was kept. Once it has fully elapsed with no running logged it
            # WAS crushed — resting completely is the entire assignment. Requires the week
            # to be over, so a future week (also sessionless) can't claim it early.
            off_week_kept = (not total_sessions and end.isoformat() < today_iso
                             and wsum_peek.get("planned_km", 0) == 0
                             and wsum_peek.get("actual_km", 0) <= 0.05)
            if off_week_kept or (total_sessions and wsum_peek.get("missed", 0) == 0
                    and wsum_peek.get("partial", 0) == 0
                    and (runnable <= 0 or wsum_peek.get("actual_km", 0) >= 0.95 * runnable)):
                chips += '<span class="crushed-chip">🏆 Crushed</span>'
            if w == cur:
                chips += '<span class="now-chip">📍 This week</span>'
            summary = (f'<summary><div class="wk">{w}<small>WK</small></div>'
                       f'<div class="dt">{start.strftime("%d %b")}<br>{end.strftime("%d %b")}</div>'
                       f'<div class="keys">{keys} <span class="mut">·</span> '
                       f'<span class="mut">{esc(lr)}</span> {chips}</div>'
                       f'<div class="vol"><div class="n"><b>{wk["target_km"]}k</b></div><small>volume</small></div></summary>')
            # per-week progress summary line
            wsum = wk_rows.get(str(w), {})
            wline = ""
            if wsum:
                flag = wsum.get("flag", "")
                fcolor = "var(--good)" if flag.startswith("✓") else "var(--warn)"
                wline = (f'<div class="wsum"><span>Planned <b>{wsum["planned_km"]:.0f}k</b></span>'
                         f'<span>Actual <b>{wsum["actual_km"]:.0f}k</b></span>'
                         f'<span>Quality <b>{wsum["quality_hit"]}/{wsum["quality_planned"]}</b></span>'
                         f'<span>Done <b>{wsum["done"]}</b></span>'
                         f'{f"<span class=flag style=color:{fcolor}>{esc(flag)}</span>" if flag else ""}</div>')
            days = "".join(day_html(d, days_map.get(d["date"], {}), today_iso) for d in wk["days"])
            openattr = " open" if w == cur else ""
            weekcls = "week current-week" if w == cur else "week"
            out += f'<details class="{weekcls}"{openattr}>{summary}{wline}<div class="days">{days}</div></details>'
        out += "</div>"
    return out


def ref_table(headers, rows):
    th = "".join(f"<th>{esc(h)}</th>" for h in headers)
    tr = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in rows)
    return f'<table class="data"><tr>{th}</tr>{tr}</table>'


def strength_html(plan):
    sc = plan.get("content", {}).get("strength", {})
    if not sc:
        return ""
    body = f'<p class="sub" style="margin-bottom:12px">{esc(sc.get("intro",""))}</p>'
    if sc.get("sessions"):
        body += (f'<div class="card" style="margin-bottom:14px"><h3>Your two weekly sessions</h3>'
                  f'{ref_table(sc["sessions"]["headers"], sc["sessions"]["rows"])}</div>')
    for blk in sc.get("blocks", []):
        note = f'<p class="sub" style="margin-bottom:10px">{esc(blk["note"])}</p>' if blk.get("note") else ""
        body += (f'<div class="card" style="margin-bottom:14px"><h3>{esc(blk["title"])}</h3>'
                 f'{note}{ref_table(blk["headers"], blk["rows"])}</div>')
    return body


def fuel_html(plan):
    fu = plan.get("content", {}).get("fuel", {})
    if not fu:
        return ""
    body = f'<p class="sub" style="margin-bottom:12px">{esc(fu.get("intro",""))}</p>'
    for sec in fu.get("sections", []):
        body += (f'<div class="card" style="margin-bottom:14px"><h3>{esc(sec["title"])}</h3>'
                 f'{ref_table(sec["headers"], sec["rows"])}</div>')
    return body


def shoes_html(plan):
    sh = plan.get("content", {}).get("shoes", {})
    if not sh:
        return ""
    body = f'<p class="sub" style="margin-bottom:12px">{esc(sh.get("intro",""))}</p>'
    body += f'<div class="card" style="margin-bottom:14px">{ref_table(sh["headers"], sh["rows"])}</div>'
    if sh.get("note"):
        body += f'<p class="sub">{esc(sh["note"])}</p>'
    return body


def majors_html(plan):
    """The six star plan: how each race is entered, and in what order."""
    m = plan.get("content", {}).get("majors", {})
    if not m:
        return ""
    body = '<p class="sub" style="margin-bottom:14px">%s</p>' % esc(m.get("intro", ""))
    for key, title in (("windows", "Every application window, in the order they open"),
                       ("races", "The six, and how you get into each"),
                       ("plan", "Two a year — the running order"),
                       ("backup", "After Tokyo — banking the block, and the 2:45 attempt"),
                       ("rules", "The rules that keep it from costing you a season")):
        sec = m.get(key)
        if sec:
            body += ('<div class="card" style="margin-bottom:14px"><h3>%s</h3>%s</div>'
                     % (esc(title), ref_table(sec["headers"], sec["rows"])))
    return body


def research_html(plan):
    rs = plan.get("content", {}).get("research", {})
    if not rs:
        return ""
    intro = f'<p class="sub" style="margin-bottom:12px">{esc(rs.get("intro",""))}</p>'
    cards = ""
    for sec in rs.get("sections", []):
        cards += (f'<div class="card" style="margin-bottom:12px"><h3>{esc(sec["title"])}</h3>'
                  f'<p>{esc(sec["detail"])}</p></div>')
    return intro + cards


def warmup_html(plan):
    w = plan.get("content", {}).get("warmup", {})
    if not w:
        return ""
    intro = f'<p class="sub" style="margin-bottom:12px">{esc(w.get("intro",""))}</p>'
    table = ref_table(w["headers"], w["rows"]) if w.get("rows") else ""
    return intro + f'<div class="card">{table}</div>'


def diet_html(plan):
    d = plan.get("content", {}).get("diet", {})
    if not d:
        return ""
    body = f'<p class="sub" style="margin-bottom:12px">{esc(d.get("intro",""))}</p>'
    if d.get("targets"):
        body += f'<div class="card" style="margin-bottom:14px"><h3>Targets</h3>{ref_table(d["targets"]["headers"], d["targets"]["rows"])}</div>'
    if d.get("smoothie"):
        sm = d["smoothie"]
        ing = "".join(f"<li>{esc(i)}</li>" for i in sm.get("ingredients", []))
        body += (f'<div class="card" style="margin-bottom:14px"><h3>{esc(sm["title"])}</h3>'
                 f'<ul class="tight">{ing}</ul>'
                 f'<p class="sub" style="margin-top:10px">{esc(sm.get("note",""))}</p></div>')
    if d.get("additions"):
        body += f'<div class="card" style="margin-bottom:14px"><h3>Recommended add-ins</h3>{ref_table(d["additions"]["headers"], d["additions"]["rows"])}</div>'
    if d.get("meals"):
        body += f'<div class="card" style="margin-bottom:14px"><h3>Meals by time of day</h3>{ref_table(d["meals"]["headers"], d["meals"]["rows"])}</div>'
    notes = "".join(f"<li>{esc(n)}</li>" for n in d.get("notes", []))
    if notes:
        body += f'<ul class="tight">{notes}</ul>'
    return body


def layover_html(plan):
    lo = plan.get("content", {}).get("layover", {})
    if not lo:
        return ""
    body = f'<p class="sub" style="margin-bottom:12px">{esc(lo.get("intro",""))}</p>'
    if lo.get("schedule"):
        body += f'<div class="card" style="margin-bottom:14px">{ref_table(lo["schedule"]["headers"], lo["schedule"]["rows"])}</div>'
    notes = "".join(f"<li>{esc(n)}</li>" for n in lo.get("notes", []))
    if notes:
        body += f'<ul class="tight">{notes}</ul>'
    return body


def tips_html(plan):
    tips = plan.get("content", {}).get("tips", [])
    lis = "".join(f'<li><b>{esc(t[0])}</b> — {esc(t[1])}</li>' for t in tips)
    return f'<div class="card"><ul class="tight">{lis}</ul></div>'


def trip_facts_html(trip):
    m = trip["meta"]
    start = datetime.fromisoformat(m["start"]).date()
    end = datetime.fromisoformat(m["end"]).date()
    race = date(2027, 3, 7)
    cells = [
        ("Depart", start.strftime("%a %d %b")),
        ("Return home", end.strftime("%a %d %b")),
        ("Trip length", f'{(end-start).days + 1} <small>days</small>'),
        ("Race day", f'{race.strftime("%a %d %b")} <small>Tokyo Marathon</small>'),
    ]
    inner = "".join(f'<div class="fact"><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v in cells)
    return (f'<div class="eyebrow">{esc(m["title"])}</div>'
            f'<h2 style="font-size:26px;margin:6px 0 2px">Tokyo → Kyoto → Osaka → Niseko → Sapporo → Miyazaki → Okinawa</h2>'
            f'<p class="sub">{esc(m.get("note",""))}</p><div class="facts">{inner}</div>')


def gantt_html(trip):
    """A real Gantt chart — one row per leg, a bar spanning its date range, columns = days."""
    m = trip["meta"]
    start = datetime.fromisoformat(m["start"]).date()
    end = datetime.fromisoformat(m["end"]).date()
    total_days = (end - start).days + 1
    today = date.today()
    race_day = date(2027, 3, 7)

    head = "<td class='g-corner'></td>"
    for i in range(total_days):
        dt = start + pd.Timedelta(days=i)
        cls = "g-head"
        if dt == race_day: cls += " g-head-race"
        if dt == today: cls += " g-head-today"
        head += f'<td class="{cls}">{dt.day}<br>{dt.strftime("%a")[0]}</td>'
    rows = f"<tr>{head}</tr>"

    for li, leg in enumerate(trip["legs"]):
        color = PHASE_COLORS[li % len(PHASE_COLORS)]
        leg_dates = [datetime.fromisoformat(d["date"]).date() for d in leg["days"]]
        lo, hi = min(leg_dates), max(leg_dates)
        offset = (lo - start).days
        span = (hi - lo).days + 1
        after = total_days - offset - span
        label = f'<td class="g-leglabel">{esc(leg["name"])}</td>'
        pre = f'<td colspan="{offset}"></td>' if offset > 0 else ""
        title = f'{esc(leg["name"])}: {lo.strftime("%d %b")}–{hi.strftime("%d %b")}'
        is_race = any(d["tag"] == "race" for d in leg["days"])
        bar_cls = "g-bar g-bar-race" if is_race else "g-bar"
        bar_txt = esc(leg["name"]) if span >= 3 else ""
        bar = f'<td colspan="{span}" class="{bar_cls}" style="background:{color}" title="{title}">{bar_txt}</td>'
        post = f'<td colspan="{after}"></td>' if after > 0 else ""
        rows += f"<tr>{label}{pre}{bar}{post}</tr>"

    colgroup = '<colgroup><col style="width:150px">' + ''.join(f'<col style="width:22px">' for _ in range(total_days)) + '</colgroup>'
    return f'<div class="gantt-wrap"><table class="gantt">{colgroup}{rows}</table></div>'


def trip_legs_html(trip):
    out = ""
    for i, leg in enumerate(trip["legs"]):
        color = PHASE_COLORS[i % len(PHASE_COLORS)]
        blurb = f'<p class="sub" style="margin:2px 0 8px">{esc(leg["blurb"])}</p>' if leg.get("blurb") else ""
        rows = ""
        for dd in leg["days"]:
            dt = datetime.fromisoformat(dd["date"]).date()
            label, cls = TRIP_TAG.get(dd["tag"], ("Flexible", "t-tbd"))
            rows += (f'<div class="trip-day"><span class="dow">{dt.strftime("%a")}</span>'
                     f'<span class="dt">{dt.strftime("%d %b")}</span>'
                     f'<span class="chip {cls}">{esc(label)}</span>'
                     f'<span class="ttl"><b>{esc(dd["title"])}</b><span class="dtl">{esc(dd["detail"])}</span></span></div>')
        out += (f'<div class="phase-group"><div class="phase-bar">'
                f'<span class="phase-tag" style="background:{color}">{chr(65+i)}</span>'
                f'<h3>{esc(leg["name"])}</h3></div>{blurb}<div class="days">{rows}</div></div>')
    return out


def budget_html(trip):
    b = trip.get("budget")
    if not b:
        return ""
    body = f'<p class="sub" style="margin-bottom:12px">{esc(b.get("intro",""))}</p>'
    if b.get("tiers"):
        body += f'<div class="card" style="margin-bottom:14px"><h3>Tiers</h3>{ref_table(b["tiers"]["headers"], b["tiers"]["rows"])}</div>'
    if b.get("table"):
        body += f'<div class="card" style="margin-bottom:14px"><h3>Cost per category (per person)</h3>{ref_table(b["table"]["headers"], b["table"]["rows"])}</div>'
    if b.get("durations"):
        body += f'<div class="card" style="margin-bottom:14px"><h3>Total by trip length</h3>{ref_table(b["durations"]["headers"], b["durations"]["rows"])}</div>'
    notes = "".join(f"<li>{esc(n)}</li>" for n in b.get("notes", []))
    if notes:
        body += f'<ul class="tight">{notes}</ul>'
    return body


def render_trip(trip):
    st.markdown(STYLE + '<div class="sv">' + trip_facts_html(trip) +
                section("At a glance", "One row per leg — where we are, on which days.", gantt_html(trip)) +
                section("Itinerary", "Day-by-day detail for each leg.", trip_legs_html(trip)) +
                section("Budget", "Per-person cost estimate across 3 tiers and 2 trip lengths.", budget_html(trip)) +
                '</div>', unsafe_allow_html=True)


LEGEND = ('<div class="legend">'
          '<span><i class="chip t-easy" style="width:22px">&nbsp;</i> Easy / recovery</span>'
          '<span><i class="chip t-long" style="width:22px">&nbsp;</i> Long run</span>'
          '<span><i class="chip t-quality" style="width:22px">&nbsp;</i> Quality</span>'
          '<span><i class="chip t-race" style="width:22px">&nbsp;</i> Race</span>'
          '<span><span class="sdot" style="background:var(--good)"></span> done '
          '<span class="sdot" style="background:var(--warn)"></span> partial '
          '<span class="sdot" style="background:var(--accent)"></span> missed '
          '<span class="sdot" style="background:var(--pA)"></span> substituted '
          '<span class="sdot" style="background:var(--pD)"></span> replaced</span>'
          '<span class="mut">A substitution has to be <b>cardio</b> to cover a run — football, '
          'cycling, swimming all count; a gym/weights session doesn\'t (it\'s a different '
          'stimulus, and it\'s already scheduled separately as your S&amp;C).</span></div>')


# ---------------- Analytics ----------------

def gather_activities(progress):
    """Flatten every logged activity out of progress['days'], tagged with the plan day-type."""
    out = []
    for dt, d in progress.get("days", {}).items():
        for a in (d.get("activities") or []):
            if not a.get("distance_km"):
                continue
            out.append({**a, "date": dt, "day_type": d.get("type"), "session": d.get("session")})
    out.sort(key=lambda a: a["date"])
    return out


def _fmt_hms(secs):
    if not secs:
        return "—"
    secs = int(secs)
    h, rem = divmod(secs, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def analytics_headline_html(acts):
    if not acts:
        return '<p class="sub">No runs logged yet — connect Strava and hit refresh.</p>'
    total_km = sum(a["distance_km"] for a in acts)
    total_s = sum(a.get("moving_time_s") or 0 for a in acts)
    total_elev = sum(a.get("elev_gain_m") or 0 for a in acts)
    hrs = [a["avg_hr"] for a in acts if a.get("avg_hr")]
    avg_hr = sum(hrs) / len(hrs) if hrs else None
    avg_pace = (total_s / 60.0) / total_km if total_km > 0 else None
    cells = [
        ("Runs logged", str(len(acts))),
        ("Total distance", f'{total_km:.0f} km'),
        ("Total time", _fmt_hms(total_s)),
        ("Total elevation", f'{total_elev:.0f} m'),
        ("Avg pace", _fmt_hms(avg_pace * 60) + "/km" if avg_pace else "—"),
        ("Avg HR", f'{avg_hr:.0f} bpm' if avg_hr else "—"),
    ]
    return '<div class="stat-row">' + "".join(
        f'<div class="stat"><div class="k">{esc(k)}</div><div class="v">{esc(v)}</div></div>' for k, v in cells
    ) + '</div>'


def pace_trend_df(acts):
    rows = []
    for a in acts:
        if not a.get("pace_min_km") or a.get("day_type") == "rest":
            continue
        bucket = "Long" if a["day_type"] in ("long", "race") else ("Quality" if a["day_type"] in ("quality", "tt") else "Easy")
        rows.append({"date": a["date"], "Pace (min/km)": a["pace_min_km"], "Type": bucket})
    if not rows:
        return None
    df = pd.DataFrame(rows)
    return df.pivot_table(index="date", columns="Type", values="Pace (min/km)", aggfunc="mean")


def hr_trend_df(acts):
    rows = [{"date": a["date"], "Avg HR": a["avg_hr"]} for a in acts if a.get("avg_hr")]
    if len(rows) < 3:
        return None
    df = pd.DataFrame(rows).groupby("date").mean()
    return df


def acwr_series(plan, progress):
    """Acute:chronic workload ratio — 7-day load vs the 28-day daily average x7, per day."""
    days = progress.get("days", {})
    all_dates = sorted(d["date"] for wk in plan["weeks"] for d in wk["days"] if d["date"] <= date.today().isoformat())
    if len(all_dates) < 8:
        return None, None
    load = {dt: days.get(dt, {}).get("actual_km", 0) for dt in all_dates}
    s = pd.Series(load).sort_index()
    s.index = pd.to_datetime(s.index)
    acute = s.rolling(7, min_periods=1).sum()
    chronic = s.rolling(28, min_periods=7).mean() * 7
    ratio = (acute / chronic).replace([float("inf")], None).dropna()
    if ratio.empty:
        return None, None
    return ratio, ratio.iloc[-1]


def acwr_band_html(current):
    pct = max(0, min(100, (current / 2.0) * 100))
    if current < 0.8:
        status, color = "Undertraining a little slack", "var(--pC)"
    elif current <= 1.3:
        status, color = "Sweet spot", "var(--good)"
    elif current <= 1.5:
        status, color = "Elevated — keep an eye on it", "var(--pC)"
    else:
        status, color = "High spike — injury-risk zone", "var(--accent)"
    return (f'<div class="acwr-band"><div class="acwr-marker" style="left:{pct}%"></div></div>'
            f'<p class="sub"><b style="color:{color}">{current:.2f}</b> · {esc(status)} '
            f'<span class="mut">(0.8–1.3 is the commonly-cited safe zone)</span></p>')


def predict_race_time(progress):
    days = progress.get("days", {})
    candidates = []
    for dt, d in days.items():
        if d.get("type") not in ("tt", "race") or d.get("status") not in ("Done", "Partial"):
            continue
        for a in (d.get("activities") or []):
            dist, t = a.get("distance_km"), a.get("moving_time_s")
            if dist and t and dist > 1:
                candidates.append({"date": dt, "session": d.get("session", ""), "distance_km": dist,
                                    "time_s": t, "predicted_marathon_s": t * (42.195 / dist) ** 1.06})
    if not candidates:
        return None
    return min(candidates, key=lambda c: c["predicted_marathon_s"])


def predict_html(pred, goal_note):
    if not pred:
        return ('<p class="sub">No time-trial or race results logged yet — a prediction appears here once you '
                'log a 5K/10K/half checkpoint or race. In the meantime, see the Gates tab for planned checkpoints.</p>')
    m_s = pred["predicted_marathon_s"]
    mp_pace = _fmt_hms((m_s / 42.195))
    return (f'<div class="predict-card"><div><div class="predict-time">{_fmt_hms(m_s)}</div>'
            f'<div class="predict-meta">Predicted marathon time (Riegel formula)</div></div>'
            f'<div class="predict-meta">From {pred["distance_km"]:.1f} km in {_fmt_hms(pred["time_s"])} '
            f'on {pred["date"]} — {esc(pred["session"][:60])}<br>Implied MP: {mp_pace}/km<br>'
            f'{esc(goal_note)}</div></div>')


def calendar_heatmap_html(plan, progress):
    days_map = progress.get("days", {})
    today_iso = date.today().isoformat()
    all_days = [d for wk in plan["weeks"] for d in wk["days"] if d["date"] <= today_iso]
    if not all_days:
        return '<p class="sub">Nothing logged yet.</p>'
    max_km = max((days_map.get(d["date"], {}).get("actual_km", 0) for d in all_days), default=0) or 1
    cells = ""
    for d in all_days:
        km = days_map.get(d["date"], {}).get("actual_km", 0)
        if d["type"] == "rest" and km <= 0:
            bg = "var(--line)"
        else:
            ratio = min(1, km / max_km) if km > 0 else 0
            bg = "var(--line)" if ratio == 0 else f"color-mix(in srgb, var(--good) {round(20+ratio*80)}%, var(--line))"
        title = f'{d["date"]} — {km:.1f} km' if km else f'{d["date"]} — rest/no run'
        cells += f'<div class="hc" style="background:{bg}" title="{esc(title)}"></div>'
    return (f'<div class="heatmap-wrap"><div class="heatmap">{cells}</div>'
            f'<div class="heatmap-legend">Less <span class="hc" style="background:var(--line)"></span>'
            f'<span class="hc" style="background:color-mix(in srgb, var(--good) 40%, var(--line))"></span>'
            f'<span class="hc" style="background:color-mix(in srgb, var(--good) 70%, var(--line))"></span>'
            f'<span class="hc" style="background:color-mix(in srgb, var(--good) 100%, var(--line))"></span> More</div></div>')


DOW_ORDER = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def week_day_matrix_html(plan, progress):
    """Week (columns) x day-of-week (rows) distance matrix — a true grid, not a linear strip."""
    days_map = progress.get("days", {})
    today_iso = date.today().isoformat()
    weeks = [wk for wk in plan["weeks"] if wk["days"][0]["date"] <= today_iso]
    if not weeks:
        return '<p class="sub">Nothing logged yet.</p>'
    max_km = max((days_map.get(d["date"], {}).get("actual_km", 0) for wk in weeks for d in wk["days"]), default=0) or 1
    header = "<tr><td></td>" + "".join(f'<td class="mx-wk">{wk["week"]}</td>' for wk in weeks) + "</tr>"
    rows = ""
    for dow in DOW_ORDER:
        cells = f'<td class="mx-lbl">{dow}</td>'
        for wk in weeks:
            d = next((dd for dd in wk["days"] if dd["dow"] == dow), None)
            km = days_map.get(d["date"], {}).get("actual_km", 0) if d else 0
            ratio = min(1, km / max_km) if km > 0 else 0
            bg = "var(--line)" if ratio == 0 else f"color-mix(in srgb, var(--pB) {round(20+ratio*80)}%, var(--line))"
            title = f'Wk {wk["week"]} {dow} ({d["date"] if d else ""}) — {km:.1f} km' if d else ""
            cells += f'<td><div class="mx-cell" style="background:{bg}" title="{esc(title)}"></div></td>'
        rows += f"<tr>{cells}</tr>"
    return f'<div class="matrix-wrap"><table class="matrix">{header}{rows}</table></div>'


def dow_pace_html(acts):
    """Average pace by day-of-week — a one-row heat strip showing your fastest/slowest days."""
    from collections import defaultdict
    sums = defaultdict(list)
    for a in acts:
        if not a.get("pace_min_km"):
            continue
        dow = datetime.fromisoformat(a["date"]).strftime("%a")
        sums[dow].append(a["pace_min_km"])
    if not sums:
        return '<p class="sub">Not enough paced runs logged yet.</p>'
    paces = {k: sum(v) / len(v) for k, v in sums.items()}
    vals = list(paces.values())
    lo, hi = min(vals), max(vals)
    cells = ""
    for dow in DOW_ORDER:
        if dow not in paces:
            cells += f'<div class="dp-cell empty"><span>{dow}</span></div>'
            continue
        p = paces[dow]
        ratio = 1 - ((p - lo) / (hi - lo) if hi > lo else 0.5)  # faster => more saturated
        bg = f"color-mix(in srgb, var(--good) {round(25+ratio*75)}%, var(--line))"
        cells += (f'<div class="dp-cell" style="background:{bg}" title="{esc(dow)}: {_fmt_hms(p*60)}/km">'
                  f'<span>{dow}</span><b>{_fmt_hms(p*60)}</b></div>')
    return f'<div class="dp-row">{cells}</div>'


def render_analytics(plan, progress):
    acts = gather_activities(progress)
    st.markdown(STYLE + '<div class="sv">' +
                section("Headline stats", "Everything logged so far this build.", analytics_headline_html(acts))
                + "</div>", unsafe_allow_html=True)

    st.markdown(STYLE + '<div class="sv"><div class="sec"><div class="sec-head"><h2>Pace trend</h2>'
                '<p class="sub">Logged pace by session type over time.</p></div></div></div>', unsafe_allow_html=True)
    pdf = pace_trend_df(acts)
    if pdf is not None and not pdf.empty:
        st.line_chart(pdf, height=260)
    else:
        st.caption("Not enough paced runs logged yet.")

    st.markdown(STYLE + '<div class="sv"><div class="sec"><div class="sec-head"><h2>Heart rate trend</h2>'
                '<p class="sub">Average HR per run — falling HR at the same pace is a fitness signal.</p></div></div></div>',
                unsafe_allow_html=True)
    hdf = hr_trend_df(acts)
    if hdf is not None:
        st.line_chart(hdf, height=220, color=["#ce2e3b"])
    else:
        st.caption("Not enough heart-rate data logged yet (needs a HR strap/watch on Strava).")

    ratio_series, current_ratio = acwr_series(plan, progress)
    st.markdown(STYLE + '<div class="sv">' +
                section("Training load (ACWR)", "Acute (7-day) vs chronic (28-day) load ratio.",
                        acwr_band_html(current_ratio) if current_ratio is not None else
                        '<p class="sub">Not enough logged history yet — needs a few weeks of runs.</p>')
                + "</div>", unsafe_allow_html=True)
    if ratio_series is not None:
        st.line_chart(ratio_series.rename("ACWR"), height=200)

    st.markdown(STYLE + '<div class="sv">' +
                section("Race-time prediction", "Riegel formula from your best logged checkpoint/race effort.",
                        predict_html(predict_race_time(progress), plan["meta"].get("goal_note", "")))
                + "</div>", unsafe_allow_html=True)

    st.markdown(STYLE + '<div class="sv">' +
                section("Consistency by block",
                        "Each phase judged on its own sessions — a pooled lifetime figure "
                        "lets a sparse opening block bury everything that follows.",
                        blocks_html(plan, progress.get("weeks", {}))) + "</div>",
                unsafe_allow_html=True)

    st.markdown(STYLE + '<div class="sv">' +
                section("Consistency heatmap", "Every day of the plan so far — darker = more distance.",
                        calendar_heatmap_html(plan, progress)) + "</div>", unsafe_allow_html=True)

    st.markdown(STYLE + '<div class="sv">' +
                section("Week × day-of-week matrix", "Same data, laid out as a true grid — spot which weekday slips first.",
                        week_day_matrix_html(plan, progress)) + "</div>", unsafe_allow_html=True)

    st.markdown(STYLE + '<div class="sv">' +
                section("Pace by day of week", "Where you're fastest/slowest across the week.",
                        dow_pace_html(acts)) + "</div>", unsafe_allow_html=True)

    st.markdown(STYLE + '<div class="sv"><div class="sec"><div class="sec-head"><h2>Route map</h2>'
                '<p class="sub">Every logged run with GPS, plotted together — start/finish points are trimmed '
                'off each route before it\'s ever stored, so home isn\'t pinpointed.</p></div></div></div>',
                unsafe_allow_html=True)
    paths = [{"path": [[lng, lat] for lat, lng in a["route"]], "name": a.get("name", "")}
             for a in acts if a.get("route") and len(a["route"]) > 1]
    if paths:
        import pydeck as pdk
        all_lats = [p[1] for path in paths for p in path["path"]]
        all_lngs = [p[0] for path in paths for p in path["path"]]
        view = pdk.ViewState(latitude=sum(all_lats) / len(all_lats), longitude=sum(all_lngs) / len(all_lngs), zoom=10)
        layer = pdk.Layer("PathLayer", data=paths, get_path="path", get_color=[206, 46, 59, 160],
                           width_min_pixels=2, pickable=True)
        st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view, map_style=None,
                                  tooltip={"text": "{name}"}))
    else:
        st.caption("No GPS routes logged yet — these appear automatically once Strava activities include location data "
                   "(short runs under ~1-2 km are skipped so trimming stays meaningful).")


AUTO_SYNC_MIN_INTERVAL_MIN = 8  # just under the 10-min auto-reload cadence


def maybe_auto_sync(runner_id, progress):
    """Silently sync from Strava on page load. Throttled two ways so repeated reruns and the
    10-min auto-reload don't hammer Strava's API rate limit (100 req/15min): once per browser
    session (session_state — a full page reload starts a new session, so this mainly guards
    against redundant reruns within one load), and never more than once every ~8 min based on
    the last actual sync time. Persists via GitHub if GH_PAT is set, same as the manual button;
    fails silently since this is a background action, not something the user asked for directly."""
    session_key = f"_auto_synced_{runner_id}"
    if st.session_state.get(session_key):
        return progress
    st.session_state[session_key] = True

    last_sync = progress.get("last_sync")
    if last_sync:
        try:
            last_dt = datetime.fromisoformat(last_sync)
            now = datetime.now(last_dt.tzinfo) if last_dt.tzinfo else datetime.now()
            if (now - last_dt).total_seconds() / 60 < AUTO_SYNC_MIN_INTERVAL_MIN:
                return progress
        except Exception:
            pass
    try:
        res = refresh_runner(runner_id)
    except Exception:
        return progress
    if res is None:
        return progress
    commit_progress_to_github(runner_id, res)
    return res


# ---------------- TODAY view ----------------
# Added 18 Nov 2026, asked for explicitly: open the app on the phone and see what has to
# happen TODAY, with the run and the gym as the two things you tap into. Everything that
# was here before is still here, one tap further down, because the reference material is
# what you read on a laptop on a Sunday and not what you need at 6 a.m. on a Tuesday.
#
# The split is read straight out of the session string rather than from a new field: the
# plan generator already writes "Easy 12 km  +BJJ (drills only)  +GYM G1-G6  +BAR posture"
# with a double-space-plus separator, so the first segment IS the run and the rest ARE the
# add-ons. No plan data had to change for this.
DOW_FULL = {"Mon": "Monday", "Tue": "Tuesday", "Wed": "Wednesday", "Thu": "Thursday",
            "Fri": "Friday", "Sat": "Saturday", "Sun": "Sunday"}
# Add-on prefixes that count as strength/mobility/rehab work for the gym tile. BJJ is
# deliberately absent: it is a martial art, not strength work, and folding it in would
# have the gym tile claim a session it does not own.
GYM_TOKENS = ("GYM", "BAR", "S&C", "M1", "M2", "M3", "R1", "MOBILITY")


# Split on whitespace followed by a plus that is JOINED to its word: "  +GYM G1-G6" and
# the single-spaced " +R1 isometrics" the generator also emits both break here, while
# "Easy 8 km + 6x20s strides" does not, because that plus has a space after it. That one
# distinction is the whole difference between an add-on and a run description.
_ADDON_SPLIT = re.compile(r"\s+\+(?=\S)")


def split_session(sess):
    """(run_text, [add-ons]) for a day's session string."""
    parts = [x.strip() for x in _ADDON_SPLIT.split(sess)]
    return parts[0].strip(), [x for x in parts[1:] if x]


def today_slot(plan):
    """(week_dict, day_dict) for today, or (None, None) if today is outside the plan."""
    iso = date.today().isoformat()
    for wk in plan["weeks"]:
        for d in wk["days"]:
            if d["date"] == iso:
                return wk, d
    return None, None


def gym_addons(day):
    """The add-ons that are strength, mobility or rehab work, in the authored order."""
    if not day:
        return []
    _, addons = split_session(day["session"])
    return [a for a in addons if a.upper().startswith(GYM_TOKENS)]


def other_addons(day):
    """Add-ons that are neither the run nor gym work - BJJ, mostly."""
    if not day:
        return []
    _, addons = split_session(day["session"])
    gym = set(gym_addons(day))
    return [a for a in addons if a not in gym]


def _ladder_row(plan, week_no):
    """This week's row out of the load ladder, if the runner has one."""
    for blk in plan.get("content", {}).get("strength", {}).get("blocks", []):
        if "ladder" in blk["title"].lower():
            for row in blk["rows"]:
                if str(row[0]).replace("Wk", "").strip() == str(week_no):
                    return blk["headers"], row
    return None, None


def _rows_with_codes(plan, codes, block_hint):
    """Rows from a named strength block whose first cell carries one of these codes."""
    out = []
    for blk in plan.get("content", {}).get("strength", {}).get("blocks", []):
        if block_hint not in blk["title"].lower():
            continue
        picked = [r for r in blk["rows"] if any("(%s)" % c in r[0] for c in codes)]
        if picked:
            out.append((blk["title"], blk["headers"], picked))
    return out


def _bar_items(plan, dow, role_override=None):
    """Every bar exercise for this day, one per item, warm-up and core included.

    Reads content["bar"], which is per-exercise, rather than the prose the reference table
    shows. "Pull-ups 4x5, full hang - chin-ups 2x4 - inverted rows 3x12" is four exercises
    hiding inside one sentence; at 6 a.m. you want four lines."""
    bar = plan.get("content", {}).get("bar")
    if not bar:
        return []
    day = (bar.get("days") or {}).get(dow)
    if not day:
        return []
    # A one-off swap (BAR_SWAP in the plan) renames the session on the day itself, so the
    # checklist follows the SESSION TEXT rather than the weekday. Otherwise the day would
    # say "+BAR push" and then list Wednesday's pull-ups underneath it.
    if role_override:
        # Match on the word anywhere in the role: the labels read "PRIMARY push" and
        # "Posture · 8 min", so startswith finds neither.
        want = role_override.lower()
        for d2 in (bar.get("days") or {}).values():
            if want in d2.get("role", "").lower():
                day = d2
                break
    # Flattening the prose exposed a duplication that was invisible before: Friday's
    # "posture" session is largely the warm-up again, so the list read scapular pull-ups
    # 10, then scapular pull-ups 2 x 10, four lines later. Where the day's own session
    # repeats a warm-up movement, the session's version wins and the warm-up line goes -
    # it is the heavier dose and it is the one that counts.
    own = {e.lower() for e, _d, _c in day.get("rows", [])}
    out = [("Bar \u00b7 warm-up", e, d, c) for e, d, c in bar.get("warmup", [])
           if e.lower() not in own]
    label = "Bar \u00b7 %s" % day.get("role", dow)
    out += [(label, e, d, c) for e, d, c in day.get("rows", [])]
    if day.get("core"):
        out += [("Core \u00b7 8 min", e, d, c) for e, d, c in bar.get("core", [])]
    return out


def today_hero_html(plan, day, wk, pd_):
    """The card at the very top: what today is, and whether it is already done."""
    if not day:
        return ('<div class="today"><div class="when"><span class="dayname">Today</span></div>'
                '<p class="headline">Today sits outside the plan window.</p></div>')
    run_txt, _ = split_session(day["session"])
    label = TYPE_LABEL.get(day["type"], day["type"].title())
    cls = TYPE_CLASS.get(day["type"], "t-easy")
    km = '<span class="km">%g km</span> \u00b7 ' % day["target_km"] if day.get("target_km") else ""
    actual, pace = pd_.get("actual_km", 0), pd_.get("pace_str")
    done = ('<div class="done">\u2713 Done \u2014 %.1f km%s</div>'
            % (actual, (" at " + pace + "/km") if pace else "")) if actual else ""
    return ('<div class="today"><div class="when">'
            '<span class="dayname">%s</span>'
            '<span class="chip type-chip %s">%s</span>'
            '<span class="meta">Wk %s \u00b7 %s</span></div>'
            '<p class="headline">%s%s</p>%s</div>'
            % (esc(DOW_FULL.get(day["dow"], day["dow"])), cls, esc(label),
               wk["week"], esc(wk["phase"]), km, esc(run_txt), done))


def today_tiles_html(plan, day, pd_, runner_id):
    """The two primary tiles, and they ARE the buttons.

    Each tile is an <a> carrying a query param, which is the only way a Streamlit page
    can make an arbitrary HTML card tappable - st.button draws its own box and cannot
    hold a card's worth of content. target="_self" keeps it in the same tab, and the
    param change reruns the script, which is what switches the view."""
    if not day:
        return ""
    run_txt, _ = split_session(day["session"])
    gym = gym_addons(day)
    rest = day["type"] == "rest" or not day.get("target_km")
    actual = pd_.get("actual_km", 0)
    if rest:
        run_big, run_note, run_cls = "Rest", "No running today", "tile run off"
    else:
        run_big = "%g km" % day["target_km"]
        run_note = run_txt.split("\u2014")[0].split(" w/ ")[0].strip()[:52]
        run_cls = "tile run"
        if actual:
            run_note = "Done \u2014 %.1f km logged" % actual
        if day.get("shoe"):
            run_note += " \u00b7 \U0001f45f %s" % day["shoe"]
    n_steps = len(run_steps(plan, day, wk_of(plan, day)))
    run_cnt = "%d step%s" % (n_steps, "" if n_steps == 1 else "s")
    if gym:
        gym_big = " \u00b7 ".join(a.split("(")[0].split("\u2014")[0].strip() for a in gym[:2])
        n_items = len(gym_checklist(plan, day, wk_of(plan, day)))
        gym_note = "%d exercise%s" % (n_items, "" if n_items == 1 else "s")
        gym_cls, gym_cnt = "tile gym", "%d block%s" % (len(gym), "" if len(gym) == 1 else "s")
    else:
        gym_big, gym_note, gym_cls, gym_cnt = "None", "Nothing scheduled", "tile gym off", ""
    return ('<div class="tiles">'
            '<a class="%s" href="?v=%s:run" target="_self">'
            '<div class="tile-top"><span class="ico">\U0001f3c3</span>'
            '<span class="lbl">Run</span><span class="cnt">%s</span></div>'
            '<div class="big">%s</div><div class="note">%s</div>'
            '<div class="go">Open \u203a</div></a>'
            '<a class="%s" href="?v=%s:gym" target="_self">'
            '<div class="tile-top"><span class="ico">\U0001f3cb\ufe0f</span>'
            '<span class="lbl">Gym</span><span class="cnt">%s</span></div>'
            '<div class="big">%s</div><div class="note">%s</div>'
            '<div class="go">Open \u203a</div></a>'
            '</div>' % (run_cls, runner_id, esc(run_cnt), esc(run_big), esc(run_note),
                        gym_cls, runner_id, esc(gym_cnt), esc(gym_big), esc(gym_note)))


def wk_of(plan, day):
    """The week dict a given day belongs to."""
    for wk in plan["weeks"]:
        if day in wk["days"]:
            return wk
    return plan["weeks"][0]


def step_html(n, title, detail, tone=""):
    """One numbered step. The number is the point: these are done in order."""
    d = '<div class="s-detail">%s</div>' % detail if detail else ""
    return ('<div class="step %s"><div class="s-num">%s</div>'
            '<div class="s-body"><div class="s-title">%s</div>%s</div></div>'
            % (tone, n, title, d))


# How a structured session writes its own parts, e.g.
#   "Threshold: 4x1.5 km @ 3:50/km, 75s jog  w/u 3.5 km  jogs 1.0 km  c/d 1.2 km"
_WU = re.compile(r"w/u\s+([\d.]+)\s*km")
_CD = re.compile(r"c/d\s+([\d.]+)\s*km")
_JOGS = re.compile(r"jogs\s+([\d.]+)\s*km")


def run_steps(plan, day, wk):
    """Every part of today's run, in the order it happens.

    A quality session already states its own warm-up, recovery jogs and cool-down, so
    those become their own steps instead of being buried in one long sentence. An easy
    run is honestly one step and is not padded out to look like more."""
    if not day or (day["type"] == "rest" and not day.get("target_km")):
        return []
    run_txt, _ = split_session(day["session"])
    head = run_txt.split("\u00b7 w/u")[0].strip()
    wu = _WU.search(run_txt)
    cd = _CD.search(run_txt)
    jogs = _JOGS.search(run_txt)
    steps = []
    # Before you go. The shoe is here and not in a footnote because the rotation only
    # works if the right pair goes on, and the race shoe days are deliberate.
    pre = []
    if day.get("shoe"):
        pre.append("\U0001f45f <b>%s</b>" % esc(day["shoe"]))
    mins = (day.get("target_km") or 0) * 5.5
    if mins >= 90:
        pre.append("Weigh in naked before and after, and note what you drink \u2014 "
                   "sweat loss (L) = kg lost + litres drunk")
        pre.append("Carry fluid: ~700-900 ml/hr, and start fuelling at 40-45 min, "
                   "not when you feel empty")
    elif mins >= 75:
        pre.append("One feed around 45 min; water is enough under 75 min")
    if day["type"] in ("quality", "race"):
        pre.append("M1/M2 ankle mobility first \u2014 the warm-up is not a substitute for it")
    steps.append(("Before you go", "<br>".join(pre) if pre else
                  "Nothing to carry. Water only."))
    if wu:
        steps.append(("Warm-up \u2014 %s km" % wu.group(1),
                      "Easy, 5:00-5:35/km. Finish with 4\u00d7100 m strides if the "
                      "session has reps."))
    steps.append(("The session" if wu else "The run", esc(head)))
    if jogs:
        steps.append(("Recovery jogs \u2014 %s km total" % jogs.group(1),
                      "One after every rep, the last one included. Keep jogging; "
                      "standing still is not the prescription."))
    if cd:
        steps.append(("Cool-down \u2014 %s km" % cd.group(1),
                      "Easy. This is where a niggle tells you the truth about the session."))
    after = ["Carbs plus 20-30 g protein within the hour"]
    if mins >= 75:
        after.append("Replace ~1.25-1.5\u00d7 the fluid lost, with salt in it")
    if day["type"] in ("quality", "long", "race"):
        after.append("R1 isometric calf holds \u2014 5 \u00d7 45 s per leg")
    steps.append(("After", "<br>".join(after)))
    return steps


def gym_checklist(plan, day, wk):
    """Every single exercise today, flattened out of the blocks the add-ons name.

    Returns (block_label, exercise, dose, cue) tuples. Flat and complete on purpose:
    the tables were accurate but you had to assemble the day yourself from four of
    them, which is exactly the work this is meant to remove."""
    gym = gym_addons(day) if day else []
    if not gym:
        return []
    tokens = " ".join(gym).upper()
    out, seen = [], set()
    for codes, hint, label in (
            (["G1", "G2", "G3", "G4", "G5", "G6"], "heavy slow resistance", "Gym"),
            (["M1", "M2", "M3"], "mobility", "Mobility"),
            (["R1", "R3", "R4", "R5"], "daily", "Ankle rehab")):
        if not any(c in tokens for c in codes):
            continue
        for _title, _hdrs, rows in _rows_with_codes(plan, codes, hint):
            for r in rows:
                if r[0] in seen:
                    continue
                seen.add(r[0])
                out.append((label, r[0], r[1], r[2] if len(r) > 2 else ""))
    if "BAR" in tokens:
        # "+BAR push" on a Wednesday is a deliberate one-off swap; take the word after
        # BAR as the session to run, not the weekday.
        m = re.search(r"BAR\s+(\w+)", tokens)
        out += _bar_items(plan, day["dow"], m.group(1) if m else None)
    if not out:
        sc = plan.get("content", {}).get("strength", {})
        for blk in sc.get("blocks", []):
            nums = [int(x) for x in re.findall(r"\d+", blk["title"])]
            if len(nums) == 2 and nums[0] <= wk["week"] <= nums[1]:
                for r in blk["rows"]:
                    out.append(("S&C", r[0], r[1], r[2] if len(r) > 2 else ""))
    return out


def run_detail_html(plan, day, wk, pd_):
    """Today's run, every part of it, in the order it happens."""
    if not day:
        return '<div class="restday"><div class="big">\U0001f4c5</div>Today is outside the plan.</div>'
    oth = other_addons(day)
    extra = "".join('<div class="addon"><span class="bul">+</span><span>%s</span></div>' % esc(a)
                    for a in oth)
    if day["type"] == "rest" and not day.get("target_km"):
        out = ('<div class="restday"><div class="big">\U0001f6cf\ufe0f</div>'
               '<b>Rest day.</b><br>No run today \u2014 and a rest day is a session, '
               'not a gap.</div>')
        return out + ('<div class="detail"><h3>Still on today</h3>%s</div>' % extra if extra else "")
    run_txt, _ = split_session(day["session"])
    actual, pace = pd_.get("actual_km", 0), pd_.get("pace_str")
    label = TYPE_LABEL.get(day["type"], day["type"].title())
    head = ('<div class="vhead"><div class="vtitle">\U0001f3c3 Today\u2019s run</div>'
            '<div class="vmeta">%s \u00b7 <b>%g km</b> \u00b7 wk %s</div>%s</div>'
            % (esc(label), day["target_km"], wk["week"],
               ('<div class="done">\u2713 Logged \u2014 %.1f km%s</div>'
                % (actual, (" at " + pace + "/km") if pace else "")) if actual else ""))
    # Reminders go above the steps, not below: they are errands with deadlines and the
    # whole reason they exist is to be read before the day runs away.
    rem = "".join('<div class="addon"><span class="bul">!</span><span>%s</span></div>' % esc(r)
                  for r in day.get("reminders", []))
    body = head + ('<div class="detail warn"><h3>\u26a0\ufe0f Read this first</h3>%s</div>' % rem
                   if rem else "")
    steps = run_steps(plan, day, wk)
    body += "".join(step_html(i + 1, esc(t) if "<" not in t else t, d)
                    for i, (t, d) in enumerate(steps))
    if oth:
        body += ('<div class="detail"><h3>\U0001f94b Also on today \u2014 not the run</h3>%s</div>'
                 % extra)
    pz = plan.get("content", {}).get("paces", {})
    if pz.get("rows"):
        body += ('<details class="drop"><summary>\U0001f3af Pace zones</summary>%s</details>'
                 % ref_table(pz["headers"], pz["rows"]))
    others = "".join(
        '<div class="addon"><span class="bul" style="color:var(--faint);'
        'font-family:var(--font-mono)">%s</span><span>%s</span></div>'
        % (esc(d["dow"]), esc(split_session(d["session"])[0]))
        for d in wk["days"] if d["date"] != day["date"])
    body += ('<details class="drop"><summary>\U0001f4c6 Rest of week %s</summary>%s</details>'
             % (wk["week"], others))
    return body


def gym_detail_html(plan, day, wk):
    """Today's strength work as a checklist: every exercise, its dose, its cue.

    Grouped by block and numbered straight through, because the question being answered
    is "what do I do next", not "which table is this in"."""
    items = gym_checklist(plan, day, wk) if day else []
    if not items:
        return ('<div class="restday"><div class="big">\U0001f6cb\ufe0f</div>'
                '<b>No strength work today.</b><br>Nothing is scheduled \u2014 '
                'don\u2019t invent any.</div>')
    gym = gym_addons(day)
    body = ('<div class="vhead"><div class="vtitle">\U0001f3cb\ufe0f Today\u2019s gym</div>'
            '<div class="vmeta">%s \u00b7 %d exercise%s \u00b7 wk %s</div></div>'
            % (esc(day["dow"]), len(items), "" if len(items) == 1 else "s", wk["week"]))
    # This week's loads first. It is the only thing on the page that changes week to
    # week, and getting it wrong is the difference between progressing and marking time.
    if any(c in " ".join(gym).upper() for c in ("GYM", "G1")):
        hdrs, row = _ladder_row(plan, wk["week"])
        if row:
            vals = "".join('<span>%s<small>%s</small></span>' % (esc(str(v)), esc(h))
                           for h, v in zip(hdrs[1:], row[1:]))
            body += ('<div class="ladder"><div class="lbl">Week %s loads \u2014 '
                     'today\u2019s numbers</div><div class="vals">%s</div></div>'
                     % (wk["week"], vals))
    n, group = 0, None
    for blk, ex, dose, cue in items:
        if blk != group:
            group = blk
            body += '<div class="grp">%s</div>' % esc(blk)
        n += 1
        title = esc(ex) + (' <span class="dose">%s</span>' % esc(dose) if dose else "")
        body += step_html(n, title, esc(cue))
    return body


def standing_html(plan, progress):
    """Two numbers that answer "is this going to plan" without reading anything else:
    whether the load is in a safe place right now, and what the logged efforts say the
    race is currently worth. Both already exist under Analytics — they are repeated
    here because they are the only two analytics figures that are actionable TODAY."""
    _, ratio = acwr_series(plan, progress)
    acwr = (acwr_band_html(ratio) if ratio is not None
            else '<p class="sub">Not enough logged history yet.</p>')
    pred = predict_html(predict_race_time(progress), plan["meta"].get("goal_note", ""))
    return ('<div class="grid2">'
            f'<div><h3>Training load (ACWR)</h3>{acwr}</div>'
            f'<div><h3>Projected finish</h3>{pred}</div>'
            '</div>')


def render_runner(runner_id):
    plan = load_json(f"plan_{runner_id}.json")
    if not plan:
        st.error(f"No plan for {runner_id} — run plan/plan_generator.py."); return
    progress = load_json(f"progress_{runner_id}.json",
                         {"days": {}, "weeks": {}, "last_sync": None, "tracker": None})
    progress = maybe_auto_sync(runner_id, progress)
    wk_rows = progress.get("weeks", {})
    content = plan.get("content", {})
    today = date.today()
    cur = next((wk["week"] for wk in plan["weeks"]
                if datetime.fromisoformat(wk["start"]).date() <= today
                <= datetime.fromisoformat(wk["start"]).date() + pd.Timedelta(days=6)), 1)

    # ---- TODAY FIRST. The phone opens on this, so nothing else gets to go above it:
    # not the Strava row, not the progress rings. Both are still here, further down.
    twk, tday = today_slot(plan)
    tpd = (progress.get("days", {}) or {}).get(tday["date"], {}) if tday else {}
    # The view lives in the URL rather than in session_state, because that is what lets
    # the tiles themselves be the buttons: an <a href="?v=cav:run"> can wrap a whole card,
    # and st.button cannot. "?v=" is also a back link, and the browser's own back button
    # starts working as a result, which it never did with tab state.
    view = ""
    try:
        raw = st.query_params.get("v", "")
        if raw and ":" in raw:
            who, what = raw.split(":", 1)
            if who == runner_id and what in ("run", "gym"):
                view = what
    except Exception:
        view = ""

    # Run and gym are full-screen detail views rather than another tab, because the whole
    # point is one job per screen: what to do, in the order it happens, nothing else.
    if view in ("run", "gym"):
        detail = (run_detail_html(plan, tday, twk, tpd) if view == "run"
                  else gym_detail_html(plan, tday, twk))
        st.markdown(STYLE + '<div class="sv">'
                    '<a class="back" href="?" target="_self">\u2039\u2002Today</a>'
                    + detail +
                    '<a class="back bottom" href="?" target="_self">\u2039\u2002Today</a>'
                    "</div>", unsafe_allow_html=True)
        return

    # ---- A HOME VIEW AND A MENU, 1 Jan 2027. ----------------------------------
    # Everything used to be on one scroll. That was right for the eleven reference
    # cards as a set and wrong for the page as a whole: the things you open the
    # dashboard TO FIND OUT - what am I running today, what's left this week, is the
    # load safe, am I still on for 2:48 - sat above a kilometre of material you read
    # once a month. Home now carries only those, and the rest is behind the menu.
    sec = current_section()
    content_has = {"diet": bool(content.get("diet")), "warmup": bool(content.get("warmup")),
                   "layover": bool(content.get("layover")), "majors": bool(content.get("majors"))}

    if sec == "today":
        st.markdown(STYLE + '<div class="sv">' +
                    today_hero_html(plan, tday, twk, tpd) +
                    today_tiles_html(plan, tday, tpd, runner_id) + "</div>",
                    unsafe_allow_html=True)

        banner = f'<div class="banner">{esc(content["banner"])}</div>' if content.get("banner") else ""
        st.markdown(STYLE + '<div class="sv">' +
                    celebration_html(plan, progress, include_todo=False) + banner +
                    facts_html(plan, wk_rows) +
                    glam_row_html(plan, progress, cur) +
                    blocks_strip_html(plan, wk_rows) + "</div>", unsafe_allow_html=True)

        # This week beside where you stand. Those are the two remaining questions a
        # morning actually raises, and they fit side by side now the page is full width.
        wcol, scol = st.columns([1.35, 1], gap="medium")
        with wcol:
            st.markdown(STYLE + '<div class="sv">' +
                        panel(f"This week — week {cur} of {len(plan['weeks'])}",
                              "What is left between now and Sunday.",
                              this_week_html(plan, progress, cur), height=560) +
                        "</div>", unsafe_allow_html=True)
        with scol:
            st.markdown(STYLE + '<div class="sv">' +
                        panel("Where you stand",
                              "The only two analytics figures you'd act on today.",
                              standing_html(plan, progress), height=560) +
                        "</div>", unsafe_allow_html=True)

        # Charts are Streamlit's own elements, not HTML, so they cannot live inside a
        # card. Full width underneath suits a 33-week bar chart anyway.
        st.markdown(STYLE + '<div class="sv"><div class="sec"><div class="sec-head">'
                    '<h2>Weekly volume</h2><p class="sub">Planned vs actual (Strava) — '
                    'the whole build in one line.</p></div></div></div>', unsafe_allow_html=True)
        if wk_rows:
            rows = [{"Week": wk["week"], "Planned": wk["target_km"],
                     "Actual": wk_rows.get(str(wk["week"]), {}).get("actual_km", 0)}
                    for wk in plan["weeks"]]
            st.bar_chart(pd.DataFrame(rows).set_index("Week"),
                         color=["#6aa6e8", "#34d3a6"], height=240)
        else:
            st.caption("No synced weeks yet.")

        # Strava controls, last. Something you press occasionally, not something you
        # need in front of you every morning — but it belongs with the data it refreshes,
        # so it stays on the home view rather than moving to the menu.
        a, b = st.columns([3, 1])
        a.caption(f"Last Strava sync: {progress.get('last_sync') or 'never — connect Strava or hit refresh'}")
        if b.button("Refresh from Strava", key=f"r_{runner_id}", use_container_width=True):
            try:
                with st.spinner("Pulling from Strava…"):
                    res = refresh_runner(runner_id)
                if res is None:
                    st.warning("No Strava creds for this runner (see README).")
                else:
                    saved, err = commit_progress_to_github(runner_id, res)
                    if saved:
                        st.success("Synced and saved!")
                    else:
                        st.success("Synced!")
                        st.caption(f"⚠ Not saved permanently ({err}) — this'll be overwritten by the "
                                   f"next redeploy. Add a GH_PAT secret to persist manual refreshes.")
                    st.rerun()
            except Exception as e:
                st.error(f"Sync failed: {e}")
        return

    if sec == "plan":
        # The plan gets the whole screen and scrolls with the page rather than inside a
        # card: it is a table you read down, and a scroll box within a scroll is misery.
        st.markdown(page_head("The 33-week plan",
                              "Grouped by phase — open any week for the day-by-day. "
                              "This week is open already."), unsafe_allow_html=True)
        st.markdown(STYLE + '<div class="sv">' + LEGEND +
                    weeks_html(plan, progress, cur) + "</div>", unsafe_allow_html=True)
        return

    if sec == "load":
        st.markdown(page_head("Analytics",
                              "Everything logged so far, and what it implies."),
                    unsafe_allow_html=True)
        render_analytics(plan, progress)
        return

    if sec == "paces":
        st.markdown(page_head("Paces & gates",
                              "The numbers every session is prescribed against, and the "
                              "checkpoints that confirm they are still the right numbers."),
                    unsafe_allow_html=True)
        render_cards([
            ("Pace zones",
             f'Anchored on {plan["meta"]["goal"]} (MP {plan["meta"]["mp_per_km"]}/km).',
             paces_html(plan), 700),
            ("Decision gates", "Checkpoints that confirm the plan is on track.",
             gates_html(plan), 700),
        ])
        return

    if sec == "training":
        st.markdown(page_head("Training & gym",
                              "Why the plan is shaped the way it is, and what happens "
                              "away from the road."), unsafe_allow_html=True)
        cards = [("The approach", "Why the plan is shaped the way it is.",
                  approach_html(plan), 620),
                 ("Strength & conditioning", "", strength_html(plan), 620)]
        if content_has["warmup"]:
            cards.append(("Pre-gym warm-up", "Every session, before anything else — ~8 minutes.",
                          warmup_html(plan), 620))
        render_cards(cards)
        return

    if sec == "fuel":
        st.markdown(page_head("Fuel, diet & kit",
                              "Fuelling, sweat rates, the surplus, and what goes on your feet."),
                    unsafe_allow_html=True)
        cards = [("Fuelling & sweat", "Carbohydrate, fluid and sodium, by session.",
                  fuel_html(plan), 620)]
        # An empty card is worse than a missing one: it says the data should be there.
        if shoes_html(plan):
            cards.append(("Shoe rotation", "What each pair is for, and how far it has gone.",
                          shoes_html(plan), 620))
        if content_has["diet"]:
            cards.append(("Diet plan — building a surplus",
                          "Meals, add-ins and targets to gain weight safely as volume climbs.",
                          diet_html(plan), 620))
        render_cards(cards)
        return

    if sec == "majors":
        st.markdown(page_head("Six Star Majors",
                              "The long game — and most of it is bought with a time, "
                              "not won in a lottery."), unsafe_allow_html=True)
        if content_has["majors"]:
            st.markdown(STYLE + '<div class="sv">' + majors_html(plan) + "</div>",
                        unsafe_allow_html=True)
        else:
            st.caption("No Majors plan for this runner.")
        return

    # ref
    st.markdown(page_head("Tips & research",
                          "The material behind the plan, and the small things that "
                          "are easy to forget."), unsafe_allow_html=True)
    cards = [("Tips", "", tips_html(plan), 620),
             ("Research & rationale",
              "Why the plan is shaped this way, and what we've looked at.",
              research_html(plan), 620)]
    if content_has["layover"]:
        cards.append(("Beijing layover — long run + city",
                      "17 Aug, 04:00-18:50 connecting through Beijing (PEK) to Seoul.",
                      layover_html(plan), 620))
    render_cards(cards)


# ---------------- page ----------------
st.markdown(CHROME, unsafe_allow_html=True)

# The menu is rendered once, at page level, not inside each runner tab — the section
# is an axis of its own, crossed with whichever runner's tab is open, so switching
# runner keeps you on the section you were reading.
_sec = current_section()
with st.sidebar:
    st.markdown('<div class="mast" style="margin-bottom:14px">'
                '<span class="m1" style="font-size:26px">Tokyo 2027</span></div>'
                + nav_html(_sec), unsafe_allow_html=True)
    st.markdown('<p class="navnote">The section stays put when you switch runner. '
                'Every section has its own URL, so the back button works.</p>',
                unsafe_allow_html=True)

st.markdown('<div class="mast"><span class="m1">Tokyo Marathon 2027</span>'
            '<span class="m2">Team dashboard</span></div><hr class="mast-rule">',
            unsafe_allow_html=True)
runners = load_json("runners.json", [])
trip = load_json("trip.json")
if not runners:
    st.error("No runners.json — run: python plan/plan_generator.py")
else:
    labels = [f'{r["name"]} · {r["goal"]}' for r in runners] + (["🗾 Trip"] if trip else [])
    top_tabs = st.tabs(labels)
    for tab, r in zip(top_tabs, runners):
        with tab:
            render_runner(r["id"])
    if trip:
        with top_tabs[len(runners)]:
            render_trip(trip)
st.divider()
st.caption("Adjustments are suggestions — you decide. Data © each runner, via Strava (personal use). "
           "Auto-syncs a few times a day; hit refresh for on-demand. Design adapted from Stevie's Sub-3:15 build.")
