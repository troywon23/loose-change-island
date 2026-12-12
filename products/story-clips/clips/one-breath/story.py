"""Custom superhero fight, flight, and camera choreography for One Breath.

Fixes all v1/v2 visual issues:
- Uses real act.POSES (arms_crossed, hips, both_arms_up, shrug, point) — no custom arm-splay bugs
- Strips sine-bobbing (_fly_layer) and fidget drift (_live/_alive)
- Continuous pitched flight across shots (no mid-air upright statue hovering)
- Real windup + grapple clash hold + punch follow-through hold in Beats 3, 7, 8
- Keeps all actors inside pole-free and lamp-free corridors in park & school_front
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [
    os.path.join(B, "core"),
    os.path.join(B, "moves"),
    os.path.join(B, "camera"),
    os.path.join(B, "tools"),
]
import anim  # noqa: E402
import act as A  # noqa: E402
import fall as FL  # noqa: E402
import sit as SI  # noqa: E402
import walk as W  # noqa: E402
import shots as C  # noqa: E402
import propinfo  # noqa: E402
import plan_story  # noqa: E402

FPS = plan_story.FPS
_PLAN = plan_story.Plan(HERE)
SEGMENTS = _PLAN.segments()
frames_of = plan_story.frames_of


def _debob(actor):
    """Strip cork-bobbing (_fly_layer) and fidget drift (_live/_alive) layers."""
    actor.layers = [
        fn for fn in actor.layers
        if not any(tag in getattr(fn, "__qualname__", "") for tag in ("_fly_layer", "_live", "_alive"))
    ]


def _word_time(b, T0, w_idx, offset=0.0):
    wt = b["_wt"]
    idx = max(0, min(len(wt) - 1, int(w_idx)))
    return max(0.0, wt[idx] - T0 + offset)


def _sent_starts(b):
    words = [w for w in b["text"].split() if w.strip()]
    starts = [0]
    for idx, w in enumerate(words[:-1]):
        if w.endswith((".", "!", "?", ".\"")):
            starts.append(idx + 1)
    return starts


def _add_signs(S, b, T0, actors):
    for sg in b.get("signs", []):
        show = plan_story._at(b, sg.get("show", 0.0), T0)
        if sg.get("over") in actors:
            o = actors[sg["over"]]
            pos = (o.value("root.x", show), o.value("root.y", show), sg.get("z", 6.0))
        else:
            pos = tuple((list(sg.get("pos", [0, 0, 6.0])) + [6.0])[:3])
        vis = [[0.0, show <= 0.0]] + ([[show, True]] if show > 0 else [])
        if "hide" in sg:
            vis.append([plan_story._at(b, sg["hide"], T0), False])
        S.props.append(dict(
            kind="sign", text=sg["text"], pos=pos, vis=vis, show=show,
            color=sg.get("color", "#facc15"), size=sg.get("size", 0.78), name="sign",
        ))
        sfx_name = sg.get("sfx", "ding")
        if sfx_name and sfx_name != "none":
            S.effect(show, "sfx", name=sfx_name, gain=0.5)


def _pose_raw(a, t, vals, ease="smooth"):
    for ch, v in anim._expand(vals).items():
        a.ch[ch].key(t, v, ease)


def _named_pose_dict(name):
    return anim._expand(A.POSES.get(name, {}))


def _hold_named(a, t0, t1, pose_name, extra=None):
    vals = {
        "torso.pitch": 0.0, "torso.roll": 0.0, "torso.twist": 0.0,
        "head.nod": 0.0, "head.tilt": 0.0, "head.turn": 0.0,
        "larm.swing": 0.0, "larm.raise": 0.0, "larm.twist": 0.0,
        "rarm.swing": 0.0, "rarm.raise": 0.0, "rarm.twist": 0.0,
        "lleg.swing": 0.0, "lleg.raise": 0.0, "lleg.twist": 0.0,
        "rleg.swing": 0.0, "rleg.raise": 0.0, "rleg.twist": 0.0,
    }
    vals.update(_named_pose_dict(pose_name))
    if extra:
        vals.update(anim._expand(extra))
    _pose_raw(a, t0, vals, "smooth")
    _pose_raw(a, t1, vals, "linear")


def _hold_pose(a, t0, t1, vals):
    _pose_raw(a, t0, vals, "smooth")
    _pose_raw(a, t1, vals, "linear")


def _subdivide_shots(S, actors, specs, dur, max_span=2.55):
    """Build camera cuts from final actor motion; subdivide spans > max_span cleanly."""
    C.prepare(S)
    S.cuts = []

    def _res(x):
        if isinstance(x, list):
            return [_res(v) for v in x]
        return actors[x] if isinstance(x, str) else x

    expanded = []
    for idx, sp in enumerate(specs):
        t0 = max(0.0, float(sp["at"]))
        t1 = float(specs[idx + 1]["at"]) if idx + 1 < len(specs) else dur
        if idx == 0 and t0 > 0.0:
            t0 = 0.0
        expanded.append((t0, sp))
        span = t1 - t0
        if span > max_span:
            n_sub = int(span // (max_span - 0.35)) + 1
            step = span / n_sub
            for k in range(1, n_sub):
                ct = t0 + step * k
                if t1 - ct < 0.55:
                    continue
                sub = dict(sp)
                sub["at"] = ct
                for drop_k in ("whip", "kick", "punch", "crash", "shake", "slap", "pose_at"):
                    sub.pop(drop_k, None)
                base_az = sp.get("az", 0)
                sub["az"] = (base_az + (14 if k % 2 else -12)) if not sp.get("ots_over") else base_az
                if sp.get("move") == "hold":
                    sub["move"] = "push"
                    sub["amount"] = 0.16
                expanded.append((ct, sub))

    for idx, (t0, sp) in enumerate(expanded):
        t = 0.0 if t0 < 0.04 else t0
        on = _res(sp["on"])
        t_end = expanded[idx + 1][0] if idx + 1 < len(expanded) else dur
        if sp.get("ots_over"):
            cam = C.ots(
                S, t, on, over=_res(sp["ots_over"]), side=sp.get("side", "right"),
                size=sp.get("size", 0.38), fov=sp.get("fov", 58.0),
                height=sp.get("height"), move=sp.get("move", "push"),
                amount=sp.get("amount", 0.22),
            )
        elif sp.get("whip") and len(S.cuts) > 0:
            cam = C.whip(
                S, t, on, direction=sp["whip"] if isinstance(sp["whip"], str) else "auto",
                size=sp.get("size", 0.72), height=sp.get("height", "chest"),
                az=sp.get("az", 0), fov=sp.get("fov"),
                move=sp.get("move", "push"), amount=sp.get("amount", 0.22),
                follow=sp.get("follow", False), world_az=sp.get("world_az", False),
            )
        else:
            cam = C.shot(
                S, t, on, size=sp.get("size", 0.72), height=sp.get("height", "chest"),
                az=sp.get("az", 0), fov=sp.get("fov"), el=sp.get("el"),
                move=sp.get("move", "push"), amount=sp.get("amount", 0.22),
                follow=sp.get("follow", False),
                pose_t=sp.get("pose_at"),
                world_az=sp.get("world_az", False),
            )
        if "dutch" in sp:
            C.dutch(cam, t + 0.02, deg=sp["dutch"], snap=True)
        if "kick" in sp:
            for kt in (sp["kick"] if isinstance(sp["kick"], list) else [sp["kick"]]):
                C.kick(cam, kt, back=sp.get("kick_back", 0.24), roll=sp.get("kick_roll", 5.5))
        if "punch" in sp:
            for pt in (sp["punch"] if isinstance(sp["punch"], list) else [sp["punch"]]):
                C.punch(cam, pt, sp.get("punch_amount", 0.14))
        if "slap" in sp:
            C.slap(cam, sp["slap"], amount=0.16)
        if "crash" in sp:
            ct, c_fr, c_amt = sp["crash"]
            C.crash(cam, ct, amount=c_amt, frames=c_fr)
        if "shake" in sp:
            st0, st1 = sp["shake"]
            C.shake(cam, st0, min(t_end - 0.02, st1), amp=sp.get("shake_amp", 0.028))


def _fast_punch(S, a, t_hit, twist_dir=1, arm="r", face="furious", flash=True, sparks=True, spark_pos=None, hold_until=None):
    """Coil windup -> 2-frame explosive snap punch -> held athletic follow-through."""
    opp = "l" if arm == "r" else "r"
    t_wind0 = max(0.0, t_hit - 0.20)
    t_wind1 = max(0.0, t_hit - 0.08)
    end_t = hold_until if hold_until and hold_until > t_hit + 0.25 else t_hit + 0.40
    a.nospring(["torso", "head", "larm", "rarm"], t_wind0, end_t + 0.1)
    a.face(t_wind0, face)
    _pose_raw(a, t_wind0, {
        "torso.twist": 0.0, "torso.pitch": 6.0, "head.turn": 0.0,
        arm + "arm.swing": 20.0, opp + "arm.swing": 35.0,
    }, "smooth")
    _pose_raw(a, t_wind1, {
        "torso.twist": -44.0 * twist_dir, "torso.pitch": 12.0, "head.turn": 30.0 * twist_dir,
        arm + "arm.swing": -68.0, arm + "arm.raise": 14.0,
        opp + "arm.swing": 65.0, opp + "arm.raise": -8.0,
    }, "out")
    follow_pose = {
        "torso.twist": 50.0 * twist_dir, "torso.pitch": 24.0, "head.turn": -32.0 * twist_dir,
        arm + "arm.swing": 116.0, arm + "arm.raise": -6.0,
        opp + "arm.swing": -38.0, opp + "arm.raise": 16.0,
    }
    _pose_raw(a, t_hit, follow_pose, "in")
    _pose_raw(a, end_t, follow_pose, "linear")
    S.effect(t_hit, "sfx", name="punch_light", gain=0.85)
    if flash:
        S.effect(t_hit, "flash", color="#ffffff", half=2.5, peak=0.9)
    if sparks:
        px = spark_pos or (a.value("root.x", t_hit), a.value("root.y", t_hit) + 1.5, a.value("root.z", t_hit) + 3.2)
        S.effect(t_hit, "sparkle", pos=px, n=5, area=1.4, size=0.95)


def _fly_dash(a, t0, t1, p0, p1, pitch=56.0, pose_arms="fist_r", yaw_override=None, ease_z="out"):
    """Sustained superhero flight glide between p0=(x,y,z) and p1=(x,y,z) — never upright floating."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    yaw = yaw_override if yaw_override is not None else math.degrees(math.atan2(-(x1 - x0), (y1 - y0)))
    a.nospring(["root", "torso", "head", "larm", "rarm", "lleg", "rleg"], max(0.0, t0 - 0.04), t1 + 0.1)
    a.ch["root.ground"].key(max(0.0, t0 - 0.01), 1.0 if z0 < 0.2 else 0.0, "linear")
    a.ch["root.ground"].key(t0, 0.0, "linear")
    a.ch["root.pivot"].key(t0, 0.0, "linear")
    a.ch["root.x"].key(t0, x0, "linear")
    a.ch["root.y"].key(t0, y0, "linear")
    a.ch["root.z"].key(t0, z0, "linear")
    a.ch["root.yaw"].key(t0, yaw, "linear")
    a.ch["root.x"].key(t1, x1, "smooth")
    a.ch["root.y"].key(t1, y1, "smooth")
    a.ch["root.z"].key(t1, z1, ease_z)
    a.ch["root.yaw"].key(t1, yaw, "smooth")
    if pose_arms == "fist_r":
        arm_vals = {"rarm.swing": 162.0, "rarm.raise": -8.0, "rarm.twist": 0.0, "larm.swing": -48.0, "larm.raise": 18.0, "larm.twist": 0.0}
    elif pose_arms == "dive_r":
        arm_vals = {"rarm.swing": -62.0, "rarm.raise": 16.0, "rarm.twist": 0.0, "larm.swing": 125.0, "larm.raise": -10.0, "larm.twist": 0.0}
    elif pose_arms == "blast_back":
        arm_vals = {"arms.swing": 55.0, "arms.raise": 32.0, "arms.twist": 0.0}
    elif pose_arms == "cross":
        arm_vals = _named_pose_dict("arms_crossed")
    elif pose_arms == "shrug":
        arm_vals = _named_pose_dict("shrug")
    else:
        arm_vals = {"arms.swing": -48.0, "arms.raise": 18.0, "arms.twist": 0.0}
    pose = {
        "torso.pitch": pitch,
        "torso.roll": 0.0,
        "torso.twist": 0.0,
        "head.nod": -0.75 * pitch if pitch > 0 else -0.45 * pitch,
        "head.tilt": 0.0,
        "head.turn": 0.0,
        "lleg.swing": -20.0,
        "rleg.swing": -6.0,
        "legs.raise": 5.0,
        **arm_vals,
    }
    _pose_raw(a, t0 + 0.04, pose, "out")
    _pose_raw(a, t1, pose, "linear")


