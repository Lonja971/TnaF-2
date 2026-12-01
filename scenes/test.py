from engine.scene import Scene
from utils.save import update_config_value
import time

class Test(Scene):
    def __init__(self, app, save_state, params):
        super().__init__(app)
        self.save_state = save_state
        self.curr_frame_data = {
            "room": "newspaper",
            "sprites": {
                "soon": {
                    "type": "static"
                },
                "text": {
                    "type": "generated",
                    "data": {
                        "text": "no place to run"
                    }
                },
                "text2": {
                    "type": "generated",
                    "data": {
                        "text": "soon"
                    }
                }
            }
        }

        super().on_enter()

    def on_enter(self):
        pass

    def handle_input(self, input):
        pass

    def extra_update(self):
        pass