# ============================================================
# 施工篇V23·回流#4封条批（收紧必预演+force留档+初设同收）
# 法：收紧（≤降/≥升/初设/换轨）必对存量干跑，越限拒挂；
#     force=True显式豁免，强制追加gate_breach预警事件；放宽免检
# 纪律：只动set_gate+gate线一行+新回归——四钥匙走线不经set_gate
# ============================================================
import json, math
from dataclasses import dataclass
from hashlib import sha256

MU = (1, -1)

# ---------- 内核v0.3·K1部分（冻结·一字不改） ----------
def combine_code(r, w, d):
    if d not in MU: raise ValueError("方向只能±1")
    return (r << 17) | (w << 1) | (1 if d == 1 else 0)

def release_code(c):
    return (c >> 17, (c >> 1) & 0xFFFF, 1 if c & 1 else -1)

class Registry:
    def __init__(self):
        self.type_of, self.chan_of = {}, {}
    def register(self, acct, typ, chan):
        self.type_of[acct], self.chan_of[acct] = typ, chan

class Whitelist:
    def __init__(self, ver):
        self.ver, self.pairs = ver, set()
    def add(self, reg, a, b):
        if reg.type_of[a] == reg.type_of[b]: raise ValueError("同类禁配（异类约束）")
        if reg.chan_of[a] != reg.chan_of[b]: raise ValueError("跨通道禁配（同通道约束）")
        self.pairs.add((min(a, b), max(a, b)))
    def check(self, a, b):
        return (min(a, b), max(a, b)) in self.pairs

def unpair(wl, a, b):
    key = (min(a, b), max(a, b))
    if key not in wl.pairs: raise ValueError("真空不可再拆（底谓词拒真空）")
    wl.pairs.discard(key)

def nyquist_ok(ticks, f_max):
    if len(ticks) < 2: raise ValueError("采样点不足")
    dt = min(b - a for a, b in zip(ticks, ticks[1:]))
    return (1.0 / dt) >= 2 * f_max

def sample(f, ticks):
    return [(t, f(t)) for t in ticks]

def reconstruct(samples, ok):
    if ok is None: raise ValueError("nyq_ok必填——无校验位禁重构")
    return {"tag": "clean" if ok else "混叠·重构值禁作无损使用", "series": samples}

def sew(nodes, edges):
    indeg = {n: 0 for n in nodes}; adj = {n: [] for n in nodes}
    for a, b in edges:
        adj[a].append(b); indeg[b] += 1
    queue = [n for n in nodes if indeg[n] == 0]; order = []
    while queue:
        n = queue.pop(0); order.append(n)
        for m in adj[n]:
            indeg[m] -= 1
            if indeg[m] == 0: queue.append(m)
    if len(order) != len(nodes): raise ValueError("环检测失败——缝合拒绝")
    return order

@dataclass(frozen=True)
class Leg:
    account: int; mu: int; q: float
    def __post_init__(self):
        if self.mu not in MU: raise ValueError("μ只能±1（三符律）")
        if self.q <= 0: raise ValueError("数量恒正——符号由μ承担")

@dataclass(frozen=True)
class Event:
    eid: int; t: int; legs: tuple; kind: str = "post"; ref: int = 0
    def __post_init__(self):
        if self.kind == "rip" and self.ref == 0: raise ValueError("红冲必带原单引用（RW-312）")
        s = sum(l.mu * l.q for l in self.legs)
        if abs(s) > 1e-9: raise ValueError(f"守恒破坏Σμ·q={s}——拒写（INV-4）")

@dataclass(frozen=True)
class Snapshot:
    upto: int; bal: dict; frame: dict; h: str

class Ledger:
    def __init__(self, reg):
        if reg is None: raise ValueError("Ledger必须注入registry——通道执法必填（DF-2①）")
        self.reg = reg
        self.events, self._next = [], 1
    def post(self, t, legs, kind="post", ref=0):
        legs = tuple(legs)
        for l in legs:
            if l.account not in self.reg.chan_of:
                raise ValueError(f"未注册账号{l.account}——无通道身份（总-208）")
        chans = {self.reg.chan_of[l.account] for l in legs}
        if len(chans) > 1:
            raise ValueError(f"跨通道单据{chans}——Σμ·q无量纲意义（DF-2①）")
        e = Event(self._next, t, legs, kind, ref)
        if self.events and t < self.events[-1].t: raise ValueError("时标单调——append-only时序执法")
        if kind == "rip":
            orig = next(x for x in self.events if x.eid == ref)
            if t < orig.t: raise ValueError("红冲腿时间戳必须≥原单（RW-312）")
        self.events.append(e); self._next += 1
        return e
    def state(self):
        bal = {}
        for e in self.events:
            for l in e.legs:
                bal[l.account] = round(bal.get(l.account, 0.0) + l.mu * l.q, 9)
        return bal
    def replay_hash(self):
        payload = [(e.eid, e.t, e.kind, e.ref, [(l.account, l.mu, l.q) for l in e.legs]) for e in self.events]
        return sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    def snapshot(self, frame):
        return Snapshot(len(self.events), self.state(), dict(frame), self.replay_hash())