def _hover_steady(a, t0, t1, x, y, z, yaw=0.0, face=None, pose="arms_crossed", tilt=8.0):
    """Authoritative zero-bob mid-air levitation using real act.POSES."""
    if face:
        a.face(t0, face)
    a.nospring(["root", "torso", "head", "larm", "rarm", "lleg", "rleg"], t0, t1)
    a.ch["root.ground"].key(t0, 0.0, "linear")
    a.ch["root.pivot"].key(t0, 0.0, "linear")
    for ch, val in (("root.x", x), ("root.y", y), ("root.z", z), ("root.yaw", yaw)):
        a.ch[ch].key(t0, val, "smooth")
        a.ch[ch].key(t1, val, "linear")
    base = {
        "torso.pitch": tilt, "torso.roll": 0.0, "torso.twist": 0.0,
        "head.nod": -tilt * 0.6, "head.turn": 0.0, "head.tilt": 0.0,
        "rleg.swing": 18.0, "lleg.swing": -8.0, "legs.raise": 6.0,
        "larm.swing": 0.0, "larm.raise": 0.0, "larm.twist": 0.0,
        "rarm.swing": 0.0, "rarm.raise": 0.0, "rarm.twist": 0.0,
    }
    base.update(_named_pose_dict(pose))
    _pose_raw(a, min(t1, t0 + 0.12), base, "out")
    _pose_raw(a, t1, base, "linear")


