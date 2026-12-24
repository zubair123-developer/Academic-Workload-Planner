"""Streamlit UI: streamlit run frontend/streamlit_app.py"""
from datetime import date, timedelta
import requests
import streamlit as st

API = 'http://127.0.0.1:5000'
st.set_page_config(page_title='Academic Workload Planner',page_icon='📚',layout='wide')

for key, default in [('token',None),('username',None),('flash',None)]:
    if key not in st.session_state:
        st.session_state[key]=default


def api(method,path,data=None):
    headers={'Authorization':f"Bearer {st.session_state.token}"} if st.session_state.token else {}
    try:
        res=requests.request(method,API+path,json=data,headers=headers,timeout=10)
        response=res.json()
        if res.status_code==401 and st.session_state.token:
            st.session_state.token=None
            st.session_state.username=None
            st.error('Session expired. Please log in again.')
            st.stop()
        if not res.ok:
            st.error(response.get('error',f'HTTP {res.status_code}') if isinstance(response,dict) else str(response))
            return None
        return response
    except requests.RequestException:
        st.error('Cannot reach Flask. Run: python backend/app.py')
        return None
    except ValueError:
        st.error('Unexpected API response')
        return None


def flash(message):
    st.session_state.flash=message
    st.rerun()

st.title('📚 Academic Workload Planner')
st.caption('Local multi-user study planning · Flask + SQLite + JWT + Streamlit')
if st.session_state.flash:
    st.success(st.session_state.flash)
    st.session_state.flash=None

if not st.session_state.token:
    login_tab,register_tab=st.tabs(['Login','Register'])
    with login_tab:
        with st.form('login'):
            username=st.text_input('Username')
            password=st.text_input('Password',type='password')
            submit=st.form_submit_button('Login',use_container_width=True)
        if submit:
            result=api('POST','/api/login',{'username':username,'password':password})
            if result:
                st.session_state.token=result['access_token']
                st.session_state.username=username
                flash(f'Welcome, {username}!')
    with register_tab:
        with st.form('register'):
            new_username=st.text_input('Create username')
            new_password=st.text_input('Create password (min 8 characters)',type='password')
            register=st.form_submit_button('Register',use_container_width=True)
        if register:
            result=api('POST','/api/register',{'username':new_username,'password':new_password})
            if result: st.success('Account created. Switch to Login.')
    st.info('Demo account (after running seed_demo.py): demo_alice / Demo@12345')
    st.stop()

st.sidebar.write(f"**Signed in:** {st.session_state.username}")
page=st.sidebar.radio('Navigation',['Dashboard','Courses','Tasks','Study Availability','Dependencies','Priority & Schedule'])
if st.sidebar.button('Log out'):
    st.session_state.token=None
    st.session_state.username=None
    st.rerun()

if page=='Dashboard':
    st.header('Student dashboard')
    data=api('GET','/api/analytics')
    if data:
        cols=st.columns(5)
        for col,(label,key) in zip(cols,[('Total tasks','total_tasks'),('Completed','completed'),('Pending','pending'),('Overdue','overdue'),('Hours left','remaining_hours')]):
            col.metric(label,data[key])
        st.progress(min(1,max(0,data['completion_percent']/100)),text=f"{data['completion_percent']}% completed")
    tasks=api('GET','/api/tasks')
    if tasks is not None:
        st.subheader('Upcoming deadlines')
        st.dataframe([{'Task':t['title'],'Course':t['course_name'],'Due':t['due_date'],'Status':t['status']} for t in tasks[:12]],use_container_width=True,hide_index=True)

