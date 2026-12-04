import curses, time, random, sys
from engine.scene import Scene
from utils.log import debug_log
from utils.save import load_config
from pynput import keyboard
from scenes.helpers import new_game, check_night_start_events

class MainMenu(Scene):
    def __init__(self, app, save_state, params):
        super().__init__(app)
        self.save_state = save_state
        self.is_confirming_new_game = False
        self.confirmation_selection = 1
        self.saved_menu_options = None
        self.stars_count = 0
        self.check_stars_count()
        self.options_action = [
            lambda: check_night_start_events(self.app, self.save_state.data["curr_night"], self.save_state),
        ]
        self.bg_anim_data = {
            "chica": {
                "old": "menu_anim_old_chica",
                "toy": "menu_anim_toy_chica",
                "toy_interval": [3, 15],
                "old_interval": 3
            },
            "bonnie": {
                "old": "menu_anim_old_bonnie",
                "toy": "menu_anim_toy_bonnie",
                "toy_interval": [3, 15],
                "old_interval": 3
            },
            "freddy": {
                "old": "menu_anim_old_freddy",
                "toy": "menu_anim_toy_freddy",
                "toy_interval": [3, 15],
                "old_interval": 3
            },
        }

        self.curr_frame_data = {
            "room": "main_menu",
            "sprites": {
                "main_menu_options": {
                    "type": "generated",
                    "data": {
                        "selected": 0,
                        "options": [f"Night {self.save_state.data["curr_night"]}"]
                    }
                },
                "menu_logo_text": {
                    "type": "static"
                },
                "stars": {
                    "type": "generated",
                    "data": {
                        "count": self.stars_count
                    }
                },
                "developer": {
                    "type": "generated",
                    "data": {
                        "text": "Mr.Stinger__"
                    }
                },
                "menu_anim_toy_freddy": {
                    "type": "static"
                },
                "menu_anim_toy_bonnie": {
                    "type": "static"
                },
                "menu_anim_toy_chica": {
                    "type": "static"
                }
            }
        }

        self.add_extra_options()

        super().on_enter()

    def on_enter(self):
        self.save_state.update()
        self.is_confirming_new_game = False
        self.confirmation_selection = 1
        self.saved_menu_options = None
        self.curr_frame_data["sprites"].pop("new_game_confirmation", None)
        self.options_action = [
            lambda: check_night_start_events(self.app, self.save_state.data["curr_night"], self.save_state),
        ]
        self.curr_frame_data["sprites"]["main_menu_options"]["data"]["options"] = [f"Night {self.save_state.data["curr_night"]}"]

        self.add_extra_options()

    def handle_input(self, input):
        if self.is_confirming_new_game:
            self.handle_new_game_confirmation_input(input)
            return

        menu_element = self.curr_frame_data["sprites"]["main_menu_options"]
        data = menu_element["data"]

        selected_option = data["selected"]
        options = data["options"]

        if input.was_pressed(keyboard.Key.up):
            if selected_option > 0:
                selected_option -= 1

        if input.was_pressed(keyboard.Key.down):
            if selected_option < len(options) - 1:
                selected_option += 1

        if input.was_pressed(keyboard.Key.esc):
            exit()

        if input.was_pressed(keyboard.Key.enter) or input.was_pressed(keyboard.KeyCode.from_char("z")):
            action = self.options_action[selected_option]
            action()

        data["selected"] = selected_option

    def handle_new_game_confirmation_input(self, input):
        selection_changed = False

        if input.was_pressed(keyboard.Key.up) or input.was_pressed(keyboard.Key.left):
            selection_changed = self.confirmation_selection != 0
            self.confirmation_selection = 0
        elif input.was_pressed(keyboard.Key.down) or input.was_pressed(keyboard.Key.right):
            selection_changed = self.confirmation_selection != 1
            self.confirmation_selection = 1

        if input.was_pressed(keyboard.Key.esc):
            self.cancel_new_game_confirmation()
            return

        if input.was_pressed(keyboard.Key.enter) or input.was_pressed(keyboard.KeyCode.from_char("z")):
            if self.confirmation_selection == 0:
                self.is_confirming_new_game = False
                self.curr_frame_data["sprites"].pop("new_game_confirmation", None)
                self.saved_menu_options = None
                new_game(self.app, self.save_state.update)
            else:
                self.cancel_new_game_confirmation()
            return

        if selection_changed:
            self.update_new_game_confirmation()

    def start_new_game_confirmation(self):
        self.is_confirming_new_game = True
        self.confirmation_selection = 1
        self.saved_menu_options = self.curr_frame_data["sprites"].pop("main_menu_options", None)
        self.update_new_game_confirmation()

    def update_new_game_confirmation(self):
        choice = "[ YES ]       NO" if self.confirmation_selection == 0 else "YES       [ NO ]"
        self.curr_frame_data["sprites"]["new_game_confirmation"] = {
            "type": "generated",
            "data": {
                "text": f"RESET ALL PROGRESS?/nARE YOU SURE?/n{choice}/nARROWS: SELECT/nENTER: CONFIRM/nESC: CANCEL"
            }
        }

    def cancel_new_game_confirmation(self):
        self.is_confirming_new_game = False
        self.curr_frame_data["sprites"].pop("new_game_confirmation", None)
        if self.saved_menu_options is not None:
            self.curr_frame_data["sprites"]["main_menu_options"] = self.saved_menu_options
        self.saved_menu_options = None

    def check_stars_count(self):
        comp_nights =  self.save_state.data["completed_nights"]
        if 5 in comp_nights:
            self.stars_count = self.stars_count + 1
        if 6 in comp_nights:
            self.stars_count = self.stars_count + 1
        if 7 in comp_nights:
            self.stars_count = self.stars_count + 1

    def extra_update(self):
        now = time.time()

        for name, el in self.bg_anim_data.items():
            toy = el["toy"]
            old = el["old"]

            if "timer" not in el:
                el["timer"] = now + random.uniform(el["toy_interval"][0], el["toy_interval"][1])

            if now >= el["timer"]:
                sprites = self.curr_frame_data["sprites"]

                if toy in sprites:
                    sprites.pop(toy)
                    sprites[old] = {"type": "static"}
                    el["timer"] = now + el["old_interval"]
                elif old in sprites:
                    sprites.pop(old)
                    sprites[toy] = {"type": "static"}
                    el["timer"] = now + random.uniform(el["toy_interval"][0], el["toy_interval"][1])

    def add_extra_options(self):
        if 5 in self.save_state.data["completed_nights"]:
            self.curr_frame_data["sprites"]["main_menu_options"]["data"]["options"].append("Night 6")
            self.options_action.append(lambda: self.app.set_scene("game", {"night_num": 6}))
        if 6 in self.save_state.data["completed_nights"]:
            self.curr_frame_data["sprites"]["main_menu_options"]["data"]["options"].append("Custom  night")
            self.options_action.append(lambda: self.app.set_scene("custom_options"))
            

        self.curr_frame_data["sprites"]["main_menu_options"]["data"]["options"].append("New  game")
        self.options_action.append(self.start_new_game_confirmation)
        self.curr_frame_data["sprites"]["main_menu_options"]["data"]["options"].append("Instructions")
        self.options_action.append(lambda: self.app.set_scene("instruction"))
        self.curr_frame_data["sprites"]["main_menu_options"]["data"]["options"].append("Quit")
        self.options_action.append(lambda: sys.exit())