def _fresh_scene(i):
    b = _PLAN.p["beats"][i]
    f0, f1 = frames_of(b["_t0"], b["_t1"])
    T0 = f0 / FPS
    dur = (f1 - f0) / FPS
    S = anim.Scene("beat_%02d" % i, duration=dur, set_name=b.get("set", "baseplate"))
    if b.get("look"):
        S.look = b["look"]
    cast = _PLAN.p["cast"]
    actors = {}
    who = set(b.get("place", {})) | {d["who"] for d in b.get("do", []) if "who" in d}
    for name in sorted(who):
        x, y, yaw = (b.get("place", {}).get(name) or [0.0, 0.0, 0.0])[:3]
        a = S.actor(name, avatar=cast.get(name, name), x=x, y=y, yaw=yaw)
        SI.use_hip_pivot(a)
        a.hold(0.0)
        actors[name] = a
    _add_signs(S, b, T0, actors)
    return b, T0, dur, S, actors


def _build_beat_0():
    # Hook: Heroic pitched ascent -> sudden power failure drop (keeps Leo centered, zero empty frame)
    b, T0, dur, S, actors = _fresh_scene(0)
    leo = actors["leo"]
    ss = _sent_starts(b)
    t_mid = _word_time(b, T0, ss[1])
    t_gasp = _word_time(b, T0, ss[1] + 5)

    leo.face(0.0, "grin")
    S.effect(0.08, "dust", pos=(0.0, -2.5, 0.0), n=5, size=0.28, spread=1.8, dur=0.35)
    S.effect(0.10, "sparkle", pos=(0.0, -1.5, 2.5), n=5, area=1.5, size=0.9)
    S.effect(0.10, "sfx", name="whoosh", gain=0.6)
    _fly_dash(leo, 0.08, 0.85, (0.0, -2.5, 0.0), (0.0, 1.5, 4.2), pitch=38.0, pose_arms="fist_r", yaw_override=0.0)
    _hover_steady(leo, 0.88, t_gasp - 0.1, 0.0, 1.5, 4.2, yaw=0.0, face="grin", pose="hips", tilt=6.0)

    # Power vanishes cleanly on "tiny gasp" -> drop down inside tracked frame
    leo.face(t_mid, "shock")
    S.effect(t_gasp, "flash", color="#e0f2fe", half=2.0, peak=0.5)
    _fly_dash(leo, t_gasp, t_gasp + 0.35, (0.0, 1.5, 4.2), (0.0, 1.5, 0.0), pitch=-8.0, pose_arms="shrug", yaw_override=0.0)
    t_land = t_gasp + 0.35
    leo.ch["root.ground"].key(t_land, 1.0, "linear")
    leo.nospring(["root", "torso", "head", "larm", "rarm", "lleg", "rleg"], t_land, dur)
    leo.face(t_land + 0.12, "teary")
    _hold_named(leo, t_land + 0.05, dur, "shrug", {"torso.pitch": 8.0, "head.nod": 10.0})

    _subdivide_shots(S, actors, [
        {"at": 0.0, "on": "leo", "size": 0.62, "height": 5.8, "az": 8, "fov": 68, "move": "pull", "follow": True, "pose_at": 0.85, "kick": 0.12},
        {"at": 2.3, "on": "leo", "size": 0.74, "height": 7.0, "az": -10, "move": "orbit", "amount": 0.16},
        {"at": t_mid, "on": "leo", "size": 0.72, "height": 7.0, "az": 0, "move": "push", "follow": True, "punch": t_gasp},
        {"at": t_gasp, "on": "leo", "size": 0.54, "height": 4.8, "az": 0, "fov": 72, "move": "push", "follow": True, "pose_at": t_gasp + 0.22, "kick": t_land},
        {"at": t_land + 0.4, "on": "leo", "size": 0.86, "height": "chest", "az": -10, "move": "push", "amount": 0.18},
    ], dur)
    return S