elif page=='Courses':
    st.header('Course management')
    with st.form('new_course'):
        c1,c2=st.columns(2)
        name=c1.text_input('Course name',placeholder='Operating Systems')
        code=c2.text_input('Course code',placeholder='OS101')
        submitted=st.form_submit_button('Add course')
    if submitted and api('POST','/api/courses',{'course_name':name,'course_code':code}):
        flash('Course created')
    courses=api('GET','/api/courses')
    if courses is not None:
        st.dataframe(courses,use_container_width=True,hide_index=True)
        if courses:
            mapping={f"{c['course_name']} ({c['course_code']})":c for c in courses}
            selected=st.selectbox('Select course to edit/delete',list(mapping))
            course=mapping[selected]
            with st.form('edit_course'):
                new_name=st.text_input('Edit course name',value=course['course_name'])
                new_code=st.text_input('Edit course code',value=course['course_code'])
                save=st.form_submit_button('Save changes')
            if save and api('PUT',f"/api/courses/{course['id']}",{'course_name':new_name,'course_code':new_code}):
                flash('Course updated')
            st.warning('Deleting a course also deletes its tasks.')
            if st.button('Delete selected course',type='secondary'):
                if api('DELETE',f"/api/courses/{course['id']}"):
                    flash('Course deleted')

elif page=='Tasks':
    st.header('Task management')
    courses=api('GET','/api/courses')
    tasks=api('GET','/api/tasks')
    if courses is None or tasks is None: st.stop()
    if not courses:
        st.info('Add a course in Course Management first.')
        st.stop()
    course_options={f"{c['course_name']} ({c['course_code']})":c['id'] for c in courses}
    with st.expander('Add task',expanded=True):
        with st.form('add_task'):
            course_name=st.selectbox('Course',list(course_options),key='add_course')
            title=st.text_input('Task title',placeholder='OS Final Project')
            ttype=st.selectbox('Type',['Assignment','Quiz','Exam','Project','Presentation','Other'])
            due=st.date_input('Deadline',value=date.today()+timedelta(days=3))
            imp=st.slider('Importance',1,5,3)
            hours=st.number_input('Estimated hours',min_value=0.25,max_value=1000.0,value=3.0,step=0.25)
            save=st.form_submit_button('Create task')
        if save and api('POST','/api/tasks',{'course_id':course_options[course_name],
                    'title':title,'task_type':ttype,'due_date':due.isoformat(),
                    'importance':imp,'estimated_hours':hours}):
            flash('Task created')
    st.subheader('All tasks')
    st.dataframe(tasks,use_container_width=True,hide_index=True)
    if tasks:
        selection={f"#{t['id']} — {t['title']}":t for t in tasks}
        selected=st.selectbox('Select task to edit/delete',list(selection))
        t=selection[selected]
        course_keys=list(course_options)
        idx=next((i for i,k in enumerate(course_keys) if course_options[k]==t['course_id']),0)
        with st.form('edit_task'):
            edit_course=st.selectbox('Course',course_keys,index=idx,key='edit_course')
            edit_title=st.text_input('Title',value=t['title'])
            types=['Assignment','Quiz','Exam','Project','Presentation','Other']
            if t['task_type'] not in types: types.append(t['task_type'])
            edit_type=st.selectbox('Task type',types,index=types.index(t['task_type']))
            edit_date=st.date_input('Due date',value=date.fromisoformat(t['due_date']))
            edit_importance=st.slider('Importance',1,5,int(t['importance']),key='edit_imp')
            edit_hours=st.number_input('Estimated hours',min_value=0.25,max_value=1000.0,value=float(t['estimated_hours']),step=0.25)
            edit_completed=st.number_input('Completed hours',min_value=0.0,max_value=float(edit_hours),value=min(float(t['completed_hours']),float(edit_hours)),step=0.25)
            statuses=['pending','in_progress','completed']
            edit_status=st.selectbox('Status',statuses,index=statuses.index(t['status']))
            update=st.form_submit_button('Save task changes')
        if update:
            payload={'course_id':course_options[edit_course],'title':edit_title,'task_type':edit_type,
                     'due_date':edit_date.isoformat(),'importance':edit_importance,'estimated_hours':edit_hours,
                     'completed_hours':edit_completed,'status':edit_status}
            if api('PUT',f"/api/tasks/{t['id']}",payload): flash('Task updated')
        if st.button('Delete selected task'):
            if api('DELETE',f"/api/tasks/{t['id']}"): flash('Task deleted')