def replay_from(snap, led):
    bal = dict(snap.bal)
    for e in led.events[snap.upto:]:
        for l in e.legs:
            bal[l.account] = round(bal.get(l.account, 0.0) + l.mu * l.q, 9)
    return bal

def rollup(led, eids, account):
    total = 0.0
    for eid in eids:
        for l in led.events[eid - 1].legs:
            if l.account == account: total += l.mu * l.q
    n = len(eids)
    return {"total": round(total, 9), "child_count": n, "sqrtN": round(n ** 0.5, 2),
            "tag": "√N=信息损失度（非误差带）·下钻=重构值"}

def drilldown(led, eids):
    return {"detail": [led.events[i - 1].eid for i in eids], "tag": "重构值·禁作无损下钻（INV-8）"}

# ---------- 内核v0.3·K2部分（冻结） ----------
class LedgerK2(Ledger):
    def __init__(self, reg, gate=None):
        super().__init__(reg)
        self.reversed_amt = {}
        self.flow_stopped = False
        self.gate = gate
    def _resolve(self, ref):
        e, depth = self.events[ref - 1], 0
        while e.kind == "rip":
            e = self.events[e.ref - 1]; depth += 1
        return e, depth
    def post(self, t, legs, kind="post", ref=0):
        if self.gate is not None:
            self.gate.check_post(t)
        if self.flow_stopped and kind == "post":
            raise ValueError("已停流——禁新业务账（级联·停流执法）")
        if kind == "rip":
            if not (1 <= ref <= len(self.events)):
                raise ValueError(f"红冲引用无效ref={ref}（RW-312）")
            X = self.events[ref - 1]
            O, dX = self._resolve(ref)
            x_legs = {l.account: l for l in X.legs}
            for l in legs:
                if l.account not in x_legs:
                    raise ValueError(f"镜像违规：账号{l.account}不在被冲单#{ref}腿中")
                if l.mu != -x_legs[l.account].mu:
                    raise ValueError(f"镜像违规：账号{l.account}方向应为{-x_legs[l.account].mu}（RW-312）")
                if l.q > x_legs[l.account].q + 1e-9:
                    raise ValueError(f"镜像违规：账号{l.account}量{l.q}超被冲腿{x_legs[l.account].q}")
            o_q = {l.account: l.q for l in O.legs}
            if (dX + 1) % 2 == 1:
                for l in legs:
                    cur = self.reversed_amt.get((O.eid, l.account), 0.0)
                    if cur + l.q > o_q[l.account] + 1e-9:
                        raise ValueError(f"超额红冲：#{O.eid}账号{l.account}已冲{cur}+本次{l.q}>原始{o_q[l.account]}")
            else:
                for l in legs:
                    cur = self.reversed_amt.get((O.eid, l.account), 0.0)
                    if cur - l.q < -1e-9:
                        raise ValueError(f"超额复记：#{O.eid}账号{l.account}净冲{cur}<本次复记{l.q}")
        e = super().post(t, legs, kind, ref)
        if kind == "rip":
            O, dX = self._resolve(ref)
            sign = 1.0 if (dX + 1) % 2 == 1 else -1.0
            for l in legs:
                k = (O.eid, l.account)
                self.reversed_amt[k] = round(self.reversed_amt.get(k, 0.0) + sign * l.q, 9)
        return e