def _build_beat_1():
    # Continuous Superman flight across entire shot (never stops to float upright!) -> lone Leo below
    b, T0, dur, S, actors = _fresh_scene(1)
    hero, hero2, leo = actors["hero"], actors["hero2"], actors["leo"]
    t_joke = _word_time(b, T0, 13)

    leo.face(0.0, "worried")
    _hold_named(leo, 0.0, dur, "arms_crossed", {"head.nod": -14.0})
    leo.face(t_joke, "sus")

    # Hero 1 flies continuously pitched 60 deg across sky through the entire Shot 1!
    hero.face(0.0, "grin")
    _fly_dash(hero, 0.0, 1.58, (-8.0, -14.0, 9.5), (6.0, -2.0, 13.5), pitch=60.0, pose_arms="fist_r")
    _hover_steady(hero, 1.60, dur, 6.0, -2.0, 13.5, yaw=-35.0, face="grin", pose="hips", tilt=10.0)
    S.effect(0.55, "sparkle", pos=(0.0, -7.0, 12.0), n=6, area=2.0, size=1.0)
    S.effect(0.55, "flash", color="#bae6fd", half=2.0, peak=0.6)
    S.effect(0.20, "sfx", name="whoosh", gain=0.65)

    # Hero 2 rockets continuously pitched 62 deg across sky through the entire Shot 2!
    hero2.face(0.0, "furious")
    _hover_steady(hero2, 0.0, 1.54, 8.0, -14.0, 10.5, yaw=35.0, face="furious", pose="hips", tilt=14.0)
    _fly_dash(hero2, 1.58, t_joke - 0.12, (8.0, -14.0, 10.5), (-6.0, -2.0, 14.0), pitch=62.0, pose_arms="fist_r")
    _hover_steady(hero2, t_joke - 0.10, dur, -6.0, -2.0, 14.0, yaw=35.0, face="furious", pose="hips", tilt=10.0)
    S.effect(2.15, "sparkle", pos=(0.0, -7.0, 12.5), n=6, area=2.0, size=1.0)
    S.effect(1.70, "sfx", name="whoosh", gain=0.6)

    _subdivide_shots(S, actors, [
        {"at": 0.0, "on": "hero", "size": 0.48, "height": 11.5, "az": 10, "fov": 72, "move": "push", "follow": True, "pose_at": 0.70, "kick": 0.55},
        {"at": 1.58, "on": "hero2", "size": 0.48, "height": 12.5, "az": -10, "fov": 72, "move": "push", "follow": True, "pose_at": 2.35, "whip": "left", "punch": 2.15},
        {"at": t_joke - 0.15, "on": "leo", "size": 0.85, "height": "chest", "az": 0, "fov": 52, "move": "push", "amount": 0.20, "whip": "right"},
    ], dur)
    return S


def _build_beat_2():
    # Hallway: active bully step-in -> locker shove -> Maya protective arrival
    b, T0, dur, S, actors = _fresh_scene(2)
    bully, leo, maya = actors["bully"], actors["leo"], actors["maya"]
    ss = _sent_starts(b)
    t_shove = _word_time(b, T0, ss[1] + 2)
    t_maya = _word_time(b, T0, ss[2])

    bully.face(0.0, "smug")
    leo.face(0.0, "worried")
    maya.face(0.0, "worried")
    _hold_named(leo, 0.0, t_shove - 0.1, "rest")

    # Bully struts forward cleanly (angled toward camera) then shoves Leo
    plan_story._contact(S, bully, leo, 0.0, t_shove + 2.2)
    W.walk(bully, 0.4, 2.5, -0.5, scene=S, gait="walk")
    W.turn(bully, 1.8, 0.0, scene=S)
    _hold_named(bully, 2.0, t_shove - 0.65, "hips")
    W.walk(bully, max(0.0, t_shove - 0.55), 1.6, 0.2, scene=S, gait="run")
    W.turn(bully, max(0.0, t_shove - 0.15), 22.0, scene=S)
    _fast_punch(S, bully, t_shove, twist_dir=1, arm="l", face="grin", flash=False, sparks=False)
    W.walk(bully, t_shove + 0.6, 2.8, -0.2, scene=S, gait="walk")

    # Clean recoil without face-blocking hit_react elbows
    leo.face(t_shove, "shock")
    leo.nospring(["torso", "head", "larm", "rarm"], t_shove, t_shove + 0.8)
    _pose_raw(leo, t_shove + 0.08, {"torso.roll": -18.0, "torso.pitch": -10.0, "head.tilt": -14.0, "arms.swing": 28.0, "arms.raise": 35.0}, "out")
    S.effect(t_shove + 0.08, "sfx", name="thud", gain=0.65)
    leo.face(t_shove + 0.45, "teary")
    _hold_named(leo, t_shove + 0.65, dur, "arms_crossed", {"head.nod": 6.0})

    # Maya strides diagonally forward-right (no dust puffballs) 4.5 studs clear of Leo
    W.walk(maya, t_maya, -6.0, 0.5, scene=S, gait="run")
    W.turn(maya, t_maya + 0.75, 0.0, scene=S)
    maya.face(t_maya + 0.8, "furious")
    _hold_named(maya, t_maya + 0.95, dur, "hips")

    _subdivide_shots(S, actors, [
        {"at": 0.0, "on": "bully", "size": 0.74, "height": "chest", "az": 0, "world_az": True, "move": "push", "follow": True},
        {"at": max(0.5, t_shove - 0.5), "on": ["bully", "leo"], "size": 0.68, "height": "chest", "az": 0, "world_az": True, "move": "push", "slap": t_shove},
        {"at": t_shove + 1.4, "on": "leo", "size": 0.82, "height": "chest", "az": 0, "world_az": True, "move": "push"},
        {"at": t_maya, "on": "maya", "size": 0.72, "height": "chest", "az": 0, "world_az": True, "move": "push", "follow": True, "pose_at": t_maya + 0.65, "whip": "right"},
        {"at": t_maya + 2.4, "on": ["maya", "leo"], "size": 0.68, "height": "chest", "az": 0, "world_az": True, "move": "push"},
    ], dur)
    return S


