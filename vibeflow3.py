import streamlit as st
import os
import glob
import random

st.set_page_config(page_title="VibeFlow 🎵", page_icon="🎵", layout="centered")

# ── Load songs ────────────────────────────────────────────────────────────────
@st.cache_data
def load_songs():
    base = os.path.dirname(os.path.abspath(__file__))
    audio_files = []
    for ext in ["*.mp3", "*.wav", "*.ogg", "*.flac", "*.m4a"]:
        audio_files += glob.glob(os.path.join(base, ext))
    audio_files = sorted(audio_files)
    if not audio_files:
        return []
    COLORS = ["#ff6b35","#a259ff","#00ddb3","#ff4d8d","#4d9fff","#ffd93d","#c77dff","#06d6a0"]
    EMOJIS = ["🔥","💜","💚","❤️","💙","💛","🪄","🎸"]
    songs = []
    for i, path in enumerate(audio_files):
        title  = os.path.splitext(os.path.basename(path))[0].replace("_", " ")
        if len(title) > 45: title = title[:45] + "…"
        artist = "Unknown Artist"
        album  = "Unknown Album"
        try:
            from mutagen.id3 import ID3, TIT2, TPE1, TALB
            tags = ID3(path)
            if "TIT2" in tags: title  = str(tags["TIT2"]).strip()
            if "TPE1" in tags: artist = str(tags["TPE1"]).strip()
            if "TALB" in tags: album  = str(tags["TALB"]).strip()
        except Exception:
            pass
        with open(path, "rb") as f:
            data = f.read()
        mime = "audio/mpeg"
        if path.lower().endswith(".wav"):    mime = "audio/wav"
        elif path.lower().endswith(".ogg"):  mime = "audio/ogg"
        elif path.lower().endswith(".flac"): mime = "audio/flac"
        songs.append({
            "title": title, "artist": artist, "album": album,
            "color": COLORS[i % len(COLORS)],
            "emoji": EMOJIS[i % len(EMOJIS)],
            "data": data, "mime": mime,
        })
    return songs


# ── Media Session JS — defined BEFORE it is used ─────────────────────────────
def media_session_js(title, artist, album, color):
    hex_col = color.lstrip("#")
    img = "https://ui-avatars.com/api/?name=" + title.replace(" ", "+") + \
          "&background=" + hex_col + "&color=fff&size=512&bold=true&font-size=0.4"
    return (
        "<script>"
        "(function(){"
        "  function apply(){"
        "    if(!('mediaSession' in navigator)) return;"
        "    navigator.mediaSession.metadata = new MediaMetadata({"
        "      title:"  + repr(title)  + ","
        "      artist:" + repr(artist) + ","
        "      album:"  + repr(album)  + ","
        "      artwork:[{src:" + repr(img) + ",sizes:'512x512',type:'image/png'}]"
        "    });"
        "    navigator.mediaSession.setActionHandler('play',function(){"
        "      var a=document.querySelector('audio'); if(a) a.play(); });"
        "    navigator.mediaSession.setActionHandler('pause',function(){"
        "      var a=document.querySelector('audio'); if(a) a.pause(); });"
        "    navigator.mediaSession.setActionHandler('seekto',function(d){"
        "      var a=document.querySelector('audio');"
        "      if(a&&d.seekTime!==undefined) a.currentTime=d.seekTime; });"
        "    navigator.mediaSession.setActionHandler('previoustrack',function(){"
        "      var a=document.querySelector('audio'); if(a) a.currentTime=0; });"
        "    navigator.mediaSession.setActionHandler('nexttrack',function(){"
        "      var a=document.querySelector('audio');"
        "      if(a) a.currentTime=a.duration||0; });"
        "  }"
        "  var t=0,iv=setInterval(function(){"
        "    if(document.querySelector('audio')){apply();clearInterval(iv);}"
        "    if(++t>30) clearInterval(iv);"
        "  },300);"
        "  document.addEventListener('play',function(e){"
        "    if(e.target.tagName==='AUDIO') apply();"
        "  },true);"
        "})();"
        "</script>"
    )


# ── Load & guard ──────────────────────────────────────────────────────────────
SONGS = load_songs()

if not SONGS:
    st.markdown("<style>html,body,[class*='css']{background:#08080f!important;color:#e8e8f5!important;}</style>",
                unsafe_allow_html=True)
    st.title("🎵 VibeFlow")
    st.error("No audio files found!")
    st.info("Put your MP3 files in the **same folder** as this script, then refresh.")
    st.stop()

# ── Session state ─────────────────────────────────────────────────────────────
for k, v in {"cur": 0, "favs": set(), "playlists": {}, "tab": "player"}.items():
    if k not in st.session_state:
        st.session_state[k] = v

