# Phase 0 · Lesson 7 — How Software Is Built and Shipped

This is a **local classroom simulation** of software delivery. It is intentionally small and uses only Python 3, Bash, and standard Lubuntu tools. It is **not a production web server**. The real Git module comes later; students do not need a GitHub account, commits, or branches.

## Getting the project

On Lubuntu, either clone the public repository:

```bash
git clone https://github.com/PyCharmedMe/phase0-lesson07-release-lab.git
cd phase0-lesson07-release-lab
```

Or use **Code > Download ZIP** in GitHub, extract it in the Lubuntu file manager, and open QTerminal in the extracted folder. You may need to rename the unzipped folder to `phase0-lesson07-release-lab` for convenience, but no Git commands are needed.

## Mission overview

The Course Portal covers eight real Phase 0 lessons. Six are marked completed, so progress should show **6 / 8 (75%)**. A recently added progress feature has affected the original lesson list.

Open QTerminal **in this project folder** and use the following commands. Do not type the `$` prompt displayed by your terminal.

### Prepare and explore

```bash
bash scripts/setup-lab.sh
python3 app/portal_server.py --serve
```

While the server is running, open **http://127.0.0.1:8082 in a browser INSIDE Lubuntu**. Keep QTerminal open, and press **Ctrl+C** when you are finished observing the page.

### Mission 3 — Find and fix the regression

The progress tracker should show **6 / 8**, and the complete catalog should show **all eight lessons**. Identify why the original catalog is incomplete. Change only the relevant setting in `config/portal.yaml` using FeatherPad and save.

```bash
bash scripts/check-release.sh
```

The checker should now pass both the progress and catalog checks. Then package the tested release:

```bash
bash scripts/build-release.sh
bash scripts/deploy-local.sh v1.1
```

Visit the same address inside Lubuntu. Confirm the version and both features. Press **Ctrl+C** to stop the server before continuing.

### Mission 4 — A new report feature causes an incident

The development team has supplied a separate **v1.2 release candidate**, including a new report function. You are not expected to debug or rewrite the Python code.

```bash
bash scripts/deploy-local.sh v1.2
```

Open the portal, observe that it loads, then click **Generate report**. The local application terminates with a deliberately triggered classroom error. Read the QTerminal error message and record which version was running.

Recover from the previously verified package:

```bash
bash scripts/rollback-local.sh
```

Open **http://127.0.0.1:8082** again and verify the working portal has returned. End with **Ctrl+C**.

## Safety and scope

- Run these commands **inside Lubuntu** in the **extracted project folder**. Windows `localhost` is not the target.
- All web access is bound to `127.0.0.1`; nothing is published to the internet.
- No `sudo`, `pip`, Docker, Git commit, Git push, or Python programming is needed.
- The scripts never modify your Lesson 6 project, and local deployments go into `deployments/`.
- `releases/course-portal-v1.0.tar.gz` and `releases/course-portal-v1.2.tar.gz` are provided. The working v1.1 archive is built by you and stays local.
- The `portal_server.py` includes a **small, intentionally restricted YAML reader** for these exact classroom files. It is not a substitute for a general YAML parser.
- The report incident deliberately stops this basic server process. Real web frameworks and service managers can isolate/restart failed requests; the goal here is release recovery, not server engineering.

### Instructor note

The instructor has separate recovery and validation notes. Please work from the mission requirements, observable results, and the errors you see.