def _build_beat_3():
    # Park sparring between x in [-5..+3] (completely clear of x=+-8 lamps!): shatter boulder -> fast flick knockback
    b, T0, dur, S, actors = _fresh_scene(3)
    leo, rival, coach = actors["leo"], actors["rival"], actors["coach"]
    ss = _sent_starts(b)
    t_shatter = _word_time(b, T0, 14)
    t_gasp = _word_time(b, T0, ss[1])
    t_flick = _word_time(b, T0, ss[1] + 7)
    t_coach = _word_time(b, T0, ss[2])

    for side, sx in ((-1, -0.3), (1, 0.5)):
        S.props.append(dict(
            kind="lib", prop="fallen_slab", name="boulder", said=True,
            pos=(sx, 11.4, 0.0), yaw=15 * side, scale=0.22,
            size=tuple(v * 0.22 for v in propinfo.size("fallen_slab")),
            path=[
                (0.0, sx, 11.4, 15 * side, 0.0, 0.0),
                (t_shatter, sx, 11.4, 15 * side, 0.0, 0.0),
                (t_shatter + 0.28, sx + side * 4.5, 11.0 - abs(side) * 2.0, 85 * side, 1.2, 45 * side),
                (t_shatter + 0.48, sx + side * 6.5, 10.5 - abs(side) * 2.5, 120 * side, 0.0, 70 * side),
            ],
        ))

    leo.face(0.0, "furious")
    rival.face(0.0, "smug")
    coach.face(0.0, "neutral")
    _hold_named(leo, 0.0, t_shatter - 0.25, "hips", {"torso.pitch": 12.0})

    _fast_punch(S, leo, t_shatter, twist_dir=1, arm="r", face="furious", flash=True, sparks=True, spark_pos=(0.1, 11.4, 2.0), hold_until=t_gasp - 0.1)
    S.effect(t_shatter, "dust", pos=(0.1, 11.4, 0.3), n=5, size=0.28, spread=2.2, dur=0.38)
    S.effect(t_shatter + 0.02, "sfx", name="thud", gain=0.8)

    plan_story._contact(S, rival, leo, max(t_gasp, t_flick - 0.5), t_flick + 0.45)
    leo.face(t_gasp, "shock")
    W.turn(leo, t_gasp, -22.0, scene=S)
    _hold_named(leo, t_gasp + 0.1, t_flick - 0.1, "shrug", {"torso.pitch": 14.0})
    W.walk(rival, max(t_gasp, t_flick - 0.45), 0.8, 10.6, scene=S, gait="run")
    W.turn(rival, t_flick - 0.15, 32.0, scene=S)
    _fast_punch(S, rival, t_flick, twist_dir=-1, arm="r", face="grin", flash=True, sparks=True, spark_pos=(-0.5, 11.2, 2.8), hold_until=t_flick + 0.6)

    # Blast Leo within x in [-5..+3] (away from x=-8 lamppost!)
    _fly_dash(leo, t_flick + 0.02, t_flick + 0.26, (-1.5, 11.0, 0.4), (-5.2, 10.6, 0.2), pitch=-42.0, pose_arms="blast_back", yaw_override=-22.0)
    leo.ch["root.ground"].key(t_flick + 0.26, 1.0, "linear")
    FL.fall_back(leo, t_flick + 0.22, scene=S)
    S.effect(t_flick + 0.38, "dust", pos=(-5.2, 10.6, 0.0), n=4, size=0.26, spread=2.0, dur=0.35)

    coach.face(t_coach, "worried")
    _hold_named(coach, t_coach, dur, "arms_crossed", {"head.nod": 6.0})

    _subdivide_shots(S, actors, [
        {"at": 0.0, "on": "leo", "size": 0.72, "height": "chest", "az": -10, "world_az": True, "move": "push", "crash": (max(0.1, t_shatter - 0.35), 9, 0.28), "kick": t_shatter, "shake": (t_shatter, t_shatter + 0.3)},
        {"at": t_shatter + 0.85, "on": ["leo", "rival"], "size": 0.66, "height": "chest", "az": 0, "world_az": True, "move": "push"},
        {"at": t_gasp, "on": "leo", "size": 0.76, "height": "chest", "az": 0, "world_az": True, "move": "push", "punch": t_gasp},
        {"at": max(t_gasp + 0.5, t_flick - 0.35), "on": "rival", "size": 0.64, "height": "chest", "az": 0, "world_az": True, "move": "push", "pose_at": t_flick, "kick": t_flick, "shake": (t_flick, t_flick + 0.3)},
        {"at": t_flick + 0.05, "on": "leo", "size": 0.42, "height": 2.0, "az": 0, "world_az": True, "fov": 74, "move": "pull", "pose_at": t_flick + 0.35},
        {"at": t_coach, "on": "coach", "size": 0.78, "height": "chest", "az": 18, "world_az": True, "move": "push", "whip": "right"},
    ], dur)
    return S


def _build_beat_4():
    b, T0, dur, S, actors = _fresh_scene(4)
    leo = actors["leo"]
    ss = _sent_starts(b)
    t_s1 = _word_time(b, T0, ss[1])
    t_60 = _word_time(b, T0, ss[1] + 14)

    leo.face(0.0, "furious")
    W.walk(leo, 0.0, 0.5, 1.5, scene=S, gait="walk")
    W.turn(leo, 1.5, 0.0, scene=S)
    _hold_named(leo, 1.7, t_s1, "arms_crossed")
    _hold_named(leo, t_s1 + 0.1, dur, "hips", {"head.nod": -8.0})

    _subdivide_shots(S, actors, [
        {"at": 0.0, "on": "leo", "size": 0.78, "height": "chest", "az": 0, "move": "push", "amount": 0.24},
        {"at": t_s1, "on": "leo", "size": 0.76, "height": "chest", "az": 10, "move": "push", "crash": (t_60 - 0.35, 9, 0.24), "punch": t_60},
    ], dur)
    return S


def _build_beat_5():
    b, T0, dur, S, actors = _fresh_scene(5)
    leo = actors["leo"]
    leo.face(0.0, "furious")
    W.walk(leo, 0.0, 1.0, 3.5, scene=S, gait="run")
    W.turn(leo, max(1.0, dur - 1.4), 0.0, scene=S)
    _hold_named(leo, max(1.2, dur - 1.1), dur, "hips")

    _subdivide_shots(S, actors, [
        {"at": 0.0, "on": "leo", "size": 0.48, "height": "chest", "az": 0, "world_az": True, "fov": 74, "move": "push", "follow": True, "pose_at": 0.8},
        {"at": 1.8, "on": "leo", "size": 0.56, "height": "chest", "az": -12, "world_az": True, "fov": 70, "move": "push", "follow": True, "pose_at": 2.6},
        {"at": 4.2, "on": "leo", "size": 0.78, "height": "chest", "az": 10, "world_az": True, "move": "push"},
    ], dur)
    return S


def _build_beat_6():
    b, T0, dur, S, actors = _fresh_scene(6)
    leo = actors["leo"]
    leo.face(0.0, "sus")
    _hold_named(leo, 0.0, dur, "arms_crossed")
    leo.face(max(0.5, dur * 0.5), "furious")
    _subdivide_shots(S, actors, [
        {"at": 0.0, "on": "leo", "size": 0.85, "height": "chest", "az": 0, "move": "push", "amount": 0.28, "dutch": 4.0},
    ], dur, max_span=2.0)
    return S