cur  = min(st.session_state.cur, len(SONGS) - 1)
st.session_state.cur = cur
song = SONGS[cur]
c    = song["color"]

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;600;700&display=swap');
html,body,[class*="css"]{{
    font-family:'Inter',sans-serif!important;
    background:#08080f!important;
    color:#e8e8f5!important;
}}
#MainMenu,footer,header{{visibility:hidden;}}
.block-container{{padding:1.2rem 1rem 2rem!important;max-width:480px!important;}}
.stButton>button{{
    border-radius:50px!important;border:1px solid #222230!important;
    background:#111118!important;color:#e8e8f5!important;
    font-weight:600!important;font-size:.82rem!important;
    padding:.4rem .8rem!important;transition:all .15s!important;
}}
.stButton>button:hover{{border-color:{c}!important;color:{c}!important;transform:scale(1.03)!important;}}
.stButton>button:disabled{{opacity:.35!important;transform:none!important;cursor:default!important;}}
.stTextInput>div>div>input{{
    background:#111118!important;border:1px solid #222230!important;
    border-radius:10px!important;color:#e8e8f5!important;padding:.5rem .8rem!important;
}}
.stTextInput>div>div>input:focus{{border-color:{c}!important;}}
div[data-testid="stHorizontalBlock"]{{gap:5px!important;}}
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="text-align:center;padding:.8rem 0 .5rem;">
  <div style="font-family:'Bebas Neue',sans-serif;font-size:2.5rem;letter-spacing:5px;
    background:linear-gradient(90deg,{c},#a259ff);
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;">VIBEFLOW</div>
  <div style="color:#2a2a3a;font-size:.6rem;letter-spacing:4px;">MUSIC PLAYER</div>
</div>""", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab_defs = [("player","🎵 Player"),("tracks","🎧 Tracks"),
            ("favs","❤️ Favs"),("playlists","📂 Lists")]
cols = st.columns(4)
for col, (key, label) in zip(cols, tab_defs):
    with col:
        if st.session_state.tab == key:
            st.markdown(
                f'<div style="background:linear-gradient(135deg,{c},#7c3aed);'
                'border-radius:50px;text-align:center;padding:7px 2px;'
                f'font-size:.76rem;font-weight:700;color:#fff;">{label}</div>',
                unsafe_allow_html=True)
        else:
            if st.button(label, key=f"tab_{key}", use_container_width=True):
                st.session_state.tab = key
                st.rerun()

st.markdown("<div style='height:.1rem'></div>", unsafe_allow_html=True)
tab = st.session_state.tab


# ═══════════════════════════════════════════════════════════
# PLAYER
# ═══════════════════════════════════════════════════════════
if tab == "player":
    is_fav = cur in st.session_state.favs

    st.markdown(
        f'<div style="background:linear-gradient(135deg,{c}15,#111118);'
        f'border:1px solid {c}35;border-radius:20px;'
        'padding:1.5rem 1.4rem 1.2rem;text-align:center;'
        f'margin:.4rem 0 .9rem;box-shadow:0 8px 28px {c}18;">'
        f'<div style="width:84px;height:84px;border-radius:50%;margin:0 auto .85rem;'
        f'background:linear-gradient(135deg,{c},{c}88);'
        'display:flex;align-items:center;justify-content:center;'
        f'font-size:2.2rem;box-shadow:0 0 26px {c}55;">{song["emoji"]}</div>'
        f'<div style="font-family:\'Bebas Neue\',sans-serif;font-size:1.9rem;'
        f'letter-spacing:2px;color:#fff;margin-bottom:.2rem;">{song["title"]}</div>'
        f'<div style="color:#555;font-size:.82rem;">{song["artist"]}</div>'
        f'<div style="color:#252530;font-size:.7rem;margin-top:2px;">{song["album"]}</div>'
        f'<span style="display:inline-block;margin-top:.65rem;background:{c}22;'
        f'color:{c};border:1px solid {c}44;padding:2px 13px;border-radius:20px;'
        f'font-size:.68rem;font-weight:600;">'
        f'{cur+1} / {len(SONGS)} {"❤️" if is_fav else ""}</span></div>',
        unsafe_allow_html=True)

    # ✅ Native audio — autoplay, changes properly on each track
    st.audio(song["data"], format=song["mime"], autoplay=True)

    # ✅ Media Session — shows song in phone/PC notification bar
    st.markdown(
        media_session_js(song["title"], song["artist"], song["album"], song["color"]),
        unsafe_allow_html=True)

    st.markdown("<div style='height:.3rem'></div>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("⏮ Prev", use_container_width=True, key="prev"):
            st.session_state.cur = (cur - 1) % len(SONGS); st.rerun()
    with c2:
        if st.button("🔀 Shuffle", use_container_width=True, key="shuf"):
            opts = [i for i in range(len(SONGS)) if i != cur]
            st.session_state.cur = random.choice(opts) if opts else cur; st.rerun()
    with c3:
        if st.button("Next ⏭", use_container_width=True, key="nxt"):
            st.session_state.cur = (cur + 1) % len(SONGS); st.rerun()

    st.markdown("<div style='height:.2rem'></div>", unsafe_allow_html=True)

    if st.button("💔 Remove Fav" if is_fav else "🤍 Add to Favs",
                 use_container_width=True, key="favbtn"):
        st.session_state.favs.discard(cur) if is_fav else st.session_state.favs.add(cur)
        st.rerun()

    if st.session_state.playlists:
        pl_pick = st.selectbox("playlist", list(st.session_state.playlists.keys()),
                               key="pl_sel", label_visibility="collapsed")
        if st.button(f"➕ Add to '{pl_pick}'", use_container_width=True, key="addpl"):
            pl = st.session_state.playlists[pl_pick]
            if cur not in pl: pl.append(cur); st.toast("Added ✅")
            else: st.toast("Already in playlist!")
            st.rerun()


# ═══════════════════════════════════════════════════════════
# TRACKS
# ═══════════════════════════════════════════════════════════
elif tab == "tracks":
    for i, s in enumerate(SONGS):
        is_cur = i == cur
        is_fav = i in st.session_state.favs
        sc = s["color"]
        now_badge = (
            '<span style="font-size:.57rem;background:' + sc + '22;color:' + sc +
            ';border:1px solid ' + sc + '33;padding:1px 6px;'
            'border-radius:20px;margin-left:4px;">NOW PLAYING</span>'
        ) if is_cur else ""
        st.markdown(
            '<div style="background:' +
            ('linear-gradient(90deg,' + sc + '12,#111118)' if is_cur else '#111118') +
            ';border:1px solid ' + (sc + '44' if is_cur else '#1e1e2e') +
            ';border-radius:13px;padding:10px 12px;margin-bottom:5px;'
            'display:flex;align-items:center;gap:10px;">'
            '<div style="width:38px;height:38px;border-radius:9px;flex-shrink:0;'
            'background:linear-gradient(135deg,' + sc + ',' + sc + '77);'
            'display:flex;align-items:center;justify-content:center;font-size:1rem;">'
            + s["emoji"] + '</div>'
            '<div style="flex:1;min-width:0;">'
            '<div style="font-weight:700;font-size:.87rem;color:' +
            (sc if is_cur else '#e8e8f5') +
            ';white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">'
            + s["title"] + (' ❤️' if is_fav else '') + now_badge + '</div>'
            '<div style="color:#444;font-size:.72rem;margin-top:1px;">'
            + s["artist"] + '</div></div></div>',
            unsafe_allow_html=True)

        b1, b2, b3 = st.columns([2, 1, 1])
        with b1:
            if is_cur:
                st.button("▶ Playing…", key=f"tp{i}", use_container_width=True, disabled=True)
            else:
                if st.button("▶ Play", key=f"tp{i}", use_container_width=True):
                    st.session_state.cur = i; st.session_state.tab = "player"; st.rerun()
        with b2:
            if st.button("💔" if is_fav else "🤍", key=f"tf{i}", use_container_width=True):
                st.session_state.favs.discard(i) if is_fav else st.session_state.favs.add(i)
                st.rerun()
        with b3:
            if st.session_state.playlists:
                if st.button("➕", key=f"tpl{i}", use_container_width=True):
                    st.session_state[f"sp{i}"] = not st.session_state.get(f"sp{i}", False)
                    st.rerun()

        if st.session_state.get(f"sp{i}"):
            ch = st.selectbox("pl", list(st.session_state.playlists.keys()),
                              key=f"spk{i}", label_visibility="collapsed")
            ok, cn = st.columns(2)
            with ok:
                if st.button("✅ Add", key=f"spok{i}", use_container_width=True):
                    pl = st.session_state.playlists[ch]
                    if i not in pl: pl.append(i); st.toast(f"Added to {ch} ✅")
                    else: st.toast("Already in playlist!")
                    st.session_state[f"sp{i}"] = False; st.rerun()
            with cn:
                if st.button("✕", key=f"spcn{i}", use_container_width=True):
                    st.session_state[f"sp{i}"] = False; st.rerun()


# ═══════════════════════════════════════════════════════════
# FAVS
# ═══════════════════════════════════════════════════════════
elif tab == "favs":
    favs = st.session_state.favs
    if not favs:
        st.markdown(
            '<div style="text-align:center;padding:3rem;color:#2a2a3a;">'
            '<div style="font-size:2.5rem;">🤍</div>'
            '<div style="margin-top:.5rem;color:#444;font-size:.88rem;">'
            'Heart a song from Player or Tracks!</div></div>',
            unsafe_allow_html=True)
    else:
        for i in sorted(favs):
            if i >= len(SONGS): continue
            s = SONGS[i]; sc = s["color"]; is_cur = i == cur
            st.markdown(
                '<div style="background:#111118;border:1px solid ' +
                (sc + '44' if is_cur else '#1e1e2e') +
                ';border-radius:13px;padding:10px 12px;margin-bottom:5px;'
                'display:flex;align-items:center;gap:10px;">'
                '<div style="width:38px;height:38px;border-radius:9px;flex-shrink:0;'
                'background:linear-gradient(135deg,' + sc + ',' + sc + '77);'
                'display:flex;align-items:center;justify-content:center;font-size:1rem;">'
                + s["emoji"] + '</div>'
                '<div style="flex:1;">'
                '<div style="font-weight:700;font-size:.87rem;color:' +
                (sc if is_cur else '#e8e8f5') + '">' + s["title"] + ' ❤️</div>'
                '<div style="color:#444;font-size:.72rem;">' + s["artist"] + '</div>'
                '</div></div>',
                unsafe_allow_html=True)
            f1, f2 = st.columns([2, 1])
            with f1:
                if st.button("▶ Play", key=f"fp{i}", use_container_width=True):
                    st.session_state.cur = i; st.session_state.tab = "player"; st.rerun()
            with f2:
                if st.button("💔 Remove", key=f"fr{i}", use_container_width=True):
                    st.session_state.favs.discard(i); st.rerun()


# ═══════════════════════════════════════════════════════════
# PLAYLISTS
# ═══════════════════════════════════════════════════════════
elif tab == "playlists":
    st.markdown(
        "<div style='font-weight:700;font-size:.84rem;color:#666;margin-bottom:.4rem;'>"
        "➕ New Playlist</div>", unsafe_allow_html=True)
    new_name = st.text_input("n", placeholder="e.g. Bollywood Hits",
                             key="plinp", label_visibility="collapsed")
    if st.button("✅ Create Playlist", use_container_width=True, key="mkpl"):
        n = new_name.strip()
        if not n:
            st.warning("⚠️ Enter a name!")
        elif n in st.session_state.playlists:
            st.warning(f"⚠️ '{n}' already exists!")
        else:
            st.session_state.playlists[n] = []
            st.toast(f"'{n}' created 📂")
            st.rerun()

    st.markdown("<div style='height:.5rem'></div>", unsafe_allow_html=True)

    if not st.session_state.playlists:
        st.markdown(
            '<div style="text-align:center;padding:2rem;color:#2a2a3a;">'
            '<div style="font-size:2.5rem;">📂</div>'
            '<div style="margin-top:.4rem;color:#444;font-size:.84rem;">No playlists yet.</div>'
            '</div>', unsafe_allow_html=True)
    else:
        for pl_name, ids in list(st.session_state.playlists.items()):
            with st.expander(f"📂  {pl_name}  ({len(ids)} track{'s' if len(ids) != 1 else ''})"):
                if not ids:
                    st.markdown(
                        "<div style='color:#333;font-size:.8rem;'>Empty. Add from Tracks tab.</div>",
                        unsafe_allow_html=True)
                else:
                    for idx in list(ids):
                        if idx >= len(SONGS): continue
                        s = SONGS[idx]; sc = s["color"]; is_cur = idx == cur
                        st.markdown(
                            '<div style="background:#0e0e18;border:1px solid ' +
                            (sc + '33' if is_cur else '#1a1a28') +
                            ';border-radius:9px;padding:7px 10px;margin-bottom:4px;'
                            'display:flex;align-items:center;gap:9px;">'
                            '<div style="width:28px;height:28px;border-radius:6px;flex-shrink:0;'
                            'background:linear-gradient(135deg,' + sc + ',' + sc + '77);'
                            'display:flex;align-items:center;justify-content:center;font-size:.85rem;">'
                            + s["emoji"] + '</div>'
                            '<div style="flex:1;">'
                            '<div style="font-weight:600;font-size:.82rem;color:#e8e8f5;">'
                            + s["title"] + '</div>'
                            '<div style="font-size:.69rem;color:#333;">' + s["artist"] + '</div>'
                            '</div></div>',
                            unsafe_allow_html=True)
                        pp1, pp2 = st.columns([2, 1])
                        with pp1:
                            if st.button("▶ Play", key=f"plp{pl_name}{idx}", use_container_width=True):
                                st.session_state.cur = idx; st.session_state.tab = "player"; st.rerun()
                        with pp2:
                            if st.button("🗑 Remove", key=f"plr{pl_name}{idx}", use_container_width=True):
                                st.session_state.playlists[pl_name].remove(idx); st.rerun()

                if st.button(f"🗑 Delete '{pl_name}'", key=f"dpl{pl_name}", use_container_width=True):
                    del st.session_state.playlists[pl_name]
                    st.toast("Deleted!")
                    st.rerun()