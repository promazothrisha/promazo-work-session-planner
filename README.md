# ProMazo Work Session Planner

## Overview

The Work Session Planner automatically identifies upcoming work sessions in a Fellow's Google Calendar and schedules tasks around existing meetings based on estimated task durations.

The application runs locally and does not require paid hosting.

## Initial Setup

1. Install Python 3.11 or newer from https://www.python.org/downloads/.
2. Download and unzip the ProMazo Work Session Planner project.
3. Obtain the approved `credentials.json` file and place it inside the project folder.
4. Open a terminal and navigate to the project folder.
5. Ensure that all current worksesssions in your personal Google Calendar have "shift" or "session" in the title.

### Mac Users

Run:

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run planner_ui.py
```

### Windows Users

Run the following in Command Prompt:

```bash
py -m venv venv
venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m streamlit run planner_ui.py
```

## Using the Planner

1. Open http://localhost:8501 in your browser.
2. Select your desired planning date range.
3. Connect your ProMazo Google Calendar.
4. Authorize calendar access using your own Google account.
5. Review the automatically detected work sessions.
6. Enter your tasks and estimated durations.
7. Generate your proposed schedule.

## Current Limitations

- Work sessions are identified using the keywords "session" and "shift."
- Tasks are not split across multiple time blocks.
- Tasks are scheduled using a first-fit algorithm.
- Only the primary Google Calendar is supported.
- The current version assumes Eastern Time.
- Schedules are proposed but not automatically added to Google Calendar.

## Privacy

Calendar authentication is stored locally on each user's computer. Do not share your generated `token.json` file.

## Closing the Application

Press Ctrl + C in your terminal to stop the application.