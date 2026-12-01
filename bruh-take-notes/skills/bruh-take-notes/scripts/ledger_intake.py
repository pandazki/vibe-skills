"""Confirmed run boundaries, shared by both refinement skills."""


def require_intake(data):
    # Unmarked ledgers predate intake and retain their historical behavior.
    if 'intakeConfirmed' not in data:
        return
    complete = (data.get('intakeConfirmed') is True
                and data.get('scope') in ('interaction', 'product')
                and isinstance(data.get('target'), str) and bool(data['target'].strip())
                and data.get('mode') in ('refine', 'redesign'))
    if data.get('mode') == 'redesign':
        complete = complete and isinstance(data.get('styleReference'), str) and bool(data['styleReference'].strip())
    if complete and data.get('scope') == 'interaction' and any(
            field in data for field in ('productPlan', 'productReviews')):
        raise ValueError('已确认 interaction 范围不能添加产品走查字段，请新建 product 走查')
    if not complete:
        raise ValueError('启动尚未确认；用 init --scope interaction|product --target 具体对象 --mode refine|redesign 补全；redesign 还需 --style-reference')


def confirm_intake(data, scope=None, target=None, mode=None, style_reference=None):
    values = {'scope': scope, 'target': target, 'mode': mode, 'styleReference': style_reference}
    for field, value in values.items():
        if value is not None and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f'{field} 需要非空文本')
    if scope is not None and scope not in ('interaction', 'product'):
        raise ValueError('scope 使用 interaction 或 product')
    if mode is not None and mode not in ('refine', 'redesign'):
        raise ValueError('mode 使用 refine 或 redesign')
    # Bare init or scope-only init creates/reopens a draft without confirming it.
    if target is None and mode is None and style_reference is None:
        if scope is not None and data.get('scope') not in (None, scope):
            raise ValueError('scope 与已有走查范围冲突')
        if scope is not None:
            data['scope'] = scope
        return
    if scope is None or target is None or mode is None:
        raise ValueError('确认启动须同时提供 --scope、--target 和 --mode')
    candidate = dict(data)
    for field, value in values.items():
        if value is None:
            continue
        value = value.strip()
        if field in data and data[field] != value:
            raise ValueError(f'{field} 与已有启动确认冲突，请新建走查目录')
        candidate[field] = value
    candidate['intakeConfirmed'] = True
    require_intake(candidate)
    data.update(candidate)
