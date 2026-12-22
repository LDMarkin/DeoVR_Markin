# DeoVR: E2E autotest for video search and playback

English | [Русский](README.ru.md)

Stack: Python, Playwright, behave (BDD, Gherkin), Google Chrome.

## 1. E2E scenario

**Scenario:** an unauthorized user finds a free video through search and plays it.

**Why this scenario:**

- Watching videos is the key feature of DeoVR.
- The scenario covers the home page, search, the video page and the player.
- No account, payment or VR headset is required.

## 2. Preconditions

- Website under test: https://deovr.com/
- Google Chrome is installed.
- The user is not signed in.
- The free video "Geese on the Water | 8K VR180 3D" is published on the website.

## 3. Steps and expected results

| # | Step | Expected result |
|---|---|---|
| 1 | Open https://deovr.com/ | The home page opens with the "VR Videos" heading |
| 2 | Type `Geese on the Water` in the search field and press Enter | The results page opens and contains the video "Geese on the Water \| 8K VR180 3D" without a Premium label |
| 3 | Click the video title in the results | The page of this video opens and the Play button is visible in the player |
| 4 | Click Play | The video is playing: the button changes to Pause, the timer advances by at least 5 seconds, the picture changes |
| 5 | Check the network requests for the whole scenario | There are no 4xx or 5xx responses and no failed connections |

Gherkin scenario: [features/video_playback.feature](features/video_playback.feature)

## 4. Installation and run

**Requirements:**

- Python ≥ 3.12
- Google Chrome

**Step 1. Download the project**

On the GitHub repository page, click **Code → Download ZIP** and unpack the archive.

**Step 2. Open a terminal in the project folder**

- With PyCharm: **File → Open**, select the project folder, then open **Terminal** at the bottom of the window.
- Without PyCharm: open Terminal (macOS) or PowerShell (Windows) and go to the project folder with `cd <path to the folder>`.

**Step 3. Install and run**

macOS (Terminal):

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
behave
```

Windows (PowerShell):

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
.venv\Scripts\behave
```

These commands create an environment, install the libraries, create the settings file and run the autotest.

> The commands use Python 3.13. If you have another version, replace `3.13` with yours, for example `3.12`.

The autotest opens a Chrome window and takes about 15 seconds. The website URL, search query and video title can be changed in the `.env` file.

## 5. Results

Successful result in the terminal: `1 scenario passed, 0 failed`.

**Negative check:** in `.env`, comment out the working `VIDEO_TITLE` line and uncomment the line with the nonexistent video. The test should fail at the step `the free video should be in the search results`.

Reports are saved in the `artifacts/` folder:

- `final_screen.png` — the final screen;
- `network.har` — the list of network requests without their content;
- `network_errors.json` — failed requests with the server response text;
- `console.json` — browser console messages and JavaScript errors.

## 6. Project structure

```text
features/
  video_playback.feature         # Scenario in Gherkin (BDD approach)
  steps/
    preconditions_browser.py     # Preconditions (Chrome launch, network and console recording)
    video_playback_steps.py      # Scenario steps and checks
requirements.txt                 # Project libraries
.env.example                     # Settings example: website URL, search query, video title
chrome_macos.sh                  # Launches Chrome on macOS without hanging on close
```

## 7. Notes

- The player draws the video on a `<canvas>`, and there is no `<video>` tag on the page. Playback is therefore checked by the button, the timer and the change of picture.
- The network check covers all domains, including ads and analytics. Requests cancelled by the browser itself (`ERR_ABORTED`) are not treated as errors.
- Console errors are saved to the report but do not fail the test.
- The autotest has been verified on macOS. The Windows commands are prepared, but the autotest has not been run on Windows yet.

## 8. AI workflow

**Tool:** Claude Code.

**Roles:** I chose the scenario, set the requirements, reviewed the results and decided what to change. The AI wrote the code and ran the tests under my direction.

**My key prompts:**

- Use my existing automation work (behave + Playwright) as a base and adapt it for the new autotest.
- Find the video, start it and confirm that it is really playing and that the requests complete without errors.
- Prepare the project to run on Windows and macOS.
- Save the server response text for 4xx and 5xx errors.

**What the AI did well:**

- Implemented the whole path: found the video, started it, and confirmed playback and the absence of request errors.
- Found that the video is drawn on a `<canvas>` and chose a suitable check.
- Verified that the test fails when the video is paused or the server returns 500.
- Found why Chrome was hanging on macOS.

**What I fixed and improved after review:**

- **Feature scenario:** rewrote the steps from technical wording into user actions, clarified the user role, added the `@e2e` tag.
- **Reports:** added the server response text for 4xx and 5xx errors, so the cause is visible right away.
- **Settings:** moved the website URL, search query and video title to `.env`.
- **Installation:** removed pytest (it duplicated behave) and replaced Poetry with `requirements.txt`.
- **Running on another computer:** asked to check Windows and a clean installation. Two bugs were found and fixed: the `requirements.txt` encoding on Windows, and the lost permission to run a file on macOS after uploading through the GitHub website.
- **Negative check:** added an option with a nonexistent video. The test fails at the search step, as it should.

**Outcome:** based on this project, I built my own Claude Code skill with the workflow, style rules and a project template for future autotests.
