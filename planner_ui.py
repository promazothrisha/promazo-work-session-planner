import re
from datetime import datetime, date, time, timedelta
import streamlit as st
from calendar_service import connect_calendar, get_calendar_events, TIMEZONE
from scheduler import find_free_slots, schedule_tasks

st.set_page_config(page_title='ProMazo | Work Session Planner', page_icon='📅', layout='wide')
st.markdown('''<style>
.stApp {background:#f5f7f6;color:#18332c;} [data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1440px;padding-top:1.5rem;padding-bottom:3rem;}
h1,h2,h3 {color:#173e32 !important;} p,label {color:#344a42;}
[data-testid="stVerticalBlockBorderWrapper"] {background:white;border-radius:16px;border-color:#dce6e0;}
.stButton > button[kind="primary"] {background:#21664e;border:0;border-radius:9px;color:white;font-weight:600;} .stButton > button[kind="primary"] p {color:white !important;} .stButton > button:disabled {opacity:.55;}
[data-testid="stMetric"] {background:white;border:1px solid #dce6e0;padding:16px;border-radius:12px;}
[data-testid="stMetricValue"] {color:#21664e;}
.kicker {color:#21664e;font-size:12px;font-weight:750;letter-spacing:2px;text-transform:uppercase;}
.hero {background:#173e32;padding:18px 24px;border-radius:18px;margin-bottom:12px;color:white;}
.hero h1 {color:white !important;margin:5px 0 8px;font-size:28px;}.hero p {color:#d3e6db;margin:0;}.hero .kicker {color:#a8d9be;}
</style>''', unsafe_allow_html=True)


def parse_time(value):
    raw = value.get('dateTime', value.get('date'))
    dt = datetime.fromisoformat(raw.replace('Z', '+00:00'))
    return (dt if dt.tzinfo else dt.replace(tzinfo=TIMEZONE)).astimezone(TIMEZONE)


def candidate(event):
    return ('dateTime' in event.get('start', {}) and
            bool(re.search(r'\b(sessions?|shifts?)\b', event.get('summary', ''), re.I)))


def merge(intervals):
    result = []
    for a,b in sorted(intervals):
        if a >= b: continue
        if result and a <= result[-1][1]:
            result[-1] = (result[-1][0], max(b,result[-1][1]))
        else: result.append((a,b))
    return result


def label(event):
    a,b = parse_time(event['start']),parse_time(event['end'])
    return f"{event.get('summary','Untitled')} · {a:%a, %b %d · %I:%M %p} – {b:%I:%M %p}"


def minutes(intervals):
    return sum((b-a).total_seconds()/60 for a,b in intervals)


def invalidate():
    st.session_state.pop('plan',None)

