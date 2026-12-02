"""Compare related views in the same host and integrated build."""

from collections import defaultdict
import json

from ledger_media import evidence_path, image_size
from ledger_notes import claim, objects, stable_id


PHASES = ("forward", "reverse", "interrupted")
DIRECTIONS = ("up", "down", "left", "right", "none", "mixed")
PIXEL_TOLERANCE = 1


def mapping(value, field, keys=None):
    if not isinstance(value, dict) or (keys is not None and value.keys() != set(keys)):
        raise ValueError(f"{field} · 填写覆盖全部登记项的对象")
    return value


def finite(value):
    return type(value) in (int, float) and -float("inf") < value < float("inf")


def numbers(value, field, keys):
    fields = mapping(value, field, keys)
    if not all(finite(number) for number in fields.values()):
        raise ValueError(f"{field} · 填写实测数值")
    return fields


def observed_direction(points, field):
    if not isinstance(points, list) or len(points) != 2 or not all(
            isinstance(point, list) and len(point) == 2 and all(map(finite, point)) for point in points):
        raise ValueError(f"{field} · 填写同一物件在两个录像帧上的 [x, y]")
    x, y = (after - before for before, after in zip(*points))
    return travel_direction(x, y)


def travel_direction(x, y):
    horizontal = abs(x) > PIXEL_TOLERANCE
    vertical = abs(y) > PIXEL_TOLERANCE
    if horizontal and vertical:
        return "mixed"
    if horizontal:
        return "right" if x > 0 else "left"
    if vertical:
        return "down" if y > 0 else "up"
    return "none"


def traced_direction(trace, field):
    trace = mapping(trace, field)
    claim(trace.get("layer"), f"{field}.layer")
    instant = trace.get("instant", False)
    samples = trace.get("samples")
    if (type(instant) is not bool or not isinstance(samples, list) or len(samples) < (2 if instant else 3)
            or not all(isinstance(sample, list) and len(sample) == 4 and all(map(finite, sample[:3]))
                       for sample in samples)):
        raise ValueError(f"{field}.samples · 位置未确认；记录变化图层在切换途中的时间、X、Y 和变化值")
    times, xs, ys, signals = zip(*samples)
    if times[0] < 0 or any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError(f"{field}.samples · 使用不同且递增的帧时间")

    def excursion(values):
        low, high = min(values), max(values)
        return high - low if values.index(low) < values.index(high) else low - high

    direction = travel_direction(excursion(xs), excursion(ys))
    if instant and direction != "none":
        raise ValueError(f"{field}.instant · 观测到位移，须记录切换途中的帧")
    if direction == "none":
        claim(trace.get("signal"), f"{field}.signal")
        if not all(finite(value) or isinstance(value, str) and value.strip() for value in signals) or len(set(signals)) < 2:
            raise ValueError(f"{field}.samples · 方向未知；同一图层须有可见变化或实际状态切换的读数")
    return direction


