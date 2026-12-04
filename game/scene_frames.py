from config.rooms import ROOMS
from config.sprite_registry import SPRITES
from config.gameplay_tips import DEFAULT_GAME_OVER_TIP, GAME_OVER_TIPS
from utils.log import debug_log
import time

class GameSceneFrames:
    def __init__(self, state, night):
        self.state = state
        self.night = night
        self.last_scene = None
        self.game_over_noice_timer = 0

    def puppet_camera_sprite(self):
        puppet = self.state.animatronics["puppet"]
        if puppet.pos != 11:
            return None

        if not puppet.is_released:
            stage = 1
        elif puppet.escape_progress < 0.5:
            stage = 2
        else:
            stage = 3
        return f"cam_11_puppet{stage}"

    def vent_light_sprite_name(self, side):
        vent_position = 16 if side == "left" else 17
        base_name = f"{side}_light"
        occupants = self.state.locations.get(vent_position, [])
        if not occupants:
            return base_name

        occupant_sprite = f"{base_name}_{occupants[0]}"
        office_room = f"game_office_{self.state.office_pos}"
        if occupant_sprite in ROOMS[office_room]["sprites"]:
            return occupant_sprite
        return base_name

    def office_has_blackout_animatronic(self):
        return any(
            self.state.animatronics[name].causes_office_blackout
            for name in self.state.locations.get(15, [])
            if name in self.state.animatronics
        )

    def office_frames(self, curr_scene_frames, anim_state):
        fan_name = ROOMS[f"game_office_{"l" if self.state.office_pos == "l" else "r"}"]["sprites"]["office_fan_anima"]["name"]
        mask_name_on = "mask_anima_on"
        mask_name_off = "mask_anima_off"

        frames = {
            "room": "game_office_l" if self.state.office_pos == "l" else "game_office_r",
            "sprites": {
                "game_buttery": {
                    "type": "generated",
                    "data": {
                        "value": int(self.state.get_buttery_level())
                    }
                },
                "game_timeblock": {
                    "type": "generated",
                    "data": {
                        "time": self.state.time.time.copy()
                    }
                },
                "game_nightnumber": {
                    "type": "generated",
                    "data": {
                        "number": self.night
                    }
                },
                "office_fan_anima": {
                    "type": "animation",
                    "update_in": SPRITES[fan_name]["update_in"],
                    "frames_num": len(SPRITES[fan_name]["frames"]),
                    "mode": SPRITES[fan_name]["mode"],
                    "data": {
                        "curr_frame": 0,
                        "last_update": time.time()
                    }
                }
            }
        }

        if self.state.state == "screamer_anima":
            frames["sprites"][f"screamer_{self.state.screamer_anima_name}"] = {
                "type": "animation",
                "update_in": SPRITES[f"screamer_{self.state.screamer_anima_name}"]["update_in"],
                "frames_num": len(SPRITES[f"screamer_{self.state.screamer_anima_name}"]["frames"]),
                "mode": SPRITES[f"screamer_{self.state.screamer_anima_name}"]["mode"],
                "data": {
                    "curr_frame": anim_state.get("game_mask_off", {}).get("curr_frame", 0),
                    "last_update": anim_state.get("game_mask_off", {}).get("last_update", time.time())
                }
            }

        if self.state.light == "centre":
            frames["sprites"]["centre_light"] = {
                "type": "static"
            }

            for location in (13, 14):
                for name in self.state.locations.get(location, []):
                    frames["sprites"][f"centre_light_{location}_{name}"] = {
                        "type": "static"
                    }

        if self.state.is_removing_mask:
            frames["sprites"]["game_mask_off"] = {
                "type": "animation",
                "update_in": SPRITES[mask_name_off]["update_in"],
                "frames_num": len(SPRITES[mask_name_off]["frames"]),
                "mode": SPRITES[mask_name_off]["mode"],
                "data": {
                    "curr_frame": anim_state.get("game_mask_off", {}).get("curr_frame", 0),
                    "last_update": anim_state.get("game_mask_off", {}).get("last_update", time.time())
                }
            }
        else:
            if self.state.is_mask == True:
                frames["sprites"]["game_mask_on"] = {
                    "type": "animation",
                    "update_in": SPRITES[mask_name_on]["update_in"],
                    "frames_num": len(SPRITES[mask_name_on]["frames"]),
                    "mode": SPRITES[mask_name_on]["mode"],
                    "data": {
                        "curr_frame": anim_state.get("game_mask_on", {}).get("curr_frame", 0),
                        "last_update": anim_state.get("game_mask_on", {}).get("last_update", time.time()),
                    }
                }

        if self.state.is_tablet_opening_anim:
            if self.state.tablet_anim_dir == "open":
                frames["sprites"]["game_tablet_on"] = {
                    "type": "animation",
                    "update_in": SPRITES["tablet_anima_on"]["update_in"],
                    "frames_num": len(SPRITES["tablet_anima_on"]["frames"]),
                    "mode": SPRITES["tablet_anima_on"]["mode"],
                    "data": {
                        "curr_frame": anim_state.get("game_tablet_on", {}).get("curr_frame", 0),
                        "last_update": anim_state.get("game_tablet_on", {}).get("last_update", time.time())
                    }
                }
            else:
                frames["sprites"]["game_tablet_off"] = {
                    "type": "animation",
                    "update_in": SPRITES["tablet_anima_off"]["update_in"],
                    "frames_num": len(SPRITES["tablet_anima_off"]["frames"]),
                    "mode": SPRITES["tablet_anima_off"]["mode"],
                    "data": {
                        "curr_frame": anim_state.get("game_tablet_off", {}).get("curr_frame", 0),
                        "last_update": anim_state.get("game_tablet_off", {}).get("last_update", time.time())
                    }
                }

        if self.state.music_box.power < 20:
            frames["sprites"]["danger_squard"] = {
                "type": "animation",
                "update_in": SPRITES["danger_squard"]["update_in"],
                "frames_num": len(SPRITES["danger_squard"]["frames"]),
                "mode": SPRITES["danger_squard"]["mode"],
                "data": {
                    "curr_frame": anim_state.get("danger_squard", {}).get("curr_frame", 0),
                    "last_update": anim_state.get("danger_squard", {}).get("last_update", time.time())
                }
            }


        if self.state.office_pos == "l":
            if self.state.light == "left":
                light_sprite = self.vent_light_sprite_name("left")
                frames["sprites"][light_sprite] = {"type": "static"}

        elif self.state.office_pos == "r":
            if self.state.light == "right":
                light_sprite = self.vent_light_sprite_name("right")
                frames["sprites"][light_sprite] = {"type": "static"}

        if 15 in self.state.locations and len(self.state.locations[15]) > 0:
            for name in self.state.locations[15]:
                if f"check_{name}" not in curr_scene_frames:
                    frames["sprites"][f"check_{name}"] = {
                        "type": "animation",
                        "update_in": SPRITES[f"check_{name}"]["update_in"],
                        "frames_num": len(SPRITES[f"check_{name}"]["frames"]),
                        "mode": SPRITES[f"check_{name}"]["mode"],
                        "data": {
                            "curr_frame": anim_state.get(f"check_{name}", {}).get("curr_frame", 0),
                            "last_update": anim_state.get(f"check_{name}", {}).get("last_update", time.time())
                        }
                    }
            if self.office_has_blackout_animatronic():
                frames["sprites"]["blackout"] = {
                    "type": "animation",
                    "update_in": SPRITES["blackout"]["update_in"],
                    "frames_num": len(SPRITES["blackout"]["frames"]),
                    "mode": SPRITES["blackout"]["mode"],
                    "data": {
                        "curr_frame": anim_state.get("blackout", {}).get("curr_frame", 0),
                        "last_update": anim_state.get("blackout", {}).get("last_update", time.time())
                    }
                }

        return frames
    
    def update_office_frames(self, curr_scene_frames, anim_state):
        mask_name_on = "mask_anima_on"
        mask_name_off = "mask_anima_off"
        frames_data = {
            "update": {},
            "delete": []
        }
        curr_sprites_frames = curr_scene_frames["sprites"]

        def update_centre_animatronics():
            anim_sprites = {
                f"centre_light_{location}_{name}"
                for location in (13, 14)
                for name in self.state.locations.get(location, [])
            }

            for sprite_name in anim_sprites:
                if sprite_name not in curr_sprites_frames:
                    frames_data["update"][sprite_name] = {
                        "type": "static"
                    }

            for sprite_name in curr_sprites_frames:
                if sprite_name.startswith("centre_light_") and sprite_name not in anim_sprites:
                    frames_data["delete"].append(sprite_name)

        if self.state.light == "centre":
            if "centre_light" not in curr_sprites_frames:
                frames_data["update"]["centre_light"] = {
                    "type": "static"
                }
            update_centre_animatronics()
        else:
            for sprite_name in curr_sprites_frames:
                if sprite_name == "centre_light" or sprite_name.startswith("centre_light_"):
                    frames_data["delete"].append(sprite_name)

        if self.state.music_box.power < 20 and "danger_squard" not in curr_sprites_frames:
            frames_data["update"]["danger_squard"] = {
                "type": "animation",
                "update_in": SPRITES["danger_squard"]["update_in"],
                "frames_num": len(SPRITES["danger_squard"]["frames"]),
                "mode": SPRITES["danger_squard"]["mode"],
                "data": {
                    "curr_frame": anim_state.get("curr_frame", {}).get("curr_frame", 0),
                    "last_update": anim_state.get("last_update", {}).get("last_update", time.time())
                }
            }
        if self.state.music_box.power >= 20 and "danger_squard" in curr_sprites_frames:
            frames_data["delete"].append("danger_squard")

        if self.state.office_pos == "l":
            if self.state.light == "left":
                light_sprite = self.vent_light_sprite_name("left")
                if light_sprite not in curr_sprites_frames:
                    frames_data["update"][light_sprite] = {"type": "static"}
                for key in curr_sprites_frames:
                    if key.startswith("left_light") and key != light_sprite:
                        frames_data["delete"].append(key)
            else:
                for key in list(curr_sprites_frames.keys()):
                    if key.startswith("left_light"):
                        frames_data["delete"].append(key)

        if self.state.office_pos == "r":
            if self.state.light == "right":
                light_sprite = self.vent_light_sprite_name("right")
                if light_sprite not in curr_sprites_frames:
                    frames_data["update"][light_sprite] = {"type": "static"}
                for key in curr_sprites_frames:
                    if key.startswith("right_light") and key != light_sprite:
                        frames_data["delete"].append(key)
            else:
                for key in list(curr_sprites_frames.keys()):
                    if key.startswith("right_light"):
                        frames_data["delete"].append(key)

        #CHECK
        if 15 in self.state.locations and len(self.state.locations[15]) > 0:
            for name in self.state.locations[15]:
                if f"check_{name}" not in curr_sprites_frames:
                    frames_data["update"][f"check_{name}"] = {
                        "type": "animation",
                        "update_in": SPRITES[f"check_{name}"]["update_in"],
                        "frames_num": len(SPRITES[f"check_{name}"]["frames"]),
                        "mode": SPRITES[f"check_{name}"]["mode"],
                        "data": {
                            "curr_frame": anim_state.get(f"check_{name}", {}).get("curr_frame", 0),
                            "last_update": anim_state.get(f"check_{name}", {}).get("last_update", time.time())
                        }
                    }
            allowed_checks = {f"check_{n}" for n in self.state.locations[15]}
            for key in list(curr_sprites_frames.keys()):
                if key.startswith("check_") and key not in allowed_checks:
                    frames_data["delete"].append(key)
        else:
            for key in list(curr_sprites_frames.keys()):
                if key.startswith("check_"):
                    frames_data["delete"].append(key)

        if self.office_has_blackout_animatronic():
            if "blackout" not in curr_sprites_frames:
                frames_data["update"]["blackout"] = {
                    "type": "animation",
                    "update_in": SPRITES["blackout"]["update_in"],
                    "frames_num": len(SPRITES["blackout"]["frames"]),
                    "mode": SPRITES["blackout"]["mode"],
                    "data": {
                        "curr_frame": anim_state.get("blackout", {}).get("curr_frame", 0),
                        "last_update": anim_state.get("blackout", {}).get("last_update", time.time())
                    }
                }
        elif "blackout" in curr_sprites_frames:
            frames_data["delete"].append("blackout")

        if curr_sprites_frames["game_buttery"]["data"]["value"] != int(self.state.get_buttery_level()):
            frames_data["update"]["game_buttery"] = {
                "type": "generated",
                    "data": {
                        "value": int(self.state.get_buttery_level())
                    }
            }

        if curr_sprites_frames["game_timeblock"]["data"]["time"] != self.state.time:
            frames_data["update"]["game_timeblock"] = {
                "type": "generated",
                    "data": {
                        "time": self.state.time.time.copy()
                    }
            }

        if self.state.is_mask and "game_mask_on" not in curr_sprites_frames:
            frames_data["update"]["game_mask_on"] = {
                "type": "animation",
                "update_in": SPRITES[mask_name_on]["update_in"],
                "frames_num": len(SPRITES[mask_name_on]["frames"]),
                "mode": SPRITES[mask_name_on]["mode"],
                "data": {
                    "curr_frame": 0,
                    "last_update": time.time()
                }
            }

        if not self.state.is_mask and "game_mask_on" in curr_sprites_frames:
            frames_data["delete"].append("game_mask_on")
            frames_data["update"]["game_mask_off"] = {
                "type": "animation",
                "update_in": SPRITES[mask_name_off]["update_in"],
                "frames_num": len(SPRITES[mask_name_off]["frames"]),
                "mode": SPRITES[mask_name_off]["mode"],
                "revers": SPRITES[mask_name_off].get("revers", False),
                "data": {
                    "curr_frame": 0,
                    "last_update": time.time()
                }
            }
            self.state.is_removing_mask = True

        if (
            self.state.is_removing_mask
            and "game_mask_off" not in curr_sprites_frames
            and "game_mask_on" not in curr_sprites_frames
        ):
            frames_data["update"]["game_mask_off"] = {
                "type": "animation",
                "update_in": SPRITES[mask_name_off]["update_in"],
                "frames_num": len(SPRITES[mask_name_off]["frames"]),
                "mode": SPRITES[mask_name_off]["mode"],
                "revers": SPRITES[mask_name_off].get("revers", False),
                "data": {
                    "curr_frame": 0,
                    "last_update": time.time()
                }
            }

        if "game_mask_off" in curr_sprites_frames and curr_sprites_frames["game_mask_off"]["data"]["curr_frame"] == curr_sprites_frames["game_mask_off"]["frames_num"] - 1:
            frames_data["delete"].append("game_mask_off")
            self.state.is_removing_mask = False

        if self.state.is_tablet_opening_anim and self.state.tablet_anim_dir == "open" and "game_tablet_on" not in curr_sprites_frames:
            frames_data["update"]["game_tablet_on"] = {
                "type": "animation",
                "update_in": SPRITES["tablet_anima_on"]["update_in"],
                "frames_num": len(SPRITES["tablet_anima_on"]["frames"]),
                "mode": SPRITES["tablet_anima_on"]["mode"],
                "data": {
                    "curr_frame": 0,
                    "last_update": time.time()
                }
            }

        if self.state.is_tablet_opening_anim and self.state.tablet_anim_dir == "close":
            if "game_tablet_on" in curr_sprites_frames:
                frames_data["delete"].append("game_tablet_on")
            if "game_tablet_off" not in curr_sprites_frames:
                frames_data["update"]["game_tablet_off"] = {
                    "type": "animation",
                    "update_in": SPRITES["tablet_anima_off"]["update_in"],
                    "frames_num": len(SPRITES["tablet_anima_off"]["frames"]),
                    "mode": SPRITES["tablet_anima_off"]["mode"],
                    "data": {
                        "curr_frame": 0,
                        "last_update": time.time()
                    }
                }

        if (
            self.state.is_tablet_opening_anim
            and self.state.tablet_anim_dir == "open"
            and "game_tablet_on" in curr_sprites_frames
            and curr_sprites_frames["game_tablet_on"]["data"]["curr_frame"] == curr_sprites_frames["game_tablet_on"]["frames_num"] - 1
        ):
            self.state.set_camera()

        if "game_tablet_off" in curr_sprites_frames and curr_sprites_frames["game_tablet_off"]["data"]["curr_frame"] == curr_sprites_frames["game_tablet_off"]["frames_num"] - 1:
            self.state.is_tablet_opening_anim = False
            frames_data["delete"].append("game_tablet_off")


        #CHECK
        if 15 in self.state.locations and len(self.state.locations[15]) > 0:
            for name in self.state.locations[15]:
                if f"check_{name}" not in curr_sprites_frames:
                    frames_data["update"][f"check_{name}"] = {
                        "type": "animation",
                        "update_in": SPRITES[f"check_{name}"]["update_in"],
                        "frames_num": len(SPRITES[f"check_{name}"]["frames"]),
                        "mode": SPRITES[f"check_{name}"]["mode"],
                        "data": {
                            "curr_frame": anim_state.get("curr_frame", {}).get("curr_frame", 0),
                            "last_update": anim_state.get("last_update", {}).get("last_update", time.time())
                        }
                    }

        #SCREAMERS
        if self.state.state == "screamer_anima" and f"screamer_{self.state.screamer_anima_name}" not in curr_sprites_frames:
            frames_data["update"][f"screamer_{self.state.screamer_anima_name}"] = {
                "type": "animation",
                "update_in": SPRITES[f"screamer_{self.state.screamer_anima_name}"]["update_in"],
                "frames_num": len(SPRITES[f"screamer_{self.state.screamer_anima_name}"]["frames"]),
                "mode": SPRITES[f"screamer_{self.state.screamer_anima_name}"]["mode"],
                "data": {
                    "curr_frame": 0,
                    "last_update": time.time()
                }
            }

        if self.state.state == "screamer_anima" and f"screamer_{self.state.screamer_anima_name}" in curr_sprites_frames:
            last_frame = curr_sprites_frames[f"screamer_{self.state.screamer_anima_name}"]["data"]["curr_frame"]
            if last_frame + 1 >= curr_sprites_frames[f"screamer_{self.state.screamer_anima_name}"]["frames_num"]:
                self.state.state = "end"
                debug_log("REALY_GAME_OVER")

        return frames_data
    
    def camera_frames(self, curr_scene_frames, anim_state):
        active_cam_name = f"cam_{self.state.active_camera_num}"

        frames = {
            "room": "camera",
            "sprites": {
                "game_buttery": {
                    "type": "generated",
                    "data": {
                        "value": int(self.state.get_buttery_level())
                    }
                },
                "game_timeblock": {
                    "type": "generated",
                    "data": {
                        "time": self.state.time.time.copy()
                    }
                },
                "game_nightnumber": {
                    "type": "generated",
                    "data": {
                        "number": self.night
                    }
                },
                "camera_map": {
                    "type": "generated",
                    "data": {
                        "active_cam": self.state.active_camera_num
                    }
                }
            }
        }

        anim_state.pop("camera_loading", None)
        frames["sprites"]["camera_loading"] = self.camera_loading_animation()

        if self.state.active_camera_num == 11:
            frames["music_box_power"] = {
                "type": "generated",
                "data": {
                    "power": int(self.state.music_box.power)
                }
            }

        if self.state.music_box.power < 20:
            frames["sprites"]["danger_squard"] = {
                "type": "animation",
                "update_in": SPRITES["danger_squard"]["update_in"],
                "frames_num": len(SPRITES["danger_squard"]["frames"]),
                "mode": SPRITES["danger_squard"]["mode"],
                "data": {
                    "curr_frame": anim_state.get("danger_squard", {}).get("curr_frame", 0),
                    "last_update": anim_state.get("danger_squard", {}).get("last_update", time.time())
                }
            }

        if active_cam_name not in ROOMS[curr_scene_frames["room"]]["sprites"]:
            frames["camera_not_found"] = {
                "type": "animation",
                "update_in": SPRITES["camera_not_found"]["update_in"],
                "frames_num": len(SPRITES["camera_not_found"]["frames"]),
                "mode": SPRITES["camera_not_found"]["mode"],
                "data": {
                    "curr_frame": 0,
                    "last_update": time.time()
                }
            }
        else:
            if self.state.is_camera_light:
                if f"{active_cam_name}_l" not in ROOMS[curr_scene_frames["room"]]["sprites"]:
                    frames["camera_not_found"] = {
                        "type": "animation",
                        "update_in": SPRITES["camera_not_found"]["update_in"],
                        "frames_num": len(SPRITES["camera_not_found"]["frames"]),
                        "mode": SPRITES["camera_not_found"]["mode"],
                        "data": {
                            "curr_frame": 0,
                            "last_update": time.time()
                        }
                    }
                else:
                    frames[f"{active_cam_name}_l"] = {
                        "type": "static"
                    }
            else:
                frames[active_cam_name] = {
                    "type": "static"
                }

        puppet_sprite = self.puppet_camera_sprite()
        if self.state.active_camera_num == 11 and puppet_sprite:
            frames[puppet_sprite] = {"type": "static"}


        self.state.is_tablet_opening_anim = False

        return frames

    @staticmethod
    def camera_loading_animation():
        return {
            "type": "animation",
            "update_in": SPRITES["camera_loading"]["update_in"],
            "frames_num": len(SPRITES["camera_loading"]["frames"]),
            "mode": "remove",
            "data": {
                "curr_frame": 0,
                "last_update": time.time()
            }
        }
    
    def update_camera_frames(self, curr_scene_frames, anim_state):
        active_cam_name = f"cam_{self.state.active_camera_num}"
        allowed = {active_cam_name, f"{active_cam_name}_l"}
        puppet_sprite = self.puppet_camera_sprite()
        if self.state.active_camera_num == 11 and puppet_sprite:
            allowed.add(puppet_sprite)
        curr_sprites_frames = curr_scene_frames["sprites"]
        frames_data = {
            "update": {},
            "delete": []
        }

        camera_changed = (
            curr_sprites_frames["camera_map"]["data"]["active_cam"]
            != self.state.active_camera_num
        )
        camera_loading_needed = camera_changed

        if not camera_changed:
            for name, anim_class in self.state.animatronics.items():
                if anim_class.pos == self.state.active_camera_num:
                    continue

                if name == "puppet" and self.state.active_camera_num == 11:
                    previous_sprites = {puppet_sprite} if puppet_sprite else set()
                else:
                    previous_sprites = {
                        f"{active_cam_name}_{name}",
                        f"{active_cam_name}_{name}_l",
                    }

                if previous_sprites.intersection(curr_sprites_frames):
                    camera_loading_needed = True
                    break

        if camera_loading_needed:
            anim_state.pop("camera_loading", None)
            frames_data["update"]["camera_loading"] = self.camera_loading_animation()

        if self.state.active_camera_num == 11:
            if "music_box_power" not in curr_sprites_frames:
                frames_data["update"]["music_box_power"] = {
                    "type": "generated",
                    "data": {
                        "power": int(self.state.music_box.power)
                    }
                }
            elif curr_sprites_frames["music_box_power"]["data"]["power"] != int(self.state.music_box.power):
                frames_data["update"]["music_box_power"] = {
                    "type": "generated",
                    "data": {
                        "power": int(self.state.music_box.power)
                    }
                }
        else:
            if "music_box_power" in curr_sprites_frames:
                frames_data["delete"].append("music_box_power")

        if self.state.music_box.power < 20 and "danger_squard" not in curr_sprites_frames:
            frames_data["update"]["danger_squard"] = {
                "type": "animation",
                "update_in": SPRITES["danger_squard"]["update_in"],
                "frames_num": len(SPRITES["danger_squard"]["frames"]),
                "mode": SPRITES["danger_squard"]["mode"],
                "data": {
                    "curr_frame": 0,
                    "last_update": time.time()
                }
            }
        if self.state.music_box.power >= 20 and "danger_squard" in curr_sprites_frames:
            frames_data["delete"].append("danger_squard")

        if camera_changed:
            frames_data["update"]["camera_map"] = {
                "type": "generated",
                    "data": {
                        "active_cam": self.state.active_camera_num
                    }
            }

        if curr_sprites_frames["game_buttery"]["data"]["value"] != int(self.state.get_buttery_level()):
            frames_data["update"]["game_buttery"] = {
                "type": "generated",
                    "data": {
                        "value": int(self.state.get_buttery_level())
                    }
            }

        if curr_sprites_frames["game_timeblock"]["data"]["time"] != self.state.time:
            frames_data["update"]["game_timeblock"] = {
                "type": "generated",
                    "data": {
                        "time": self.state.time.time.copy()
                    }
            }

        if active_cam_name not in ROOMS[curr_scene_frames["room"]]["sprites"]:
            for sprite_name in list(curr_sprites_frames.keys()):
                if sprite_name.startswith("cam_"):
                    frames_data["delete"].append(sprite_name)
            frames_data["update"]["camera_not_found"] = {
                "type": "animation",
                "update_in": SPRITES["camera_not_found"]["update_in"],
                "frames_num": len(SPRITES["camera_not_found"]["frames"]),
                "mode": SPRITES["camera_not_found"]["mode"],
                "data": {
                    "curr_frame": 0,
                    "last_update": time.time()
                }
            }
        else:
            if "camera_not_found" in curr_sprites_frames:
                frames_data["delete"].append("camera_not_found")

            for sprite_name in curr_sprites_frames:
                if sprite_name.startswith("cam_") and sprite_name not in allowed:
                    frames_data["delete"].append(sprite_name)

            if self.state.is_camera_light and f"{active_cam_name}_l" not in curr_sprites_frames:
                if active_cam_name in curr_sprites_frames:
                    frames_data["delete"].append(active_cam_name)

                if f"{active_cam_name}_l" not in ROOMS[curr_scene_frames["room"]]["sprites"]:
                    frames_data["update"]["camera_not_found"] = {
                        "type": "animation",
                        "update_in": SPRITES["camera_not_found"]["update_in"],
                        "frames_num": len(SPRITES["camera_not_found"]["frames"]),
                        "mode": SPRITES["camera_not_found"]["mode"],
                        "data": {
                            "curr_frame": 0,
                            "last_update": time.time()
                        }
                    }
                else:
                    frames_data["update"][f"{active_cam_name}_l"] = {
                        "type": "static"
                    }

            if not self.state.is_camera_light and active_cam_name not in curr_sprites_frames:
                if f"{active_cam_name}_l" in curr_sprites_frames:
                    frames_data["delete"].append(f"{active_cam_name}_l")

                frames_data["update"][active_cam_name] = {
                    "type": "static"
                }

            for name, anim_class in self.state.animatronics.items():
                if anim_class.pos == self.state.active_camera_num:
                    sprite_name = (
                        puppet_sprite
                        if name == "puppet" and self.state.active_camera_num == 11
                        else f"{active_cam_name}_{name}{"_l" if self.state.is_camera_light else ""}"
                    )
                    if sprite_name in ROOMS[curr_scene_frames["room"]]["sprites"]:
                        frames_data["update"][sprite_name] = {
                            "type": "static"
                        }
                else:
                    sprite_name = (
                        puppet_sprite
                        if name == "puppet" and self.state.active_camera_num == 11
                        else f"{active_cam_name}_{name}{"_l" if self.state.is_camera_light else ""}"
                    )
                    if sprite_name in curr_sprites_frames:
                        frames_data["delete"].append(sprite_name)

        return frames_data

    def game_over_frames(self):
        frames = {
            "room": "game_over",
            "sprites": {
                "camera_not_found": {
                    "type": "animation",
                    "update_in": SPRITES["camera_not_found"]["update_in"],
                    "frames_num": len(SPRITES["camera_not_found"]["frames"]),
                    "mode": SPRITES["camera_not_found"]["mode"],
                    "data": {
                        "curr_frame": 0,
                        "last_update": time.time()
                    }
                }
            }
        }

        return frames
    
    def update_game_over_frames(self, curr_scene_frames, anim_state):
        frames_data = {
            "update": {},
            "delete": []
        }

        if self.game_over_noice_timer >= 15:
            frames_data["delete"].append("camera_not_found")
            frames_data["update"]["game_over_text"] = {
                "type": "static",
            }
            frames_data["update"]["game_over_tip"] = {
                "type": "generated",
                "data": {
                    "text": GAME_OVER_TIPS.get(
                        self.state.screamer_anima_name,
                        DEFAULT_GAME_OVER_TIP,
                    )
                },
            }
        else:
            self.game_over_noice_timer += 1

        return frames_data

    def am6_frames(self):
        frames = {
            "room": "6am",
            "sprites": {
                "6am_anima": {
                    "type": "animation",
                    "update_in": SPRITES["6am_anima"]["update_in"],
                    "frames_num": len(SPRITES["6am_anima"]["frames"]),
                    "mode": SPRITES["6am_anima"]["mode"],
                    "data": {
                        "curr_frame": 0,
                        "last_update": time.time()
                    }
                }
            }
        }

        return frames

    def process_scene_frames(self, curr_scene_frames, anim_state):
        if self.last_scene == None: self.last_scene = curr_scene_frames["room"]

        frames_data = {
            "rewrite": False,
            "update": {},
            "delete": []
        }

        if self.state.state == "end":
            if self.state.time.is_end_night():
                if self.last_scene != "6am":
                    frames_data["rewrite"] = True
                    frames_data["update"] = self.am6_frames()
                    self.last_scene = "6am"

                if anim_state.get("6am_anima", {}).get("curr_frame", 0) >= 42:
                    self.state.is_6am_anim_finished = True

            else:
                if self.last_scene != "game_over":
                    frames_data["rewrite"] = True
                    frames_data["update"] = self.game_over_frames()
                else:
                    updated_frames = self.update_game_over_frames(curr_scene_frames, anim_state)
                    frames_data["update"] = updated_frames["update"]
                    frames_data["delete"] = updated_frames["delete"]

                self.last_scene = "game_over"

        elif self.state.is_camera_open == False:
            if self.last_scene != f"game_office_{self.state.office_pos}":
                frames_data["rewrite"] = True
                frames_data["update"] = self.office_frames(curr_scene_frames, anim_state)

            else:
                updated_frames = self.update_office_frames(curr_scene_frames, anim_state)
                frames_data["update"] = updated_frames["update"]
                frames_data["delete"] = updated_frames["delete"]

            self.last_scene = "game_office_l" if self.state.office_pos == "l" else "game_office_r"
        else:
            if self.last_scene != "camera":
                frames_data["rewrite"] = True
                frames_data["update"] = self.camera_frames(curr_scene_frames, anim_state)
            else:
                updated_frames = self.update_camera_frames(curr_scene_frames, anim_state)
                frames_data["update"] = updated_frames["update"]
                frames_data["delete"] = updated_frames["delete"]

            self.last_scene = "camera"

        return frames_data