def _build_beat_7():
    # Kane meteor arrival -> continuous pitched flight charge of 3 Pro Heroes -> brutal 1-swipe wipeout
    b, T0, dur, S, actors = _fresh_scene(7)
    kane, hero, hero2, hero3, maya = actors["kane"], actors["hero"], actors["hero2"], actors["hero3"], actors["maya"]
    ss = _sent_starts(b)
    t_heroes = _word_time(b, T0, ss[1])
    t_bat = _word_time(b, T0, ss[1] + 9)
    t_maya = _word_time(b, T0, ss[2])

    # Kane descends rapidly from sky -> poised levitation inside pole-free lane (x=-4..+7)
    kane.face(0.0, "evil")
    _fly_dash(kane, 0.05, 0.65, (3.5, -2.0, 14.0), (3.5, -2.0, 6.5), pitch=24.0, pose_arms="back", yaw_override=0.0)
    _hover_steady(kane, 0.68, t_bat - 0.22, 3.5, -2.0, 6.5, yaw=0.0, face="evil", pose="hips", tilt=8.0)
    S.effect(0.65, "sparkle", pos=(3.5, -2.0, 7.5), n=6, area=2.2, size=1.1)
    S.effect(0.65, "dust", pos=(3.5, -2.0, 0.0), n=5, size=0.30, spread=2.5, dur=0.4)
    S.effect(0.65, "sfx", name="thud", gain=0.8)

    # 3 Pro Heroes streak continuously skyward in flight pose with >=4.5 stud separation
    for h_actor, p0, p1, yw in (
        (hero, (-7.0, -5.0, 0.0), (-6.0, -2.2, 6.0), -38.0),
        (hero2, (-0.5, -5.0, 0.0), (-0.5, -4.4, 5.6), -15.0),
        (hero3, (8.5, -5.0, 0.0), (7.5, -2.2, 6.0), 38.0),
    ):
        h_actor.face(0.0, "furious")
        _fly_dash(h_actor, t_heroes, max(t_heroes + 0.5, t_bat - 0.05), p0, p1, pitch=54.0, pose_arms="fist_r", yaw_override=yw)

    # Kane coils & unleashes massive backhand sweep -> all 3 blasted onto asphalt cleanly
    _fast_punch(S, kane, t_bat, twist_dir=1, arm="r", face="evil", flash=True, sparks=True, spark_pos=(3.5, -1.5, 7.2), hold_until=t_bat + 0.55)
    S.effect(t_bat, "sfx", name="whoosh", gain=0.8)
    _hover_steady(kane, t_bat + 0.60, dur, 3.5, -2.0, 6.8, yaw=0.0, face="smug", pose="arms_crossed", tilt=6.0)

    for idx_h, (h_actor, p_start, p_crash) in enumerate((
        (hero, (-6.0, -2.2, 6.0), (-10.0, -8.5, 0.0)),
        (hero2, (-0.5, -4.4, 5.6), (-1.5, -9.5, 0.0)),
        (hero3, (7.5, -2.2, 6.0), (10.5, -8.0, 0.0)),
    )):
        h_actor.face(t_bat, "shock")
        _fly_dash(h_actor, t_bat + 0.03, t_bat + 0.34, p_start, p_crash, pitch=-55.0, pose_arms="blast_back", yaw_override=0.0)
        h_actor.ch["root.ground"].key(t_bat + 0.34, 1.0, "linear")
        FL.fall_back(h_actor, t_bat + 0.30, scene=S)
        S.effect(t_bat + 0.35 + idx_h * 0.04, "dust", pos=(p_crash[0], p_crash[1], 0.0), n=4, size=0.28, spread=2.2, dur=0.4)

    maya.face(0.0, "terror")
    _hold_named(maya, 0.0, dur, "shrug", {"torso.pitch": 16.0, "head.nod": -12.0})

    _subdivide_shots(S, actors, [
        {"at": 0.0, "on": "kane", "size": 0.50, "height": 9.5, "az": 10, "fov": 72, "move": "pull", "follow": True, "pose_at": 0.65, "kick": 0.65, "dutch": 5.0},
        {"at": t_heroes, "on": ["hero", "kane", "hero3"], "size": 0.44, "height": 4.8, "az": 0, "world_az": True, "fov": 70, "move": "push", "pose_at": max(t_heroes + 0.4, t_bat - 0.15), "kick": t_bat, "shake": (t_bat, t_bat + 0.35)},
        {"at": t_bat + 0.35, "on": ["hero", "hero2"], "size": 0.56, "height": 2.4, "az": 0, "world_az": True, "move": "pull", "pose_at": t_bat + 0.65},
        {"at": t_maya, "on": "kane", "size": 0.72, "height": 8.8, "az": 0, "world_az": True, "move": "push", "whip": "right"},
        {"at": t_maya + 2.5, "on": "maya", "size": 0.78, "height": "chest", "az": 0, "world_az": True, "move": "push"},
    ], dur)
    return S