class Continuity:
    def __init__(self, evidence_pass):
        self.evidence = evidence_pass
        ledger = evidence_pass.ledger
        self.data = ledger.data
        self.intake = ledger.reference_intake or {}
        self.protocol = self.intake.get("continuityProtocol", 1 if "continuityPlan" in self.data else 0)
        self.cases = {case["id"]: case for case in objects(self.data.get("index")) if stable_id(case.get("id"))}
        self.family_cases = defaultdict(set)
        self.groups = defaultdict(list)
        self.hosts = defaultdict(set)
        self.temporal = set()
        self.revisions = defaultdict(dict)
        self.inventories = {}
        self.contracts = {}
        self.plans = self.data.get("continuityPlan", [])
        for case, row in self.cases.items():
            if stable_id(row.get("family")):
                self.family_cases[row["family"]].add(case)
        for context in objects(self.data.get("controlPlan")):
            host, cases = context.get("host"), context.get("cases")
            if isinstance(host, str) and isinstance(cases, list):
                for case in cases:
                    if stable_id(case):
                        self.hosts[case].add(host)
        for row in objects(self.data.get("entries")):
            case, key = row.get("case"), row.get("id")
            if stable_id(case) and stable_id(key):
                self.revisions[case][key] = row.get("revision")
                if row.get("temporal") is True:
                    self.temporal.add(case)
        for plan in objects(self.plans):
            if isinstance(plan.get("cases"), list):
                for case in plan["cases"]:
                    if stable_id(case):
                        self.groups[case].append(plan)

    def peers(self, case, host):
        family = self.cases.get(case, {}).get("family")
        if not stable_id(family):
            return set()
        return {key for key in self.family_cases[family] if key != case
                and (not self.hosts[key] or host in self.hosts[key])}

    def contract(self, row):
        if id(row) in self.contracts:
            return self.contracts[id(row)]
        key = row["id"]
        where = f"continuityPlan.{key}"
        host = claim(row.get("host"), f"{where}.host")
        cases = row.get("cases")
        if not isinstance(cases, list) or not cases or not all(
                stable_id(case) and case in self.cases for case in cases) or len(set(cases)) != len(cases):
            raise ValueError(f"{where}.cases · 关联已登记的清单项")
        included = set(cases)
        for case in cases:
            missing = self.peers(case, host) - included
            if missing:
                raise ValueError(f"{where}.cases · 同一宿主的同类状态也须纳入（{', '.join(sorted(missing))}）")
        states = mapping(row.get("states"), f"{where}.states")
        if len(states) < min(len(cases), 2) or not all(stable_id(state) for state in states):
            raise ValueError(f"{where}.states · 登记同组状态的稳定 ID 和入口，兼顾有差异的样本")
        entries = {claim(entry, f"{where}.states.{state}") for state, entry in states.items()}
        if len(entries) != len(states):
            raise ValueError(f"{where}.states · 写出每个状态各自的进入或切换动作")
        switch = row.get("switch")
        if "switch" in row:
            if len(states) < 2 or "independent" in row:
                raise ValueError(f"{where}.switch · 切换场景须登记至少两个状态")
            switch = mapping(switch, f"{where}.switch")
            directions = mapping(switch.get("directions"), f"{where}.switch.directions", PHASES)
            if any(direction not in DIRECTIONS for direction in directions.values()):
                raise ValueError(f"{where}.switch.directions · 填写 up、down、left、right、none 或 mixed")
            claim(switch.get("steps"), f"{where}.switch.steps")
            if "locator" in switch:
                claim(switch["locator"], f"{where}.switch.locator")
        else:
            claim(row.get("independent"), f"{where}.independent")
        if len(states) > 1:
            anchors = mapping(row.get("anchors"), f"{where}.anchors")
            if not anchors or not all(stable_id(anchor) for anchor in anchors):
                raise ValueError(f"{where}.anchors · 至少登记一个能量取的共享基准")
            for anchor, locator in anchors.items():
                claim(locator, f"{where}.anchors.{anchor}")
            claim(row.get("variation"), f"{where}.variation")
            if switch is not None:
                shell = switch.get("shell")
                if not isinstance(shell, list) or not all(stable_id(key) and key in anchors for key in shell):
                    raise ValueError(f"{where}.switch.shell · 列出切换过程中应保持的 anchors")
        fields = ("id", "host", "cases", "states", "independent", "anchors", "variation", "switch")
        contract = {field: row[field] for field in fields if field in row}
        self.contracts[id(row)] = contract
        return contract

    def snapshot(self, case):
        if not isinstance(self.plans, list):
            raise ValueError("continuityPlan · 填写同组状态数组")
        plans = self.groups[case]
        hosts = self.hosts[case] or {None}
        required = "continuityProtocol" in self.intake and (
            self.intake.get("scale") != "component" or case in self.temporal
            or any(self.peers(case, host) for host in hosts)
        )
        for host in hosts:
            if required and not any(host is None or plan.get("host") == host for plan in plans):
                raise ValueError(f"continuityPlan · 核对 {case} / {host or '当前宿主'} 的同类状态或切换入口")
        if not all(stable_id(plan.get("id")) for plan in plans):
            raise ValueError("continuityPlan.id · 使用稳定的 ASCII ID")
        contracts = [self.contract(row) for row in sorted(plans, key=lambda row: row["id"])]
        if len({contract["id"] for contract in contracts}) != len(contracts):
            raise ValueError("continuityPlan.id · 使用唯一 ID")
        return contracts

    def switcher_issues(self, case=None):
        if "continuityProtocol" not in self.intake or self.intake.get("scale") == "component":
            return []
        issues = []
        for surface in objects(self.data.get("controlSurfaces")):
            path = surface.get("inventory")
            cases = surface.get("cases")
            if not isinstance(cases, list) or not isinstance(path, str) or (case is not None and case not in cases):
                continue
            try:
                if path not in self.inventories:
                    capture = json.loads(evidence_path(self.evidence.ledger.root, path).read_text(encoding="utf-8"))
                    self.inventories[path] = mapping(capture, path)
                required = case is None and surface.get("method") == "dom"
                switchers = self.inventories[path].get("switchers", None if required else [])
                if not isinstance(switchers, list) or not all(isinstance(locator, str) and locator.strip() for locator in switchers):
                    raise ValueError(f"{path}.switchers · 更新清点文件并登记可见页签")
                if not switchers:
                    continue
                declared = {plan["switch"].get("locator") for case in cases if stable_id(case)
                            for plan in self.groups[case] if plan.get("host") == surface.get("host")
                            and isinstance(plan.get("switch"), dict) and isinstance(plan["switch"].get("locator"), str)}
                outside = mapping(surface.get("outsideSwitchers", {}), f"{path}.outsideSwitchers")
                for locator in sorted(set(switchers) - declared):
                    if locator not in outside:
                        issues.append(f"{path}.switchers · 找到切换入口 {locator}，须登记 switch.locator 和状态")
                    else:
                        claim(outside[locator], f"{path}.outsideSwitchers.{locator}")
            except (OSError, ValueError) as error:
                issues.append(str(error))
        return issues

    def review(self, row):
        where = f"continuityPlan.{row['id']}.review"
        review = mapping(row.get("review"), where)
        build = claim(review.get("build"), f"{where}.build")
        revisions = {key: version for case in row["cases"] for key, version in self.revisions[case].items()}
        if build != self.data.get("build") or review.get("revisions") != revisions:
            raise ValueError(f"{where}.build / revisions · 使用当前整合构建和条目修订")
        claim(review.get("by"), f"{where}.by")
        claim(review.get("observed"), f"{where}.observed")
        viewport = review.get("viewport")
        if not isinstance(viewport, list) or len(viewport) != 2 or not all(
                type(size) is int and size > 0 for size in viewport):
            raise ValueError(f"{where}.viewport · 填写同视口原始截图的像素宽、高")
        frames = mapping(review.get("frames"), f"{where}.frames", row["states"])
        seen, samples = set(), defaultdict(list)
        for state, frame in frames.items():
            field = f"{where}.frames.{state}"
            frame = mapping(frame, field)
            image = frame.get("image")
            digest = self.evidence.file_fingerprint(image, f"{field}.image", media=True, kind="image")["sha256"]
            if digest in seen:
                raise ValueError(f"{field}.image · 不同状态使用了相同画面")
            seen.add(digest)
            if image_size(self.evidence.files[image][0]) != tuple(viewport):
                raise ValueError(f"{field}.image · 原图尺寸与 viewport 不符")
            for anchor, value in numbers(frame.get("anchors"), f"{field}.anchors", row["anchors"]).items():
                samples[anchor].append(value)
        for anchor, values in samples.items():
            if max(values) - min(values) > PIXEL_TOLERANCE:
                raise ValueError(f"{where}.anchors.{anchor} · 同组状态的共享基准偏差超过 1 CSS px（{values}）")
        if "switch" in row:
            self.motion(row, review.get("motion"), f"{where}.motion", samples)

    def motion(self, row, value, where, samples):
        motion = mapping(value, where)
        self.evidence.file_fingerprint(motion.get("video"), f"{where}.video", media=True, kind="video")
        if not finite(motion.get("rate")) or motion["rate"] != 1:
            raise ValueError(f"{where}.rate · 保存按 1× 正常速度播放的录像")
        pair = motion.get("pair")
        if (not isinstance(pair, list) or len(pair) != 2 or not all(
                stable_id(state) and state in row["states"] for state in pair) or pair[0] == pair[1]):
            raise ValueError(f"{where}.pair · 标出录像中来回切换的两个状态")
        phases = mapping(motion.get("phases"), f"{where}.phases", PHASES)
        previous = -1
        for name in PHASES:
            field = f"{where}.phases.{name}"
            phase = mapping(phases[name], field)
            at = phase.get("at")
            if not finite(at) or at < 0 or at <= previous:
                raise ValueError(f"{field}.at · 按录像顺序填写不同的秒数")
            previous = at
            if self.protocol >= 2 or "trace" in phase:
                direction = traced_direction(phase.get("trace"), f"{field}.trace")
            else:
                direction = observed_direction(phase.get("points"), f"{field}.points")
            if phase.get("direction") != direction or direction != row["switch"]["directions"][name]:
                raise ValueError(f"{field}.direction · 实测位移为 {direction}，与记录或约定方向不符")
            if phase.get("distorted") is not False:
                raise ValueError(f"{field}.distorted · 文字或图形须保持比例")
            claim(phase.get("observed"), f"{field}.observed")
            shell = mapping(phase.get("shell", {}), f"{field}.shell", row["switch"]["shell"])
            for anchor, bounds in shell.items():
                if not isinstance(bounds, list) or len(bounds) != 2 or not all(map(finite, bounds)) or bounds[0] > bounds[1]:
                    raise ValueError(f"{field}.shell.{anchor} · 填写切换途中量得的最小值、最大值")
                values = samples[anchor] + bounds
                if max(values) - min(values) > PIXEL_TOLERANCE:
                    raise ValueError(f"{field}.shell.{anchor} · 切换途中共享容器基准偏差超过 1 CSS px")

    def finish(self):
        issues, seen = [], set()
        for case in self.cases:
            try:
                self.snapshot(case)
            except ValueError as error:
                issues.append(str(error))
        for row in self.plans if isinstance(self.plans, list) else []:
            key = row.get("id") if isinstance(row, dict) else None
            if not stable_id(key) or key in seen:
                issues.append("continuityPlan.id · 使用唯一且稳定的 ASCII ID")
                continue
            seen.add(key)
            try:
                contract = self.contract(row)
                if len(contract["states"]) > 1:
                    self.review(row)
            except (OSError, ValueError) as error:
                issues.append(str(error))
        return list(dict.fromkeys(issues + self.switcher_issues()))
