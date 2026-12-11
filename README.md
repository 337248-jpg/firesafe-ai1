# FireSafe AI

**Smart Fire Prevention Assistant.** A beginner-friendly AI app built with Python, Streamlit and scikit-learn.

## My project

| | |
|---|---|
| **App name** | FireSafe AI |
| **Who will use it** | Homeowners, renters and busy families who want to lower fire risk at home without being safety experts |
| **Problem it solves** | Hidden fire hazards are hard to spot, checking every room takes time, and it is unclear what to fix first |
| **User inputs** | Cooking habits, open flames, space heaters, power strips, smoke alarm testing, fire extinguisher |
| **AI output** | A risk level (Low, Medium or High), the top hazards, and an action checklist in order of importance |
| **Example** | Cooks and sometimes leaves the stove, 2 space heaters, 4 power strips, alarm not tested, no extinguisher: **High** risk, with fixes starting at unattended cooking |
| **Why the result is useful** | The user knows what to fix today instead of guessing |

## How it works

1. **Inputs:** the user answers six questions in a Streamlit form.
2. **AI:** a random forest (scikit-learn), which is a group of decision trees that vote, predicts the risk level. It learned from the made-up example homes in `data/home_fire_examples.csv`.
3. **Output:** the app shows the risk level, the top hazards and a checklist of fixes. The hazards and fixes come from simple safety rules in `app.py`.

## Files

```
firesafe-ai/
  app.py                          the whole app
  requirements.txt                the packages the app needs
  data/home_fire_examples.csv     made-up training examples
  README.md                       this file
```

## Run it on your computer (Windows and Thonny)

1. Open Thonny and choose **Tools > Manage packages**. Install `streamlit`, `scikit-learn` and `pandas`.
2. Choose **Tools > Open system shell**.
3. In the shell, go to your project folder, for example: `cd C:\Users\YourName\firesafe-ai`
4. Run: `python -m streamlit run app.py`
5. Your browser opens the app. Press `Ctrl+C` in the shell to stop it.

## Put it on GitHub

You do not need to install Git. You can use the GitHub website.

1. Make a free account at [github.com](https://github.com).
2. Click **New repository**. Name it `firesafe-ai`, choose **Public**, and leave "Add a README file" unchecked. Click **Create repository**.
3. Click **uploading an existing file**.
4. Drag in everything from your `firesafe-ai` folder: `app.py`, `requirements.txt`, `README.md` and the `data` folder.
5. Click **Commit changes**.

## Put it online with Streamlit Community Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
2. Click **Create app** and choose your `firesafe-ai` repository.
3. Set the branch to `main` and the main file path to `app.py`.
4. Click **Deploy**. After a minute or two you get a public link you can share.

## Make it your own

- Change the questions, hazards and fixes in `app.py`.
- Replace the made-up data in `data/home_fire_examples.csv` with real examples to improve the model.
- Keep the CSV column names the same as the `FEATURES` list in `app.py`, or change both together.

## Important

FireSafe AI is a learning project. The training data is made up and the advice is general. It is not a substitute for a professional fire safety inspection. In an emergency, call your local emergency number.
