# ProMazo Work Session Planner

## Overview

The Work Session Planner automatically identifies upcoming work sessions in a Fellow's Google Calendar and schedules tasks around existing meetings based on estimated task durations.

The application runs locally and does not require paid hosting.

## Google Calendar Authentication

The Work Session Planner requires two files, `credentials.json` and `token.json`, to securely access your Google Calendar.

### Step 1: Obtain the Credentials File

If ProMazo has already provided an approved `credentials.json` file, download it, place it inside the project folder, and skip to Step 2.

Otherwise, follow the instructions below to create your own credentials, subject to ProMazo's Google Workspace policies.

**Create a Google Cloud Project**

1. Navigate to [Google Cloud Console](https://console.cloud.google.com/).
2. Sign in using your ProMazo Google account.
3. Click the project dropdown at the top of the page.
4. Select **New Project**.
5. Name the project "ProMazo Work Session Planner."
6. Click **Create** and select your newly created project.

**Enable the Google Calendar API**

1. Navigate to **APIs & Services → Library**.
2. Search for "Google Calendar API."
3. Select the Google Calendar API.
4. Click **Enable**.

**Configure the OAuth Consent Screen**

1. Navigate to **Google Auth Platform → Branding**.
2. Click **Get Started**.
3. Enter "ProMazo Work Session Planner" as the application name.
4. Select your email address as the user support email.
5. Under Audience, select **Internal** if available. Otherwise, select **External** for testing.
6. Enter your email address under Contact Information.
7. Complete the configuration.
8. If you selected External and the application is in Testing mode, navigate to **Audience → Test Users**, click **Add Users**, and add the email address associated with your Google Calendar.

**Generate and Download Credentials**

1. Navigate to **Google Auth Platform → Clients**.
2. Click **Create Client**.
3. Select **Desktop app** as the application type.
4. Enter "Work Session Planner" as the name.
5. Click **Create**.
6. Click **Download JSON** to download the credentials file.
7. Rename the downloaded file to `credentials.json`.
8. Move the file into the Work Session Planner project folder, alongside `planner_ui.py` and `requirements.txt`.

Do not upload this file to GitHub or share it publicly.

### Step 2: Generate Your Token File

The `token.json` file is automatically generated when you connect your Google Calendar for the first time. You do not need to manually create or download this file.

After completing the Initial Setup instructions:

1. Launch the Work Session Planner.
2. Click the option to connect your Google Calendar.
3. A Google authentication page should open in your browser.
4. Select the Google account containing your ProMazo work sessions.
5. Review the requested calendar permissions and authorize access.
6. Return to the Work Session Planner.
7. Verify that a `token.json` file has appeared in your project folder.

The application uses this file to maintain your calendar authorization across future sessions without requiring you to sign in every time.

### Step 3: Verify Your Project Folder

After completing authentication, your project folder should contain the following files, in addition to any other original project files:

```
ProMazo Work Session Planner/
├── planner_ui.py
├── requirements.txt
├── credentials.json
├── token.json
└── venv/
```

### Authentication Troubleshooting

- **Credentials file not found:** Ensure that the file is named exactly `credentials.json` and is located inside the project folder.
- **Access denied:** Verify that your Google account is authorized to use the application. If the application is in External Testing mode, ensure your email address is listed as a test user.
- **Organization access blocked:** Contact your ProMazo Google Workspace administrator.
- **Expired or invalid token:** Delete `token.json`, restart the application, and authorize your Google Calendar again.
- **Incorrect calendar connected:** Delete `token.json` and repeat the authentication process using the correct Google account.
- **Repeated authentication requests:** External applications in Testing mode may require reauthorization every seven days.

Both authentication files should remain on your local computer and should not be uploaded to the public GitHub repository. Never share your personal `token.json` file.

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