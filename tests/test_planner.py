from datetime import date,timedelta
import pytest
from backend.planner import priority_score,detect_cycle,build_schedule,analytics


def task(tid,days=3,hours=2,imp=3,status='pending'):
    return {'id':tid,'title':f'Task {tid}','due_date':(date.today()+timedelta(days=days)).isoformat(),
            'estimated_hours':hours,'completed_hours':0,'importance':imp,'status':status}


def test_urgency_score():
    assert priority_score(task(1,days=1)) > priority_score(task(2,days=9))


def test_cycle_detection():
    assert detect_cycle([(1,2),(2,3),(3,1)])
    assert not detect_cycle([(1,2),(3,2)])


def test_dependency_order():
    today=date.today().isoformat()
    a=task(1,days=2,hours=1)
    b=task(2,days=2,hours=1,imp=5)
    out=build_schedule([a,b],{today:2},[(2,1)],horizon_days=1)
    assert [p['task_id'] for p in out['schedule']]==[1,2]
    assert out['unschedulable']==[]


def test_capacity_and_unplanned():
    today=date.today().isoformat()
    result=build_schedule([task(1,days=2,hours=5)],{today:2},horizon_days=1)
    assert result['scheduled_hours']==2
    assert result['unschedulable'][0]['remaining_hours']==3


def test_analytics():
    results=analytics([task(1,status='completed'),task(2,status='pending')])
    assert results['completion_percent']==50
    assert results['remaining_hours']==2


def test_cycle_rejected():
    with pytest.raises(ValueError):
        build_schedule([task(1),task(2)],{},[(1,2),(2,1)])

@pytest.mark.parametrize('importance',[0,6])
def test_invalid_importance(importance):
    with pytest.raises(ValueError):
        priority_score(task(1,imp=importance))

def test_negative_effort():
    with pytest.raises(ValueError):
        priority_score(task(1,hours=-1))

def test_workload_periods():
    today=date.today().isoformat()
    result=build_schedule([task(1,days=0,hours=5)],{today:2},horizon_days=7)
    assert result['daily_workload'][0]['overload']
    assert result['weekly_workload'][0]['required_hours']==5
    assert result['weekly_workload'][0]['capacity_hours']==2

def test_empty_zero_capacity():
    result=build_schedule([],{},horizon_days=7)
    assert result['scheduled_hours']==0 and result['utilization_percent']==0