st.markdown('<div class="hero"><div class="kicker">ProMazo / Fellow tools</div><h1>Plan my work sessions</h1><p>Turn your upcoming shifts into a focused, meeting-aware task plan.</p></div>',unsafe_allow_html=True)
left,right=st.columns([1.15,1],gap='large')
with left:
    task_panel=st.container(border=True)
    with st.container(border=True):
        st.markdown('<div class="kicker">02 / Calendar</div>',unsafe_allow_html=True)
        st.subheader('Work sessions')
        today=datetime.now(TIMEZONE).date()
        dates=st.columns(2)
        start=dates[0].date_input('From',today,key='from_date',on_change=invalidate)
        end=dates[1].date_input('Through',today+timedelta(days=6),key='to_date',on_change=invalidate)
        st.caption('Google Calendar · Primary calendar · Eastern time')
        if st.button('Connect & find sessions',type='primary',use_container_width=True):
            invalidate()
            st.session_state.pop('loaded',None)
            if end<start:
                st.error('Choose an end date on or after the start date.')
            else:
                a=max(datetime.combine(start,time.min,TIMEZONE),datetime.now(TIMEZONE))
                b=datetime.combine(end+timedelta(days=1),time.min,TIMEZONE)
                if a>=b: st.error('Choose a date range that includes future time.')
                else:
                    try:
                        with st.spinner('Connecting to Google Calendar… Complete sign-in in your browser if prompted.'):
                            service=connect_calendar()
                            events=get_calendar_events(service,a,b)
                        events=[e for e in events if e.get('status')!='cancelled' and e.get('start') and e.get('end')]
                        st.session_state.loaded=(start,end,a,b,events)
                        st.session_state.pop('selected_sessions',None)
                        for key in list(st.session_state):
                            if key.startswith('session_'):
                                del st.session_state[key]
                    except Exception as exc:
                        st.error(f'Calendar connection failed: {type(exc).__name__}. Check your terminal and credentials.')
        loaded=st.session_state.get('loaded')
        slots=[]
        selected=[]
        ready=bool(loaded and loaded[:2]==(start,end))
        if ready:
            _,_,a,b,events=loaded
            candidates=[e for e in events if candidate(e)]
            if not candidates: st.warning('No events with “session” or “shift” in their titles were found.')
            else:
                st.success(f'{len(candidates)} potential work sessions found')
                lookup={e['id']:e for e in candidates}
                if 'selected_sessions' not in st.session_state:
                    st.session_state.selected_sessions=list(lookup)
                selected=[]
                with st.expander('Review work sessions', expanded=False):
                    st.caption('Uncheck any event that is not a work shift.')
                    for event_id,event in lookup.items():
                        if st.checkbox(label(event),value=event_id in st.session_state.selected_sessions,key='session_'+event_id,on_change=invalidate):
                            selected.append(event_id)
                st.session_state.selected_sessions=selected
                st.caption(f'{len(selected)} work sessions selected')
                busy=[(parse_time(e['start']),parse_time(e['end'])) for e in events if e['id'] not in selected and e.get('transparency')!='transparent']
                windows=merge([(max(a,parse_time(lookup[i]['start'])),min(b,parse_time(lookup[i]['end']))) for i in selected])
                slots=[slot for x,y in windows for slot in find_free_slots(x,y,busy)]
                if selected and not slots: st.warning('No open time remains inside the selected sessions.')
                if slots:
                    with st.expander('View available time blocks'):
                        for x,y in slots: st.write(f'{x:%a, %b %d} · {x:%I:%M %p} – {y:%I:%M %p}')
        elif loaded: st.info('Date range changed. Find sessions again to refresh availability.')
    with task_panel:
        st.markdown('<div class="kicker">01 / Tasks</div>',unsafe_allow_html=True)
        st.subheader('Your tasks')
        st.caption('Add tasks in priority order.')
        if 'task_ids' not in st.session_state:
            st.session_state.task_ids=[0]
            st.session_state.next_task_id=1
        def add_task():
            st.session_state.task_ids.append(st.session_state.next_task_id)
            st.session_state.next_task_id+=1
            invalidate()
        def remove_task(task_id):
            st.session_state.task_ids.remove(task_id)
            invalidate()
        tasks=[]; invalid=False
        for task_id in st.session_state.task_ids:
            name_col,duration_col,remove_col=st.columns([3,1.55,.55],gap='small',vertical_alignment='bottom')
            name=name_col.text_input('Task name',key=f'task_name_{task_id}',placeholder='e.g. Build slides',on_change=invalidate).strip()
            duration=duration_col.number_input('Minutes',min_value=1,max_value=1440,value=30,step=5,key=f'task_duration_{task_id}',on_change=invalidate)
            remove_col.button('×',key=f'remove_{task_id}',help='Remove task',on_click=remove_task,args=(task_id,))
            if name:
                tasks.append({'name':name,'duration':int(duration)})
        st.button('+ Add task',on_click=add_task)
        st.caption(f"{len(tasks)} tasks · {sum(t['duration'] for t in tasks)} minutes requested")
        if invalid: st.error('Each named task needs a positive whole-number duration.')
        if st.button('Generate my schedule',type='primary',use_container_width=True,disabled=not (ready and slots and tasks and not invalid)):
            now=datetime.now(TIMEZONE)
            fresh_slots=[(max(x,now),y) for x,y in slots if y>max(x,now)]
            scheduled,unscheduled=schedule_tasks(tasks,fresh_slots)
            st.session_state.plan=(sorted(scheduled,key=lambda t:t['start']),unscheduled,minutes(fresh_slots),len(selected))
with right:
    st.markdown('<div class="kicker">03 / Your plan</div>',unsafe_allow_html=True)
    st.subheader('Work session schedule')
    plan=st.session_state.get('plan')
    if not plan:
        with st.container(border=True):
            st.markdown('### Your schedule will appear here')
            st.write('Connect your calendar, confirm your work sessions, and add your tasks to get started.')
            st.caption('Tasks are placed only inside selected work sessions, around existing busy events.')
    else:
        scheduled,unscheduled,available,count=plan
        used=sum((t['end']-t['start']).total_seconds()/60 for t in scheduled)
        cols=st.columns(3)
        cols[0].metric('Tasks planned',len(scheduled))
        cols[1].metric('Scheduled',f'{used/60:g} h')
        cols[2].metric('Free time',f'{max(0,available-used)/60:.1f} h')
        st.progress(min(1,used/available) if available else 0)
        st.caption(f'{count} selected work sessions · {used:.0f} of {available:.0f} available minutes planned')
        current=None
        for task in scheduled:
            if task['start'].date()!=current:
                current=task['start'].date()
                st.markdown(f"#### {task['start']:%A, %B %d}")
            with st.container(border=True):
                c,d=st.columns([1,2])
                c.caption(f"{task['start']:%I:%M %p} – {task['end']:%I:%M %p}")
                d.text(task['task'])
                d.caption(f"{(task['end']-task['start']).total_seconds()/60:.0f} min · Proposed task")
        if unscheduled:
            st.warning(f'{len(unscheduled)} task(s) could not fit into a continuous free block.')
            for t in unscheduled: st.text(f"{t['name']} · {t['duration']} min")
        st.info('Preview only. Nothing has been added to Google Calendar.')
        import csv,io
        out=io.StringIO(); writer=csv.writer(out);writer.writerow(['Task','Start','End'])
        for t in scheduled: writer.writerow([t['task'],t['start'].isoformat(),t['end'].isoformat()])
        st.download_button('Download schedule (CSV)',out.getvalue(),'work-session-plan.csv','text/csv',use_container_width=True)
    st.caption('Work Session Planner · Standalone prototype')