def _build_beat_8():
    # Pole-free corridor x in [-4 .. +8]: continuous Superman flight, sustained grapple catch, held KO punch!
    b, T0, dur, S, actors = _fresh_scene(8)
    leo, kane = actors["leo"], actors["kane"]
    ss = _sent_starts(b)
    t_laugh = _word_time(b, T0, ss[1])
    t_rise = _word_time(b, T0, ss[3])
    t_launch = _word_time(b, T0, ss[4] + 10)
    t_shock = _word_time(b, T0, ss[5])
    t_count = _word_time(b, T0, ss[5] + 12)
    t_drop = _word_time(b, T0, ss[6] + 6)
    t_dive_prep = _word_time(b, T0, ss[7])
    t_dive_go = _word_time(b, T0, ss[7] + 6)
    t_catch = _word_time(b, T0, ss[8])
    t_ko_punch = _word_time(b, T0, ss[8] + 9)
    t_crash = _word_time(b, T0, ss[9])

    # L16-L18: Confident walkout -> Kane hovering cleanly over asphalt
    leo.face(0.0, "furious")
    kane.face(0.0, "smug")
    W.walk(leo, 0.0, -1.0, 0.5, scene=S, gait="walk")
    W.turn(leo, 1.5, 0.0, scene=S)
    _hold_named(leo, 1.7, t_launch - 0.25, "hips", {"head.nod": -18.0})
    _hover_steady(kane, 0.0, t_rise, 4.5, -4.5, 6.2, yaw=34.0, face="grin", pose="hips", tilt=8.0)

    # L19: Kane rises smoothly high into sky
    _fly_dash(kane, t_rise, t_rise + 0.55, (4.5, -4.5, 6.2), (4.0, -2.5, 11.5), pitch=-14.0, pose_arms="cross", yaw_override=12.0)
    _hover_steady(kane, t_rise + 0.58, t_shock, 4.0, -2.5, 11.5, yaw=0.0, face="evil", pose="arms_crossed", tilt=6.0)
    S.effect(t_rise, "sfx", name="whoosh", gain=0.6)

    # L20: Leo deep crouch -> explosive 0.75s Superman rocket climb -> aggressive aerial hover ready to chase!
    t_crouch = max(t_rise + 1.0, t_launch - 0.22)
    leo.nospring(["root", "torso", "head", "larm", "rarm", "lleg", "rleg"], t_crouch, dur)
    _pose_raw(leo, t_crouch, {"torso.pitch": 36.0, "head.nod": -25.0, "arms.swing": -48.0}, "out")
    S.effect(t_launch, "dust", pos=(-1.0, 0.5, 0.0), n=5, size=0.28, spread=2.2, dur=0.38)
    S.effect(t_launch, "flash", color="#bae6fd", half=2.0, peak=0.75)
    S.effect(t_launch, "sfx", name="whoosh", gain=0.75)
    t_arr = min(t_shock - 0.1, t_launch + 0.75)
    _fly_dash(leo, t_launch, t_arr, (-1.0, 0.5, 0.0), (-2.5, 0.5, 11.2), pitch=56.0, pose_arms="fist_r", yaw_override=-15.0)
    _hover_steady(leo, t_arr + 0.02, t_shock + 0.20, -2.5, 0.5, 11.2, yaw=-15.0, face="furious", pose="hips", tilt=14.0)

    # L21: High-speed aerial pursuit staying INSIDE pole-free zone (x<=7.5!): Kane jets right while Leo closes in
    kane.face(t_shock, "shock")
    _fly_dash(kane, t_shock + 0.15, t_shock + 0.85, (4.0, -2.5, 11.5), (7.5, -1.5, 13.0), pitch=-16.0, pose_arms="cross", yaw_override=18.0)
    _hover_steady(kane, t_shock + 0.88, t_dive_prep, 7.5, -1.5, 13.0, yaw=18.0, face="smug", pose="arms_crossed", tilt=8.0)
    _fly_dash(leo, t_shock + 0.25, t_drop - 0.1, (-2.5, 0.5, 11.2), (1.8, -0.5, 12.0), pitch=58.0, pose_arms="fist_r", yaw_override=-22.0)

    # L22: Sustained 1.1s accelerating drop (no mid-air sitting!)
    leo.face(t_drop - 0.25, "terror")
    _fly_dash(leo, t_drop, min(t_catch - 0.05, t_drop + 1.15), (1.8, -0.5, 12.0), (2.2, 0.0, 3.8), pitch=-24.0, pose_arms="shrug", yaw_override=0.0, ease_z="in")
    _hover_steady(leo, min(t_catch - 0.04, t_drop + 1.18), t_catch, 2.2, 0.0, 3.8, yaw=0.0, face="terror", pose="shrug", tilt=14.0)

    # L23: Sustained, fierce Kane headfirst diagonal dive strike right down to collision point!
    kane.face(t_dive_prep, "grin")
    _pose_raw(kane, t_dive_prep, {"rarm.swing": -62.0, "larm.swing": 125.0, "torso.pitch": 36.0, "head.nod": -25.0}, "out")
    S.effect(t_dive_go, "sfx", name="whoosh", gain=0.8)
    _fly_dash(kane, t_dive_go, t_catch - 0.02, (7.5, -1.5, 13.0), (5.0, 0.0, 4.1), pitch=64.0, pose_arms="dive_r", yaw_override=38.0, ease_z="in")
    # Kane arrives mid-swing punching right as Leo catches his wrist!
    plan_story._contact(S, leo, kane, t_dive_go, t_crash + 0.35)
    _pose_raw(kane, t_catch, {
        "torso.pitch": 18.0, "torso.twist": -36.0, "rarm.swing": 105.0, "larm.swing": -40.0, "head.turn": 22.0, "root.yaw": 26.0,
    }, "in")
    _pose_raw(kane, t_ko_punch - 0.05, {
        "torso.pitch": 18.0, "torso.twist": -36.0, "rarm.swing": 105.0, "larm.swing": -40.0, "head.turn": 22.0, "root.yaw": 26.0,
    }, "linear")

    # L24: Held wrist-block grapple -> held explosive full-extension counter punch ALL the way to L25!
    leo.face(t_catch, "furious")
    grapple_leo = {
        "torso.pitch": 16.0, "torso.twist": -28.0, "larm.swing": 102.0, "larm.raise": -8.0, "rarm.swing": -55.0, "head.turn": 18.0,
    }
    _pose_raw(leo, t_catch + 0.06, grapple_leo, "out")
    _pose_raw(leo, t_ko_punch - 0.25, grapple_leo, "linear")
    S.effect(t_catch + 0.06, "flash", color="#e0f2fe", half=2.0, peak=0.6)
    S.effect(t_catch + 0.06, "sparkle", pos=(3.6, 0.0, 5.2), n=5, area=1.0, size=0.95)
    # Surge slightly forward into KO haymaker AND HOLD follow-through right to beat end!
    _fly_dash(leo, t_ko_punch - 0.22, t_ko_punch - 0.04, (2.2, 0.0, 3.8), (2.7, 0.0, 4.1), pitch=16.0, pose_arms="back", yaw_override=-22.0)
    _fast_punch(S, leo, t_ko_punch, twist_dir=1, arm="r", face="furious", flash=True, sparks=True, spark_pos=(4.0, 0.0, 5.4), hold_until=dur)

    # L25: Kane blasted diagonally across street cleanly onto x=7.5 (pole-free!), full body framed
    kane.face(t_ko_punch, "shock")
    _fly_dash(kane, t_crash, t_crash + 0.28, (5.0, 0.0, 4.1), (7.5, -1.5, 0.0), pitch=-68.0, pose_arms="blast_back", yaw_override=12.0)
    kane.ch["root.ground"].key(t_crash + 0.28, 1.0, "linear")
    FL.fall_back(kane, t_crash + 0.24, scene=S)
    S.effect(t_crash + 0.30, "dust", pos=(7.5, -1.5, 0.0), n=5, size=0.30, spread=2.5, dur=0.45)
    S.effect(t_crash + 0.30, "sfx", name="thud", gain=0.9)

    _subdivide_shots(S, actors, [
        {"at": 0.0, "on": "leo", "size": 0.72, "height": "ground", "az": 0, "fov": 66, "move": "push", "follow": True},
        {"at": t_laugh, "on": "kane", "size": 0.65, "height": 8.4, "az": 10, "world_az": True, "fov": 58, "move": "push"},
        {"at": t_rise, "on": "kane", "size": 0.54, "height": 13.5, "az": 8, "world_az": True, "fov": 68, "move": "pull", "follow": True, "pose_at": t_rise + 0.55, "dutch": 5.0},
        {"at": max(t_rise + 1.2, t_launch - 1.4), "on": "leo", "size": 0.76, "height": 2.4, "az": -10, "move": "push", "crash": (t_launch - 0.15, 6, 0.32), "kick": t_launch},
        {"at": t_launch + 0.12, "on": "leo", "size": 0.34, "height": 7.5, "az": 10, "fov": 76, "move": "pull", "follow": True, "pose_at": t_launch + 0.38, "whip": "right"},
        {"at": t_arr + 0.05, "on": "leo", "size": 0.64, "height": 14.5, "az": -8, "world_az": True, "fov": 64, "move": "push"},
        {"at": t_shock, "on": "kane", "size": 0.42, "height": 15.8, "az": 6, "world_az": True, "fov": 74, "move": "pull", "follow": True},
        {"at": t_shock + 0.55, "on": "leo", "size": 0.48, "height": 14.4, "az": -8, "world_az": True, "fov": 72, "move": "push", "follow": True, "pose_at": t_shock + 0.90},
        {"at": t_shock + 1.15, "on": ["leo", "kane"], "size": 0.52, "height": 15.2, "az": 0, "world_az": True, "fov": 66, "move": "push"},
        {"at": t_count, "on": "kane", "size": 0.58, "height": 16.8, "az": 6, "world_az": True, "move": "push", "crash": (t_drop - 0.2, 10, 0.3)},
        {"at": t_drop - 0.25, "on": "leo", "size": 0.44, "height": 8.5, "az": 0, "world_az": True, "fov": 74, "move": "pull", "pose_at": t_drop + 0.35},
        {"at": t_dive_prep, "on": "kane", "size": 0.62, "height": 16.5, "az": 8, "world_az": True, "fov": 68, "move": "push", "dutch": -6.0},
        {"at": t_dive_go - 0.05, "on": ["kane", "leo"], "size": 0.46, "height": 8.0, "az": 6, "world_az": True, "fov": 72, "move": "push", "pose_at": t_dive_go + 0.45, "crash": (t_catch - 0.1, 7, 0.42)},
        {"at": t_catch - 0.05, "on": ["leo", "kane"], "size": 0.66, "height": 5.2, "az": 0, "world_az": True, "move": "push", "pose_at": t_ko_punch, "punch": t_catch + 0.06, "kick": t_ko_punch, "shake": (t_ko_punch, t_ko_punch + 0.4), "dutch": 6.0},
        {"at": t_crash + 0.15, "on": "kane", "size": 0.48, "height": 2.4, "az": 0, "world_az": True, "fov": 68, "move": "pull", "pose_at": t_crash + 0.45, "kick": t_crash + 0.28},
        {"at": min(dur - 0.75, t_crash + 1.8), "on": "leo", "size": 0.78, "height": 5.5, "az": -10, "move": "push"},
    ], dur)
    return S


