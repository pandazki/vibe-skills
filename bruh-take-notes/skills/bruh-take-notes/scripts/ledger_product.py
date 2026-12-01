"""Structural product completion gates; human reviewers judge evidence and taste."""


def rows(value):
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


def product_issues(ledger, *, planning=False):
    # Completion gates remain visible without blocking discovery/check/render.
    previous = ledger.errors
    ledger.errors = []
    try:
        validate_product(ledger, planning)
        return ledger.errors
    finally:
        ledger.errors = previous


def validate_product(a, planning):
    plan = a.data.get("productPlan")
    if not isinstance(plan, dict):
        a.error("productPlan", "产品终验需要产品范围、视觉方向和分层旅程计划")
        return
    components = {}
    for row, loc in a.objects(plan, "components", "productPlan", required=True):
        a.identify(row, loc, set(components))
        if isinstance(row.get("id"), str):
            components[row["id"]] = row
        for field in ("scope", "visualMandate"):
            a.text(row, field, loc)
        hosts = a.list(row, "hosts", loc, required=True)
        if not hosts or not all(isinstance(host, str) and host.strip() for host in hosts):
            a.error(loc + ".hosts", "列出要实测的真实宿主，包括跨宿主变体")
    hosts_by_component = {key: {host for host in row["hosts"] if isinstance(host, str)}
                          for key, row in components.items() if isinstance(row.get("hosts"), list)}
    main = plan.get("primaryProduct")
    if not isinstance(main, str) or main not in components:
        a.error("productPlan.primaryProduct", "引用主要产品组件 ID，不能用附属设置代替主产品")
    main = main if isinstance(main, str) else None
    for key, row in components.items():
        parent = row.get("parent")
        if key == main:
            if parent is not None:
                a.error("productPlan.components." + key, "主产品是组件层级根节点")
            continue
        visited = {key}
        while parent != main:
            if not isinstance(parent, str) or parent not in components or parent in visited:
                a.error("productPlan.components." + key, "parent 链须无环并连接主产品")
                break
            visited.add(parent)
            parent = components[parent].get("parent")
    cases = {row.get("id"): row for row in rows(a.data.get("index"))
             if isinstance(row, dict) and isinstance(row.get("id"), str)}
    used = set()
    for key, row in cases.items():
        component = row.get("component")
        if not isinstance(component, str) or component not in components:
            a.error("index." + key + ".component", "引用产品计划中的组件 ID")
        else:
            used.add(component)
    for component in components:
        if component not in used:
            a.error("productPlan.components." + component, "组件缺少 index 中的实际界面与状态")
    stories = {row.get("id"): row for row in rows(a.data.get("stories"))
               if isinstance(row, dict) and isinstance(row.get("id"), str)}
    entries = {row.get("id"): row for row in rows(a.data.get("entries"))
               if isinstance(row, dict) and isinstance(row.get("id"), str)}
    journeys = list(a.objects(plan, "journeys", "productPlan", required=True))
    for key, entry in entries.items():
        if entry.get("status") != "accepted":
            continue
        review = entry.get("acceptance")
        observed = entry.get("observed")
        if isinstance(review, dict) and isinstance(observed, str) and observed.strip():
            if observed == entry.get("verdict") == review.get("verdict"):
                a.error("entries." + key, "观察、处理结论、复核结论完全重复；请看片并记录独立复核依据")
    ids = set()
    main_has_primary_journey = False
    for row, loc in journeys:
        a.identify(row, loc, ids)
        tier = row.get("tier")
        if not isinstance(tier, str) or tier not in ("primary", "secondary"):
            a.error(loc + ".tier", "使用 primary 或 secondary，按产品任务重要性分层")
        frequency = row.get("frequency")
        if not isinstance(frequency, dict):
            a.error(loc + ".frequency", "填写 basis 和 detail；没有数据时明确标为假设")
        else:
            if frequency.get("basis") not in ("source", "assumption"):
                a.error(loc + ".frequency.basis", "使用 source 或 assumption")
            a.text(frequency, "detail", loc + ".frequency")
        a.text(row, "firstUsefulOutcome", loc)
        linked = a.list(row, "cases", loc, required=True)
        if not linked:
            a.error(loc + ".cases", "关联真实入口和界面清单")
        for case in linked:
            if not isinstance(case, str) or case not in cases:
                a.error(loc + ".cases", "引用 index 中的 ID")
        declared = a.list(row, "components", loc, required=True)
        actual = {cases[key].get("component") for key in linked
                  if isinstance(key, str) and key in cases and isinstance(cases[key].get("component"), str)}
        if not declared or any(not isinstance(key, str) or key not in components for key in declared):
            a.error(loc + ".components", "引用计划组件")
        elif set(declared) != actual:
            a.error(loc + ".components", "组件须与关联清单项一致")
        if tier == "primary":
            main_has_primary_journey |= main in actual
            story_id = row.get("story")
            story = stories.get(story_id) if isinstance(story_id, str) else None
            if planning:
                if not story:
                    a.error(loc + ".story", "登记准备实走的主要故事；此时可以是 open")
                continue
            if not story or story.get("result") != "passed":
                a.error(loc + ".story", "关联通过的最终用户故事")
            else:
                story_entries = story.get("entries")
                story_entries = story_entries if isinstance(story_entries, list) else []
                story_cases = {entries[key].get("case") for key in story_entries
                               if isinstance(key, str) and key in entries and isinstance(entries[key].get("case"), str)}
                if any(not isinstance(case, str) or case not in story_cases for case in linked):
                    a.error(loc + ".story", "故事条目须覆盖本旅程的清单项")
                hosts = set().union(*(hosts_by_component.get(key, set()) for key in actual))
                if not isinstance(story.get("host"), str) or story["host"] not in hosts:
                    a.error(loc + ".story.host", "终验故事须在该旅程关联的实际宿主上运行")
                capture(a, story, loc + ".story")
    if not main_has_primary_journey:
        a.error("productPlan.journeys", "至少登记一个主产品主要旅程")
    if len(journeys) == 1:
        a.text(plan, "singleJourneyReason", "productPlan")
    elif not journeys:
        a.error("productPlan.journeys", "登记多个分层旅程，单用途产品须明确 singleJourneyReason")
    if planning:
        return
    reviewed = set()
    for row, loc in a.objects(a.data, "productReviews", "", required=True):
        component, host = row.get("component"), row.get("host")
        if not isinstance(component, str) or component not in components:
            a.error(loc + ".component", "引用计划组件")
        elif (not isinstance(host, str)
              or not isinstance(components[component].get("hosts"), list)
              or host not in components[component]["hosts"]):
            a.error(loc + ".host", "引用组件声明的真实宿主")
        elif (component, host) in reviewed:
            a.error(loc, "组件与宿主的复核重复")
        else:
            reviewed.add((component, host))
        usability, visual = row.get("usability"), row.get("visual")
        if isinstance(usability, dict) and isinstance(visual, dict):
            first, second = usability.get("verdict"), visual.get("verdict")
            if (isinstance(first, str) and isinstance(second, str) and first.strip()
                    and " ".join(first.split()) == " ".join(second.split())):
                a.error(loc, "任务/信息层级与视觉方向须有独立判断，不能复制同一句通用结论")
        for dimension in ("usability", "visual"):
            verdict = row.get(dimension)
            if not isinstance(verdict, dict):
                a.error(loc + "." + dimension, "分别填写可用性/信息层级和视觉方向复核")
                continue
            if verdict.get("result") != "passed":
                a.error(loc + "." + dimension + ".result", "此维度尚未通过；测试数或完成条目数不能代替判断")
            a.text(verdict, "verdict", loc + "." + dimension)
            capture(a, verdict, loc + "." + dimension)
            if verdict.get("host") != host:
                a.error(loc + "." + dimension + ".host", "证据宿主须与本次组件复核一致")
    for key, row in components.items():
        for host in row.get("hosts", []) if isinstance(row.get("hosts"), list) else []:
            if isinstance(host, str) and (key, host) not in reviewed:
                a.error("productReviews", f"组件 {key} 在 {host} 缺少独立的任务/信息层级和视觉结论（含重设计）")


def capture(a, row, loc):
    for field in ("host", "build", "sourceEntry"):
        a.text(row, field, loc)
    if row.get("captureOrigin") != "real-host":
        a.error(loc + ".captureOrigin", "实机/实际运行宿主截图须标为 real-host；渲染样片不算终验证据")
    paths = a.list(row, "evidence", loc, required=True)
    if not paths:
        a.error(loc + ".evidence", "提供实际宿主的截图，可复用相关证据")
    screenshot = False
    for index, path in enumerate(paths, 1):
        a.evidence(path, f"{loc}.evidence[{index}]")
        screenshot |= isinstance(path, str) and a.media.get(path) == "image"
    if paths and not screenshot:
        a.error(loc + ".evidence", "产品终验至少需要一张实机截图；录像可以同时保留")
