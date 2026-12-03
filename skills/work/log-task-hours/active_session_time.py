import argparse
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

MAX_GAP_MINUTES = 15


def parse_ts(text):
    return datetime.fromisoformat(text.replace('Z', '+00:00'))


def typed_by_user(record):
    """Text the user typed (prompts), excluding tool results and meta messages."""
    if record.get('type') != 'user' or record.get('isMeta'):
        return ''
    content = record.get('message', {}).get('content')
    if isinstance(content, str):
        return content
    return ' '.join(c.get('text', '') for c in content or [] if c.get('type') == 'text')


def read_records(path):
    text = path.read_text(encoding='utf-8', errors='ignore')
    records = []
    for line in text.splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(record, dict):
            records.append(record)
    return records


def items_of(record):
    content = record.get('message', {}).get('content')
    return content if isinstance(content, list) else []


def asked_ids(records):
    """Ids of the AskUserQuestion calls of the agent."""
    return {
        c.get('id')
        for r in records if r.get('type') == 'assistant'
        for c in items_of(r)
        if c.get('type') == 'tool_use' and c.get('name') == 'AskUserQuestion'
    }


def waits_for_user(record, asked):
    """True when the record starts a new turn or answers an AskUserQuestion call."""
    if record.get('type') != 'user':
        return False
    results = [c for c in items_of(record) if c.get('type') == 'tool_result']
    if not results:
        return True
    return any(c.get('tool_use_id') in asked for c in results)


def work_intervals(records, dal):
    """Intervals between consecutive user and assistant records, without user time and pauses."""
    asked = asked_ids(records)
    stamped = []
    for record in records:
        if not record.get('timestamp') or record.get('type') not in ('user', 'assistant'):
            continue
        moment = parse_ts(record['timestamp'])
        if dal is None or moment > dal:
            stamped.append((moment, record))
    stamped.sort(key=lambda pair: pair[0])
    return [
        (prev, cur)
        for (prev, _), (cur, record) in zip(stamped, stamped[1:])
        if not waits_for_user(record, asked) and cur - prev <= timedelta(minutes=MAX_GAP_MINUTES)
    ]


def merge(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def minutes_of(merged):
    return sum((end - start).total_seconds() for start, end in merged) / 60


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('ticket_id')
    parser.add_argument('--dal')
    args = parser.parse_args()
    ticket_pattern = re.compile(rf'(?<!\d){re.escape(args.ticket_id)}(?!\d)')
    dal = parse_ts(args.dal) if args.dal else None
    sessions = Path.home().joinpath('.claude', 'projects').glob('*/*.jsonl')
    all_intervals = []
    for path in sorted(sessions):
        records = read_records(path)
        if not any(ticket_pattern.search(typed_by_user(r)) for r in records):
            continue
        subagents = sorted(path.parent.joinpath(path.stem, 'subagents').glob('agent-*.jsonl'))
        intervals = work_intervals(records, dal)
        for subagent in subagents:
            intervals += work_intervals(read_records(subagent), dal)
        if not intervals:
            continue
        all_intervals += intervals
        merged = merge(intervals)
        first = merged[0][0].astimezone()
        last = merged[-1][1].astimezone()
        print(f"{path.stem}  {first:%Y-%m-%d %H:%M}-{last:%H:%M}  {round(minutes_of(merged))} min")
    total = minutes_of(merge(all_intervals))
    print(f"TOTALE {round(total)} min -> {round(total / 60, 2):.2f} h")


if __name__ == '__main__':
    main()