def _build_beat_9():
    # Touchdown beside Maya -> check watch -> 58s green sign -> triumphant finale
    b, T0, dur, S, actors = _fresh_scene(9)
    leo, maya = actors["leo"], actors["maya"]
    ss = _sent_starts(b)
    t_58 = _word_time(b, T0, ss[1])
    t_fin = _word_time(b, T0, ss[2])

    leo.face(0.0, "happy")
    maya.face(0.0, "happy")
    maya.face(max(1.2, t_58 - 0.8), "grin")
    _hold_named(maya, max(1.2, t_58 - 0.8), dur, "both_arms_up")

    _fly_dash(leo, 0.05, 0.35, (4.0, 0.0, 3.2), (4.0, 0.0, 0.0), pitch=22.0, pose_arms="back", yaw_override=0.0)
    leo.ch["root.ground"].key(0.35, 1.0, "linear")
    S.effect(0.35, "dust", pos=(4.0, 0.0, 0.0), n=4, size=0.25, spread=1.8, dur=0.35)
    S.effect(0.35, "sfx", name="thud", gain=0.45)
    leo.nospring(["root", "torso", "head", "larm", "rarm", "lleg", "rleg"], 0.35, dur)
    _pose_raw(leo, 0.45, {"torso.pitch": 20.0, "lleg.swing": 0.0, "rleg.swing": 0.0, "arms.swing": -20.0}, "out")
    _hold_pose(leo, 0.75, t_58 - 0.1, {"torso.pitch": 0.0, "head.nod": -10.0, "rarm.swing": 65.0, "rarm.raise": -18.0, "larm.swing": -8.0})

    leo.face(t_58, "grin")
    _hold_named(leo, t_58 + 0.12, dur, "flex_r")

    _subdivide_shots(S, actors, [
        {"at": 0.0, "on": "leo", "size": 0.72, "height": 2.4, "az": 0, "fov": 64, "move": "push", "follow": True, "kick": 0.35},
        {"at": max(1.5, t_58 - 2.2), "on": "maya", "size": 0.78, "height": "chest", "az": 0, "move": "push"},
        {"at": t_58 - 0.15, "on": "leo", "size": 0.76, "height": "chest", "az": 0, "move": "push", "amount": 0.18, "punch": t_58},
        {"at": t_fin, "on": "leo", "size": 0.85, "height": "chest", "az": 8, "move": "push", "amount": 0.22},
    ], dur)
    return S


_CUSTOM = {
    0: _build_beat_0,
    1: _build_beat_1,
    2: _build_beat_2,
    3: _build_beat_3,
    4: _build_beat_4,
    5: _build_beat_5,
    6: _build_beat_6,
    7: _build_beat_7,
    8: _build_beat_8,
    9: _build_beat_9,
}


def build(index=None):
    i = int(os.environ.get("SEG", "0")) if index is None else index
    S = _CUSTOM[i]()
    for a in S.actors:
        _debob(a)
    return S