class PeriodGate:
    def __init__(self, gran=(10, 100, 1000, 10000)):
        if len(gran) != 4: raise ValueError("四级排程——必须四级")
        self.gran = tuple(gran)
        self.sealed = [set() for _ in gran]
    def period_of(self, t, lv):
        return t // self.gran[lv]
    def close(self, t, lv):
        p = self.period_of(t, lv)
        if p in self.sealed[lv]:
            raise ValueError(f"L{lv+1}周期{p}已封——不可重复封账（编号不复用）")
        if lv > 0:
            lo, hi = p * self.gran[lv], (p + 1) * self.gran[lv]
            for v in range(lv):
                for pp in range(lo // self.gran[v], hi // self.gran[v]):
                    if pp not in self.sealed[v]:
                        raise ValueError(f"级联前置违规：L{v+1}周期{pp}未封——先封低级再封L{lv+1}")
        self.sealed[lv].add(p)
        return p
    def check_post(self, t):
        for lv in range(4):
            if self.period_of(t, lv) in self.sealed[lv]:
                raise ValueError(f"t={t}落入已封L{lv+1}周期——封账后禁补记（TC-3）")
    def winding(self, lv=0):
        return len(self.sealed[lv])
    def current_period(self, lv=0):
        return self.winding(lv) + 1

class CascadeGuardK2:
    STEPS = ("停流", "清残", "封账", "散组织")
    def __init__(self, led):
        self.led, self.step, self.final_snap = led, 0, None
    def advance(self, name):
        if self.step >= 4:
            raise ValueError("级联已毕——不可再进")
        if name != self.STEPS[self.step]:
            raise ValueError(f"乱序拒绝：当前步={self.STEPS[self.step]}，收到'{name}'")
        if name == "停流":
            self.led.flow_stopped = True
        if name == "清残":
            nonzero = {a: v for a, v in self.led.state().items() if abs(v) > 1e-9}
            if nonzero:
                raise ValueError(f"清残拒进：余额悬空{nonzero}——先红冲清零（带系数删点=假死）")
        if name == "封账":
            self.final_snap = self.led.snapshot(frame={"cascade": "总-191封账"})
        self.step += 1
        return name

# ===== 内核v0.3结束（冻结） =====

# ---------- K2.5扩展 v0.3+增补页#2+回流#4封条 ----------
@dataclass(frozen=True)
class RelationEvent:
    eid: int; t: int; rkind: str; payload: dict

class RelationLedger(LedgerK2):
    def __init__(self, reg, tau_acct):
        super().__init__(reg)
        self.tau = tau_acct
        self.revents = []
        self.plans = {}
        self.seq_edges = []
        self.gates = {}
        self.archived = False
    def _chk_write(self):
        if self.archived:
            raise ValueError("已散组织——账本只读（档案态·只读锁·增补页#2）")
    def decomp(self, t, plan_id, parent_legs, specs):
        self._chk_write()
        if self.flow_stopped:
            raise ValueError("已停流——禁挂新计划（新承诺禁入·封条①）")
        if abs(sum(l.mu * l.q for l in parent_legs)) > 1e-9:
            raise ValueError("父单不守恒——禁分解（INV-4）")
        agg = {}
        for spec in specs:
            for (a, mu, q) in spec["legs"]:
                k = (a, mu); agg[k] = round(agg.get(k, 0.0) + q, 9)
        pagg = {(l.account, l.mu): l.q for l in parent_legs}
        for k, q in agg.items():
            if k not in pagg:
                raise ValueError(f"分解违规：腿{k}不在父单中——子不得引入父外腿")
            if abs(q - pagg[k]) > 1e-9:
                raise ValueError(f"分解不平：腿{k}子{q}≠父{pagg[k]}——拒挂")
        for k in pagg:
            if k not in agg:
                raise ValueError(f"分解不平：父腿{k}无子承接——拒挂")
        self._gate_precheck(t, list(parent_legs))
        self.revents.append(RelationEvent(len(self.revents) + 1, t, "decomp",
            {"plan": plan_id, "parent": [[l.account, l.mu, l.q] for l in parent_legs],
             "specs": specs}))
        self.plans[plan_id] = {"parent": list(parent_legs),
                               "specs": {s["sid"]: s["legs"] for s in specs},
                               "done": set()}
        return plan_id
    def post_child(self, t, plan_id, sid, legs):
        self._chk_write()
        p = self.plans[plan_id]
        if sid in p["done"]:
            raise ValueError(f"规格{sid}已完成——禁重复完成")
        declared = {(l.account, l.mu): round(l.q, 9) for l in legs}
        expect = {(a, mu): round(q, 9) for (a, mu, q) in p["specs"][sid]}
        if declared != expect:
            raise ValueError(f"子单与规格不符：声明{declared}≠规格{expect}")
        s = sum(l.mu * l.q for l in legs)
        comp = [Leg(self.tau, -1 if s > 0 else +1, abs(s))] if abs(s) > 1e-9 else []
        if self.gate is not None:
            self.gate.check_post(t)
        e = Ledger.post(self, t, list(legs) + comp)
        p["done"].add(sid)
        return e
    def transit_of(self, plan_id):
        p = self.plans[plan_id]
        rem = {(l.account, l.mu): l.q for l in p["parent"]}
        for sid in p["done"]:
            for (a, mu, q) in p["specs"][sid]:
                k = (a, mu); rem[k] = round(rem[k] - q, 9)
        return {k: v for k, v in rem.items() if abs(v) > 1e-9}
    def in_flight(self, account):
        total = 0.0
        for p in self.plans.values():
            for sid, legs in p["specs"].items():
                if sid in p["done"]: continue
                for (a, mu, q) in legs:
                    if a == account: total += mu * q
        return round(total, 9)
    def seq(self, t, edges):
        self._chk_write()
        known = {e.eid for e in self.events} | {r.eid for r in self.revents}
        for a, b in edges:
            if a not in known or b not in known:
                raise ValueError(f"序边端点未注册：({a},{b})")
        nodes = known | {x for ed in edges for x in ed}
        sew(nodes, self.seq_edges + list(edges))
        self.revents.append(RelationEvent(len(self.revents) + 1, t, "seq", {"edges": [list(e) for e in edges]}))
        self.seq_edges += list(edges)
        return edges
    def impact(self, eid):
        out, frontier = {eid}, [eid]
        while frontier:
            n = frontier.pop(0)
            for (a, b) in self.seq_edges:
                if a == n and b not in out:
                    out.add(b); frontier.append(b)
        for pid, p in self.plans.items():
            peid = next((r.eid for r in self.revents if r.payload.get("plan") == pid), None)
            if peid == eid:
                for sid in p["specs"]:
                    out.add(f"{pid}/{sid}")
        return out
    def set_gate(self, t, gate_id, account, direc, threshold, force=False):
        # ===== 回流#4封条：收紧必预演（三款） =====
        self._chk_write()
        if direc not in ("≤", "≥"): raise ValueError("门闸方向只能≤或≥")
        tighten, stock, flight, gap = True, 0.0, 0.0, None
        if gate_id in self.gates:                       # 已有闸：按方向判收紧
            _, pa, pd, pth = self.gates[gate_id][-1]
            if pa == account and pd == direc:
                if direc == "≤" and threshold >= pth - 1e-9: tighten = False
                if direc == "≥" and threshold <= pth + 1e-9: tighten = False
            # 换轨（改向/改户）必检；初设（无hist）必检——初设同收
        if tighten:                                     # 第一款：对存量干跑新阈值
            flight = self.in_flight(account)
            stock = round(self.state().get(account, 0.0) + flight, 9)
            if direc == "≤" and stock > threshold + 1e-9: gap = round(stock - threshold, 9)
            if direc == "≥" and stock < threshold - 1e-9: gap = round(threshold - stock, 9)
            if gap is not None and not force:
                raise ValueError(f"收紧拒挂：存量{stock}(含在途{flight})违反新阈{direc}{threshold}·缺口{gap}（收紧必预演·回流#4）")
        self.gates.setdefault(gate_id, []).append((t, account, direc, threshold))
        self.revents.append(RelationEvent(len(self.revents) + 1, t, "gate",
            {"gid": gate_id, "acct": account, "direc": direc, "th": threshold}))
        if gap is not None:                             # 第二款：force自首必留档
            self.revents.append(RelationEvent(len(self.revents) + 1, t, "gate_breach",
                {"gid": gate_id, "acct": account, "direc": direc, "th": threshold,
                 "stock": stock, "gap": gap, "by": "force"}))
    def _gate_precheck(self, t, legs):
        for gid, hist in self.gates.items():
            _, acct, direc, th = hist[-1]
            bal = self.state().get(acct, 0.0)
            flight = self.in_flight(acct)
            contrib = sum(l.mu * l.q for l in legs if l.account == acct)
            if abs(contrib) < 1e-9: continue
            proj = round(bal + contrib + flight, 9)
            if direc == "≤" and proj > th + 1e-9:
                raise ValueError(f"门闸{gid}拒收：预演{proj}(含在途{flight})>阈值{th}")
            if direc == "≥" and proj < th - 1e-9:
                raise ValueError(f"门闸{gid}拒收：预演{proj}(含在途{flight})<阈值{th}")
    def post(self, t, legs, kind="post", ref=0):
        self._chk_write()
        self._gate_precheck(t, list(legs))
        return super().post(t, legs, kind, ref)
    def replay_hash(self):
        payload = [("E", e.eid, e.t, e.kind, e.ref, [[l.account, l.mu, l.q] for l in e.legs]) for e in self.events]
        payload += [("R", r.eid, r.t, r.rkind, r.payload) for r in self.revents]
        return sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()

# ---------- 增补页#2·只读锁守卫 ----------
class CascadeGuardK25(CascadeGuardK2):
    def __init__(self, led):
        if not hasattr(led, "archived"):
            raise ValueError("只读锁需要带archived位的账本——请用RelationLedger（构造即执法）")
        super().__init__(led)
    def advance(self, name):
        r = super().advance(name)
        if name == "散组织":
            self.led.archived = True
        return r

# ===== 扩展层结束（lint扫描至此·施-001） =====

def make_reg():
    reg = Registry()
    for a, ty in [(1001, 1), (2001, 2), (3001, 3), (4001, 4), (7001, 9)]:
        reg.register(a, typ=ty, chan=1)
    return reg

def _reject(fn, *a, **kw):
    try:
        fn(*a, **kw)
        raise AssertionError("应拒未拒——执法缺失")
    except ValueError as ve:
        return str(ve)

# ---------- 回归：四把钥匙 ----------
def test_k1_regression():
    print("【K1回归】钥匙一")
    led = Ledger(make_reg())
    for t in range(1, 11):
        led.post(t, [Leg(1001, +1, 1.0), Leg(2001, -1, 1.0)])
    h = led.replay_hash()[:16]
    print("  hash:", h)
    return h == "5a4c3f5ef4bd5993"

def test_k2_regression():
    print("【K2回归】钥匙二（冻结守卫·原走线）")
    led = LedgerK2(make_reg())
    E = led.post(1, [Leg(1001, +1, 5.0), Leg(2001, -1, 5.0)])
    g = CascadeGuardK2(led)
    g.advance("停流")
    led.post(3, [Leg(1001, -1, 5.0), Leg(2001, +1, 5.0)], kind="rip", ref=E.eid)
    g.advance("清残"); g.advance("封账"); g.advance("散组织")
    h = g.final_snap.h[:16]
    print("  级联hash:", h)
    return h == "c335c712a43dee6e"

def test_key3():
    print("【钥匙三】K2.5关系账本不变量")
    led = RelationLedger(make_reg(), tau_acct=7001)
    led.post(1, [Leg(1001, +1, 1.0), Leg(2001, -1, 1.0)])
    led.decomp(2, "P", [Leg(3001, +1, 2.0), Leg(4001, -1, 2.0)],
               [{"sid": "s1", "legs": [[3001, 1, 1.0]]},
                {"sid": "s2", "legs": [[3001, 1, 1.0]]},
                {"sid": "s3", "legs": [[4001, -1, 2.0]]}])
    h = led.replay_hash()[:16]
    print("  K2.5 hash:", h)
    return h == "e5a32f311a74bedc"

def test_deadlock_release():
    print("【死锁解除走线】钥匙四——带在途级联四步（K25守卫）")
    led = RelationLedger(make_reg(), tau_acct=7001)
    E1 = led.post(1, [Leg(1001, +1, 5.0), Leg(2001, -1, 5.0)])
    led.decomp(2, "Q", [Leg(3001, +1, 2.0), Leg(4001, -1, 2.0)],
               [{"sid": "q1", "legs": [[3001, 1, 1.0]]},
                {"sid": "q2", "legs": [[3001, 1, 1.0]]},
                {"sid": "q3", "legs": [[4001, -1, 2.0]]}])
    led.post_child(3, "Q", "q1", [Leg(3001, +1, 1.0)])
    g = CascadeGuardK25(led)
    g.advance("停流")
    ve = _reject(led.decomp, 4, "R", [Leg(3001, +1, 1.0), Leg(4001, -1, 1.0)],
                 [{"sid": "r1", "legs": [[3001, 1, 1.0], [4001, -1, 1.0]]}])
    print("  封条①✓:", ve)
    led.post_child(4, "Q", "q2", [Leg(3001, +1, 1.0)])
    led.post_child(5, "Q", "q3", [Leg(4001, -1, 2.0)])
    print("  封条②✓ 停流后完成在途·τ=", led.transit_of("Q"), "·7001:", led.state().get(7001))
    led.post(6, [Leg(1001, -1, 5.0), Leg(2001, +1, 5.0)], kind="rip", ref=1)
    led.post(7, [Leg(3001, -1, 1.0), Leg(7001, +1, 1.0)], kind="rip", ref=2)
    led.post(8, [Leg(3001, -1, 1.0), Leg(7001, +1, 1.0)], kind="rip", ref=3)
    led.post(9, [Leg(4001, +1, 2.0), Leg(7001, -1, 2.0)], kind="rip", ref=4)
    g.advance("清残"); g.advance("封账"); g.advance("散组织")
    h = g.final_snap.h[:16]
    print("  完整级联hash:", h)
    return h == "8bef99fb0aa53a0f"

def test_relation_line():
    led = RelationLedger(make_reg(), tau_acct=7001)
    parent = [Leg(1001, -1, 5.0), Leg(2001, +1, 5.0)]
    _reject(led.decomp, 1, "F", parent, [{"sid": "c1", "legs": [[1001, -1, 4.5]]}, {"sid": "c2", "legs": [[2001, 1, 5.0]]}])
    led.decomp(1, "F", parent, [{"sid": "c1", "legs": [[1001, -1, 5.0]]}, {"sid": "c2", "legs": [[2001, +1, 5.0]]}])
    led.post_child(2, "F", "c1", [Leg(1001, -1, 5.0)])
    led.post_child(3, "F", "c2", [Leg(2001, +1, 5.0)])
    ok = led.transit_of("F") == {} and abs(led.state().get(7001, 0.0)) < 1e-9
    print("【回归·关系线】", "全绿✓" if ok else "⛔")
    return ok

def test_seq_line():
    led = RelationLedger(make_reg(), tau_acct=7001)
    e1 = led.post(1, [Leg(1001, +1, 1.0), Leg(2001, -1, 1.0)])
    e2 = led.post(2, [Leg(1001, +1, 1.0), Leg(2001, -1, 1.0)])
    led.seq(3, [(e1.eid, e2.eid)])
    _reject(led.seq, 4, [(e2.eid, e1.eid)])
    ok = led.impact(e1.eid) == {1, 2}
    print("【回归·序线】", "全绿✓" if ok else "⛔")
    return ok

def test_gate_line():
    led = RelationLedger(make_reg(), tau_acct=7001)
    led.set_gate(1, "g1", 3001, "≤", 9.0)
    led.post(2, [Leg(3001, +1, 5.0), Leg(4001, -1, 5.0)])
    led.decomp(3, "H", [Leg(3001, +1, 3.0), Leg(4001, -1, 3.0)],
               [{"sid": "d1", "legs": [[3001, 1, 1.5]]},
                {"sid": "d2", "legs": [[3001, 1, 1.5]]},
                {"sid": "d3", "legs": [[4001, -1, 3.0]]}])
    led.post_child(4, "H", "d1", [Leg(3001, +1, 1.5)])
    _reject(led.post, 5, [Leg(3001, +1, 2.0), Leg(4001, -1, 2.0)])
    led.set_gate(6, "g1", 3001, "≤", 11.0)
    led.post(7, [Leg(3001, +1, 2.0), Leg(4001, -1, 2.0)])
    led.set_gate(8, "g2", 2001, "≥", 9.0, force=True)
    print("  g2初设走force✓（初设同收：存量0.0<9.0·缺口9.0留档）")
    _reject(led.post, 9, [Leg(2001, +1, 8.0), Leg(1001, -1, 8.0)])
    led.post(10, [Leg(2001, +1, 9.0), Leg(1001, -1, 9.0)])
    led.post_child(11, "H", "d2", [Leg(3001, +1, 1.5)])
    led.post_child(12, "H", "d3", [Leg(4001, -1, 3.0)])
    ok = led.transit_of("H") == {}
    print("【回归·门闸线】", "全绿✓" if ok else "⛔")
    return ok

def test_readonly_lock():
    print("【只读锁】散组织后六路全封")
    led = RelationLedger(make_reg(), tau_acct=7001)
    g = CascadeGuardK25(led)
    g.advance("停流"); g.advance("清残"); g.advance("封账"); g.advance("散组织")
    paths = []
    paths.append(("post", _reject(led.post, 10, [Leg(1001, +1, 1.0), Leg(2001, -1, 1.0)])))
    paths.append(("rip", _reject(led.post, 11, [Leg(1001, -1, 1.0), Leg(2001, +1, 1.0)], kind="rip", ref=1)))
    paths.append(("decomp", _reject(led.decomp, 12, "Z", [Leg(1001, +1, 1.0), Leg(2001, -1, 1.0)],
                 [{"sid": "z1", "legs": [[1001, 1, 1.0], [2001, -1, 1.0]]}])))
    paths.append(("post_child", _reject(led.post_child, 13, "Z", "z1", [Leg(1001, +1, 1.0), Leg(2001, -1, 1.0)])))
    paths.append(("seq", _reject(led.seq, 14, [(1, 2)])))
    paths.append(("set_gate", _reject(led.set_gate, 15, "gz", 3001, "≤", 1.0)))
    for name, msg in paths:
        print(f"  {name}拒✓:", msg[:30])
    led2 = RelationLedger(make_reg(), tau_acct=7001)
    try:
        CascadeGuardK25(LedgerK2(make_reg()))
        raise AssertionError("构造即执法缺失")
    except ValueError as ve:
        print("  守卫构造检查✓:", str(ve)[:36])
    return all("只读" in msg or "散组织" in msg for _, msg in paths)

def test_reflow3_regression():
    print("【回流#3·回归固化】对冲双单·散组织后rip")
    led = RelationLedger(make_reg(), tau_acct=7001)
    led.post(1, [Leg(1001, +1, 5.0), Leg(2001, -1, 5.0)])
    led.post(2, [Leg(1001, -1, 5.0), Leg(2001, +1, 5.0)])
    g = CascadeGuardK25(led)
    g.advance("停流"); g.advance("清残"); g.advance("封账"); g.advance("散组织")
    ve = _reject(led.post, 10, [Leg(1001, -1, 5.0), Leg(2001, +1, 5.0)], kind="rip", ref=1)
    print("  上轮⚠️→本轮拒✓:", ve)
    ok = led.state() == {1001: 0.0, 2001: 0.0}
    print("  state冻结:", led.state(), "→", "✓" if ok else "⛔")
    return ok

# ---------- 回流#4·封条回归（收紧必预演六点） ----------
def test_reflow4_regression():
    print("【回流#4·封条回归】收紧必预演（初设同收+force留档+放宽免检）")
    # ① 收紧默认拒 + 红冲出口（死锁解除证明）
    led = RelationLedger(make_reg(), tau_acct=7001)
    led.set_gate(1, "g1", 3001, "≤", 9.0)
    E = led.post(2, [Leg(3001, +1, 8.0), Leg(4001, -1, 8.0)])
    ve1 = _reject(led.set_gate, 3, "g1", 3001, "≤", 7.0)
    print("  封条①收紧拒✓:", ve1)
    led.post(4, [Leg(3001, -1, 8.0), Leg(4001, +1, 8.0)], kind="rip", ref=E.eid)
    led.set_gate(5, "g1", 3001, "≤", 7.0)
    ok1 = [(t, th) for t, _, _, th in led.gates["g1"]] == [(1, 9.0), (5, 7.0)]
    print("  红冲出口✓ 清存量后免force降闸·chain:", [(t, th) for t, _, _, th in led.gates["g1"]])
    # ② force自首留档
    led2 = RelationLedger(make_reg(), tau_acct=7001)
    led2.set_gate(1, "g1", 3001, "≤", 9.0)
    led2.post(2, [Leg(3001, +1, 8.0), Leg(4001, -1, 8.0)])
    led2.set_gate(3, "g1", 3001, "≤", 7.0, force=True)
    br = [r for r in led2.revents if r.rkind == "gate_breach"]
    ok2 = br and br[-1].payload["stock"] == 8.0 and br[-1].payload["gap"] == 1.0
    print("  封条②force自首✓ breach:", br[-1].payload if br else "缺")
    ve2 = _reject(led2.post, 4, [Leg(3001, +1, 0.5), Leg(4001, -1, 0.5)])
    print("    后续新单拒:", ve2, "——案卷里breach可答'为何突然全拒'")
    # ③ 操纵链断死（核心判例）
    led3 = RelationLedger(make_reg(), tau_acct=7001)
    led3.set_gate(1, "g1", 3001, "≤", 9.0)
    led3.post(2, [Leg(3001, +1, 8.0), Leg(4001, -1, 8.0)])
    _reject(led3.post, 3, [Leg(3001, +1, 2.0), Leg(4001, -1, 2.0)])
    led3.set_gate(4, "g1", 3001, "≤", 11.0)
    E5 = led3.post(5, [Leg(3001, +1, 2.0), Leg(4001, -1, 2.0)])
    ve3 = _reject(led3.set_gate, 6, "g1", 3001, "≤", 9.0)
    chain3 = [(t, th) for t, _, _, th in led3.gates["g1"]]
    ok3 = chain3 == [(1, 9.0), (4, 11.0)]
    print("  封条③操纵链断死✓ 降回被拒:", ve3)
    print("    chain=", chain3, "——拒挂不写入·闸停11.0=抬横杆的铁证")
    led3.post(7, [Leg(3001, -1, 2.0), Leg(4001, +1, 2.0)], kind="rip", ref=E5.eid)
    led3.set_gate(8, "g1", 3001, "≤", 9.0)
    print("    先下来（红冲）再放横杆✓ chain:", [(t, th) for t, _, _, th in led3.gates["g1"]])
    # ④ 初设同收
    led4 = RelationLedger(make_reg(), tau_acct=7001)
    led4.post(1, [Leg(2001, +1, 9.0), Leg(1001, -1, 9.0)])
    ve4 = _reject(led4.set_gate, 2, "g2", 2001, "≥", 12.0)
    led4.set_gate(2, "g2", 2001, "≥", 12.0, force=True)
    br4 = [r for r in led4.revents if r.rkind == "gate_breach"]
    ok4 = br4 and br4[-1].payload["gap"] == 3.0
    print("  封条④初设同收✓ 拒:", ve4, "| force缺口:", br4[-1].payload["gap"] if br4 else "缺")
    # ⑤ 放宽免检零breach + 换轨必检
    led5 = RelationLedger(make_reg(), tau_acct=7001)
    led5.set_gate(1, "g1", 3001, "≤", 9.0)
    led5.post(2, [Leg(3001, +1, 8.0), Leg(4001, -1, 8.0)])
    led5.set_gate(3, "g1", 3001, "≤", 11.0)
    ok5 = not any(r.rkind == "gate_breach" for r in led5.revents)
    print("  封条⑤放宽免检✓ 零breach（方向感执法）")
    ve5 = _reject(led5.set_gate, 4, "g1", 3001, "≥", 9.0)
    print("    换轨≤→≥必检拒✓:", ve5)
    # ⑥ 只读锁压force（法条优先级）
    led6 = RelationLedger(make_reg(), tau_acct=7001)
    g6 = CascadeGuardK25(led6)
    g6.advance("停流"); g6.advance("清残"); g6.advance("封账"); g6.advance("散组织")
    ve6 = _reject(led6.set_gate, 10, "gz", 3001, "≤", 1.0, force=True)
    ok6 = "只读" in ve6
    print("  封条⑥只读锁压force✓:", ve6)
    return all([ok1, ok2, ok3, ok4, ok5, ok6])

# ---------- 主流程 ----------
def main():
    k1 = test_k1_regression(); print()
    k2 = test_k2_regression(); print()
    k3 = test_key3(); print()
    k4 = test_deadlock_release(); print()
    rel = test_relation_line()
    seq = test_seq_line()
    gate = test_gate_line(); print()
    ro = test_readonly_lock(); print()
    r3 = test_reflow3_regression(); print()
    r4 = test_reflow4_regression(); print()
    ok = all([k1, k2, k3, k4, rel, seq, gate, ro, r3, r4])
    print(f"=== 封条批判读行：K1{'✓' if k1 else '⛔'}|K2{'✓' if k2 else '⛔'}|钥匙三{'✓' if k3 else '⛔'}|钥匙四{'✓' if k4 else '⛔'}|关系{'✓' if rel else '⛔'}|序{'✓' if seq else '⛔'}|门闸{'✓' if gate else '⛔'}|只读锁{'✓' if ro else '⛔'}|#3固化{'✓' if r3 else '⛔'}|回流#4封条{'✓' if r4 else '⛔'} ===")
    return "封条批执法记录已出·回流#4四步闭环" if ok else "存在红灯——回流"

print(main())

# ---------- lint（施-001） ----------
FORBIDDEN = ["元", "仓库", "库位", "部门", "科目", "员工", "货物", "单价", "金额", "公斤", "小时"]
def lint_kernel(src):
    kernel = src.split("扩展层结束")[0]
    hits = [w for w in FORBIDDEN if w in kernel]
    if hits: raise AssertionError(f"内核尺度词污染：{hits}")
    return True
try:
    with open(__file__, encoding="utf-8") as fp:
        print("lint(施-001):", lint_kernel(fp.read()))
except NameError:
    print("lint跳过（在线环境无__file__·属正常）")
