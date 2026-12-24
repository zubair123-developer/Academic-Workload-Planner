"""Pure Python planning rules. Input is dictionaries; no Flask or DB dependencies."""
from collections import defaultdict
import math
from datetime import date, timedelta


def hours_left(task):
    return max(0.0, float(task['estimated_hours']) - float(task.get('completed_hours', 0)))


def priority_score(task, today=None):
    """Score = 50*urgency + 10*importance + 5*effort (higher first).
    urgency = 1/(days until deadline + 1) if not overdue; 1 + late days if overdue.
    effort = min(remaining_hours/8, 1)."""
    today = today or date.today()
    due = date.fromisoformat(task['due_date'])
    days = (due - today).days
    urgency = 1 / (days + 1) if days >= 0 else 1 + abs(days)
    importance = int(task['importance'])
    if not 1 <= importance <= 5 or not math.isfinite(float(task['estimated_hours'])) or float(task['estimated_hours']) <= 0:
        raise ValueError('Invalid importance or estimated effort')
    effort = min(hours_left(task) / 8, 1)
    return round(50 * urgency + 10 * importance + 5 * effort, 2)


def detect_cycle(edges):
    """edges: list of (task_id, prerequisite_id); True iff cycle present."""
    graph = defaultdict(list)
    nodes = set()
    for child, parent in edges:
        graph[child].append(parent)
        nodes.update((child, parent))
    active, visited = set(), set()

    def visit(node):
        if node in active:
            return True
        if node in visited:
            return False
        active.add(node)
        for parent in graph[node]:
            if visit(parent):
                return True
        active.remove(node)
        visited.add(node)
        return False

    return any(visit(node) for node in nodes)


def build_schedule(tasks, available_by_day, dependencies=(), start=None, horizon_days=30):
    """Greedy daily planner; blocks tasks until prerequisite is fully scheduled/completed.

    Returns plan, unschedulable, conflicts, utilization. Never schedules beyond deadlines.
    All allocations are hours with up to two decimal places.
    """
    start = start or date.today()
    if horizon_days < 1 or horizon_days > 365:
        raise ValueError('horizon_days must be between 1 and 365')
    by_id = {int(t['id']): dict(t) for t in tasks}
    edges = [(int(a), int(b)) for a, b in dependencies]
    if detect_cycle(edges):
        raise ValueError('Task dependencies contain a cycle')
    prerequisites = defaultdict(set)
    for child, parent in edges:
        prerequisites[child].add(parent)
    remaining = {tid: round(hours_left(t), 2) for tid, t in by_id.items() if t['status'] != 'completed'}
    done = {tid for tid,t in by_id.items() if t['status'] == 'completed'}
    done.update({tid for tid, h in remaining.items() if h <= 0})
    plan = []
    capacity_total = 0.0
    hours_allocated = 0.0
    days = [(start + timedelta(days=n)).isoformat() for n in range(horizon_days)]
    for day in days:
        cap = max(0.0, min(24.0, float(available_by_day.get(day, 0))))
        capacity_total += cap
        # A dependency is released only after its prerequisite is fully scheduled.
        while cap > 0.0001:
            candidates = [by_id[tid] for tid, h in remaining.items()
                          if h > 0.0001 and by_id[tid]['due_date'] >= day
                          and prerequisites[tid].issubset(done)]
            if not candidates:
                break
            candidates.sort(key=lambda t: (-priority_score(t, date.fromisoformat(day)), t['due_date'], t['id']))
            task = candidates[0]
            tid = int(task['id'])
            hours = round(min(cap, remaining[tid]), 2)
            if hours <= 0:
                break
            plan.append({'date': day, 'task_id': tid, 'title': task['title'], 'hours': hours})
            cap = round(cap - hours, 2)
            remaining[tid] = round(remaining[tid] - hours, 2)
            hours_allocated += hours
            if remaining[tid] <= 0.0001:
                done.add(tid)
    unschedulable = [{'task_id': tid, 'title': by_id[tid]['title'], 'remaining_hours': round(h,2),
                      'due_date': by_id[tid]['due_date']}
                     for tid, h in remaining.items() if h > 0.0001]
    conflicts = []
    relevant_deadlines = {t['due_date'] for t in tasks if t['status'] != 'completed' and t['due_date'] in days}
    for day in sorted(relevant_deadlines):
        due_work = sum(hours_left(t) for t in tasks if t['status'] != 'completed' and t['due_date'] <= day)
        capacity = sum(max(0, float(available_by_day.get(d, 0))) for d in days if d <= day)
        if due_work > capacity + 0.0001:
            conflicts.append({'through_date': day, 'required_hours': round(due_work,2),
                              'capacity_hours': round(capacity,2), 'shortfall_hours': round(due_work-capacity,2)})
    daily = []
    for day in days:
        due = [t for t in tasks if t['status'] != 'completed' and t['due_date'] == day]
        required = round(sum(hours_left(t) for t in due), 2)
        capacity = round(float(available_by_day.get(day, 0)), 2)
        daily.append({'date': day, 'due_tasks': len(due), 'required_hours': required, 'capacity_hours': capacity, 'overload': required > capacity})
    weekly = []
    for i in range(0, len(daily), 7):
        block = daily[i:i+7]
        required = round(sum(r['required_hours'] for r in block), 2)
        capacity = round(sum(r['capacity_hours'] for r in block), 2)
        weekly.append({'from': block[0]['date'], 'to': block[-1]['date'], 'required_hours': required, 'capacity_hours': capacity, 'overload': required > capacity})
    dependency_conflicts = [{'task_id': child, 'prerequisite_id': parent, 'reason': 'Prerequisite not completed or fully scheduled before dependent deadline'} for child, parent in edges if child in remaining and remaining[child] > 0 and parent not in done]
    return {'daily_workload': daily, 'weekly_workload': weekly, 'dependency_conflicts': dependency_conflicts, 'schedule': plan, 'unschedulable': unschedulable,
            'conflicts': conflicts, 'scheduled_hours': round(hours_allocated,2),
            'capacity_hours': round(capacity_total,2),
            'utilization_percent': round(hours_allocated/capacity_total*100,1) if capacity_total else 0}


def analytics(tasks, today=None):
    today = today or date.today()
    total = len(tasks)
    complete = sum(t['status'] == 'completed' for t in tasks)
    pending = total - complete
    overdue = sum(t['status'] != 'completed' and date.fromisoformat(t['due_date']) < today for t in tasks)
    return {'total_tasks': total, 'completed': complete, 'pending': pending, 'overdue': overdue,
            'completion_percent': round(complete/total*100, 1) if total else 0,
            'remaining_hours': round(sum(hours_left(t) for t in tasks if t['status'] != 'completed'),2)}