elif page=='Study Availability':
    st.header('Daily study capacity')
    with st.form('availability'):
        day=st.date_input('Study date',value=date.today())
        hours=st.number_input('Available study hours',min_value=0.0,max_value=24.0,value=3.0,step=0.5)
        saved=st.form_submit_button('Save availability')
    if saved and api('POST','/api/availability',{'study_date':day.isoformat(),'available_hours':hours}):
        flash('Daily availability saved')
    availability=api('GET','/api/availability')
    if availability is not None:
        st.dataframe(availability,use_container_width=True,hide_index=True)
    st.info('Enter capacity for the upcoming study days. Days without capacity are treated as 0 hours.')

elif page=='Dependencies':
    st.header('Task prerequisites')
    tasks=api('GET','/api/tasks')
    if tasks is None: st.stop()
    if len(tasks)<2:
        st.info('Create at least two tasks first.')
        st.stop()
    options={f"#{t['id']} — {t['title']}":t['id'] for t in tasks}
    with st.form('dependencies'):
        task=st.selectbox('Task to block',list(options))
        prereq=st.selectbox('Must finish first',list(options),index=1)
        add=st.form_submit_button('Add dependency')
    if add and api('POST',f"/api/tasks/{options[task]}/dependencies",{'depends_on_id':options[prereq]}):
        flash('Prerequisite saved')
    selected=st.selectbox('View/remove prerequisites for',list(options),key='view_dep')
    dep_ids=api('GET',f"/api/tasks/{options[selected]}/dependencies")
    if dep_ids is not None:
        names={v:k for k,v in options.items()}
        st.write([names.get(i,str(i)) for i in dep_ids] or 'No prerequisites')
        if dep_ids:
            remove=st.selectbox('Remove prerequisite',[names.get(i,str(i)) for i in dep_ids])
            if st.button('Remove dependency'):
                dep_id=next(i for i in dep_ids if names.get(i,str(i))==remove)
                if api('DELETE',f"/api/tasks/{options[selected]}/dependencies",{'depends_on_id':dep_id}):
                    flash('Dependency removed')

else:
    st.header('Smart priorities and study schedule')
    st.caption('Priority = 50 × urgency + 10 × importance + 5 × effort. Dependencies and available hours are respected.')
    priority=api('GET','/api/priorities')
    if priority is not None:
        st.subheader('Priority ranking')
        st.dataframe([{'Task':t['title'],'Course':t['course_name'],'Deadline':t['due_date'],
                      'Importance':t['importance'],'Score':t['priority_score']} for t in priority],use_container_width=True,hide_index=True)
    days=st.slider('Planning horizon (days)',1,90,30)
    if st.button('Generate schedule',type='primary'):
        result=api('GET',f'/api/schedule?days={days}')
        if result is not None:
            c1,c2,c3=st.columns(3)
            c1.metric('Scheduled hours',result['scheduled_hours'])
            c2.metric('Capacity hours',result['capacity_hours'])
            c3.metric('Utilization',f"{result['utilization_percent']}%")
            st.subheader('Daily workload (by deadline)')
            st.dataframe(result['daily_workload'], hide_index=True)
            st.subheader('Weekly workload (seven-day periods)')
            st.dataframe(result['weekly_workload'], hide_index=True)
            if result['dependency_conflicts']:
                st.warning('Unresolved prerequisite conflicts')
                st.dataframe(result['dependency_conflicts'], hide_index=True)
            st.subheader('Study allocations')
            st.dataframe(result['schedule'],use_container_width=True,hide_index=True)
            if result['unschedulable']:
                st.error('Some tasks cannot fit before their deadlines or have unmet prerequisites.')
                st.dataframe(result['unschedulable'],use_container_width=True,hide_index=True)
            if result['conflicts']:
                st.warning('Deadline capacity conflicts detected')
                st.dataframe(result['conflicts'],use_container_width=True,hide_index=True)
            if not result['schedule']:
                st.info('Add availability for upcoming dates to create a plan.')
