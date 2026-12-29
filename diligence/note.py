"""Turn the check results into a status note for the deal team. Pure formatting, no model."""


def status_note(meta, result):
    lines = [f"## {meta['project']}: {result['status']}", ""]
    lines.append(f"Seller: {meta['seller']} | Buyer: {meta['buyer']} | {meta['credit_type']}")
    if result["days_to_close"] is not None:
        when = (f"{result['days_to_close']} days to target close" if result["days_to_close"] >= 0
                else f"target close passed {-result['days_to_close']} days ago")
        lines.append(f"Target close: {meta['target_close']} ({when}, as of {result['today']})")
    lines.append("")

    if result["open_items"]:
        lines.append("### Open items")
        owners = {}
        for o in result["open_items"]:
            owners.setdefault(o["owner"], []).append(o)
        for owner, items in owners.items():
            lines.append(f"**{owner}**")
            for o in items:
                lines.append(f"- {o['item']}: {o['problem']}")
                for q in o["quotes"]:
                    lines.append(f'  - {q["document"]}: "{q["quote"]}"')
        lines.append("")

    if result["passed"]:
        lines.append(f"### Checked and clear ({len(result['passed'])})")
        lines += [f"- {p}" for p in result["passed"]]
        lines.append("")

    if result.get("waiting"):
        lines.append("### Not checked yet")
        lines += [f"- {w}" for w in result["waiting"]]
        lines.append("")

    if result["unverified_facts"]:
        lines.append("### Facts the agent couldn't verify (shown to no one as fact)")
        for f in result["unverified_facts"]:
            lines.append(f"- {f.get('fact')} from {f.get('document')}: {f['reason']}")
        lines.append("")

    lines.append("_Drafted by the diligence agent for review. Not tax or legal advice._")
    return "\n".join(lines)
