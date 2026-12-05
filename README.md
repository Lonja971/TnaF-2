![Poster](images/big-logo.png)

# TERMINAL Nights at Freddy's 2

**TnaF2** is a fan-made parody inspired by *Five Nights at Freddy's 2*, reimagined entirely within a terminal interface.

The entire game takes place in a text-based environment, creating a unique blend of tension, suspense, and retro atmosphere.

You play as a night security guard who, for some mysterious reason, has decided to watch over a pizzeria filled with animatronics that, for some equally mysterious reason, start moving at night.

Can they really be that scary?

You have a flashlight, a Freddy mask, and a security tablet with access to the cameras. That's pretty much everything you get to survive until 6 AM.

Good luck. You're going to need it.

---

# Installation

The game is entirely written in **Python** and runs directly in your terminal. No graphical interface is required.

Before installing and running the game, make sure you have the following:

### Requirements

- **Python 3.13 or newer** — [Download Python](https://www.python.org/downloads/).
- **pip** — Python's package installer. It is usually included with modern Python installations. If you don't have it, check this [installation guide](https://www.geeksforgeeks.org/installation-guide/how-to-install-pip-on-windows/).

### How to run the game

1. Download the game's ZIP archive and extract it to a folder of your choice.
2. Open your terminal (Command Prompt, PowerShell, or Terminal).
3. Navigate to the game's directory. For example:

   ```bash
   cd TnaF2-master
   ```

4. Install all required dependencies using pip:
    ```bash
    pip install -r req.txt
    ```
    This will automatically install all the Python libraries required by the game.

5. Start the game using one of the following commands, depending on your operating system and Python installation:

   ```bash
   py main.py
   ```

   ```bash
   python main.py
   ```

   ```bash
   python3 main.py
   ```

6. Enjoy the night shift!

**Having trouble launching the game?**

- If the `python` command doesn't work, try `py` or `python3` instead.
- Make sure Python is installed correctly and added to your system's PATH.
- If you encounter missing module errors, make sure pip is installed and check whether the project includes a `requirements.txt` file.

### Terminal display issues

If the game looks distorted, some characters are missing, or the interface doesn't fit properly:

1. Try increasing the terminal window size.
2. You can also use `Ctrl` + `-` to decrease the terminal's font size.
3. Restart the game using `py main.py` (or the appropriate command for your system).

For the best experience, use a terminal window large enough to display the entire game interface.

If you're new to Python, consider looking up **"How to install and run Python programs"**.

---

# Controls

Here are all the available keyboard controls:

| Key | Action |
|---|---|
| `Z` | Turn on the left office light |
| `X` | Turn on the center office light / interact with the center camera |
| `C` | Turn on the right office light / use the action button |
| `ENTER` | Confirm / perform an action |
| `1` – `0` | Switch to a specific camera |
| `-` and `=` | Switch to additional cameras |
| `←` / `→` | Move left/right and navigate between cameras |
| `↑` / `↓` | Raise the security tablet / put on the Freddy mask |
| `esc` | Exit |


**Note:** Some controls may behave differently depending on whether you're in the office or using the security tablet.

---

# Gameplay

Your objective is simple: **survive until 6 AM.**

Keep an eye on the animatronics using your security cameras, use your flashlight to check the office, and don't forget about your mask.

Every tool you have is important, so use them wisely.

Stay alert, watch your surroundings, and whatever you do... don't let them get too close.

---

# Credits & Disclaimer

**TERMINAL Nights at Freddy's 2 (TnaF2)** is an unofficial fan-made parody inspired by *Five Nights at Freddy's 2*.

This project is not affiliated with, endorsed by, or officially connected to Scott Cawthon or the original *Five Nights at Freddy's* franchise.

All rights to the original franchise, characters, and related intellectual property belong to their respective owners.

Thank you for checking out the project!

**Have fun, and survive until 6 AM!**