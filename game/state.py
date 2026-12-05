from .systems.buttery import ButterySystem
from .systems.music_box import MusicBox
from .systems.time import TimeSystem
from utils.log import debug_log
from utils.save import save_config, load_config
from config.nights import NIGHTS
from game.anim.new_bon import NewBon
from game.anim.new_fred import NewFred
from game.anim.new_bird import NewBird
from game.anim.old_bon import OldBon
from game.anim.old_fred import OldFred
from game.anim.old_bird import OldBird
from game.anim.mangle import Mangle
from game.anim.old_foxy import OldFoxy
from game.anim.bb import BB
from game.anim.puppet import Puppet

class GameState:
    def __init__(self, night_num, anim_intelligence = None):
        self.state = "processing" # screamer_anima / end
        self.night_num = night_num
        self.screamer_anima_name = None
        self.pending_screamer_name = None
        self.buttery = ButterySystem()
        self.music_box = MusicBox(night_num)
        self.time = TimeSystem()
        self.is_custom_night = anim_intelligence is not None
        self.night_config = NIGHTS.get(night_num, NIGHTS[1])
        if self.is_custom_night:
            self.anim_data = anim_intelligence
        else:
            self.anim_data = self.night_config["anim"]
        self.ai_schedule = None if self.is_custom_night else self.night_config.get("ai_changes", {})
        self.applied_ai_changes = set()

        debug_log(self.anim_data)

        self.office_pos = "l"
        self.is_camera_open = False
        self.camera_open_elapsed = 0.0
        self.office_camera_check_elapsed = 0.0
        self.is_camera_light = False
        self.is_tablet_opening_anim = False
        self.tablet_anim_dir = "open"
        self.active_camera_num = 9
        self.is_6am_anim_finished = False
        self.is_mask = False
        self.is_removing_mask = False
        self.wants_mask_after_tablet = False
        self.is_winding_music_box = False
        self.light = None

        self.locations = {}
        self.animatronics = {
            "new_bon": NewBon(self.anim_data.get("new_bon", {}).get("intelligence", 0), self),
            "new_fred": NewFred(self.anim_data.get("new_fred", {}).get("intelligence", 0), self),
            "new_bird": NewBird(self.anim_data.get("new_bird", {}).get("intelligence", 0), self),
            "old_bon": OldBon(self.anim_data.get("old_bon", {}).get("intelligence", 0), self),
            "old_fred": OldFred(self.anim_data.get("old_fred", {}).get("intelligence", 0), self),
            "old_bird": OldBird(self.anim_data.get("old_bird", {}).get("intelligence", 0), self),
            "old_foxy": OldFoxy(self.anim_data.get("old_foxy", {}).get("intelligence", 0), self),
            "mangle": Mangle(self.anim_data.get("mangle", {}).get("intelligence", 0), self),
            "bb": BB(self.anim_data.get("bb", {}).get("intelligence", 0), self),
            "puppet": Puppet(self.anim_data.get("puppet", {}).get("intelligence", 0), self),
        }
        for name, animatronic in self.animatronics.items():
            if animatronic.intelligence > 0:
                animatronic.activate()

        self.is_mask_disabled = False
        self.is_tablet_disabled = False

        self.is_night_progress_saved = False

    def get_buttery_level(self):
        return self.buttery.power

    def build_render_data(self):
        return {
            "sprites": {},
            "full_reset": False
        }
    
    def set_screamer_anima(self, name):
        self.pending_screamer_name = None
        self.state = "screamer_anima"
        self.screamer_anima_name = name

    def start_screamer(self, name):
        if self.pending_screamer_name is not None or self.state != "processing":
            return

        for office_name in tuple(self.locations.get(15, ())):
            if office_name == "bb":
                continue

            office_animatronic = self.animatronics.get(office_name)
            if office_animatronic is not None:
                office_animatronic.return_after_mask()

        self.pending_screamer_name = name
        self.screamer_disabeling()
        self.update_pending_screamer()

    def update_pending_screamer(self):
        if self.pending_screamer_name is None:
            return

        defenses_are_down = not (
            self.is_mask
            or self.is_removing_mask
            or self.is_camera_open
            or self.is_tablet_opening_anim
        )
        if defenses_are_down:
            self.set_screamer_anima(self.pending_screamer_name)

    def update_pending_mask(self):
        if not self.wants_mask_after_tablet:
            return

        if self.state != "processing" or self.is_mask_disabled:
            self.wants_mask_after_tablet = False
            return

        if self.is_camera_open or self.is_tablet_opening_anim or self.is_removing_mask:
            return

        self.wants_mask_after_tablet = False
        self.set_mask()
    
    def set_office_pos(self, pos):
        if self.is_camera_open: return
        
        self.office_pos = pos.lower()

    def set_light(self, side, is_on=True):
        if self.buttery.power <= 0: return
        if self.is_mask: return
        if self.is_removing_mask: return
        if self.is_camera_open: return
        if self.is_tablet_opening_anim: return
        if self.state == "screamer_anima": return


        if self.light != side and is_on:
            self.light = side
            if side == "centre":
                old_foxy = self.animatronics.get("old_foxy")
                if old_foxy is not None:
                    old_foxy.on_hall_flash()
            return
        
        if self.light == side and not is_on:
            self.light = None

    def set_mask(self):
        if self.is_mask_disabled: return
        if self.is_removing_mask: return
        if self.is_camera_open: return
        if self.is_tablet_opening_anim:
            if not self.is_mask and self.tablet_anim_dir == "close":
                self.wants_mask_after_tablet = True
            return
        if self.state == "screamer_anima": return

        self.is_mask = not self.is_mask
        if self.is_mask and self.light:
            self.light = None
        elif not self.is_mask:
            self.is_removing_mask = True

    def set_camera(self):
        if self.is_mask or self.is_removing_mask: return
        if self.state == "screamer_anima": return

        if self.is_camera_open:
            self.close_camera_session()
            self.is_camera_open = False
            self.tablet_anim_dir = "close"
            self.is_tablet_opening_anim = True
        else:
            self.is_camera_open = True
            self.camera_open_elapsed = 0.0

        if not self.is_camera_open and self.is_camera_light:
            self.is_camera_light = False

        if self.is_camera_open and self.light:
            self.light = None

    def office_camera_attack_window(self):
        return max(1.0, 20.0 - 2.0 * self.night_num)

    def close_camera_session(self):
        self.camera_open_elapsed = 0.0

    def force_camera_down(self):
        if not self.is_camera_open:
            return False

        self.close_camera_session()
        self.is_camera_open = False
        self.is_camera_light = False
        self.tablet_anim_dir = "close"
        self.is_tablet_opening_anim = True
        return True

    def update_camera_rules(self, dt):
        if self.is_camera_open:
            self.camera_open_elapsed += dt
            if (
                self.pending_screamer_name is not None
                and self.camera_open_elapsed >= self.office_camera_attack_window()
            ):
                self.force_camera_down()
                return
        else:
            self.camera_open_elapsed = 0.0

        self.office_camera_check_elapsed += dt
        while self.office_camera_check_elapsed >= 10.0:
            self.office_camera_check_elapsed -= 10.0
            if not self.is_camera_open:
                continue

            # At the camera-use limit, a pending attack handles forced closure
            # above; this periodic check only handles ordinary camera pressure.
            if self.camera_open_elapsed >= self.office_camera_attack_window():
                continue

            if any(
                self.animatronics[name].forces_camera_down
                for name in self.locations.get(15, [])
                if name in self.animatronics
            ):
                self.force_camera_down()

    def start_opening_tablet(self):
        if self.is_tablet_disabled: return
        if self.is_mask or self.is_removing_mask: return

        if self.is_camera_open:
            self.tablet_anim_dir = "close"
            self.close_camera_session()
            self.is_camera_open = False
            if self.is_camera_light:
                self.is_camera_light = False
        else:
            self.tablet_anim_dir = "open"

        self.is_tablet_opening_anim = True
        if self.tablet_anim_dir == "open" and self.light:
            self.light = None

    def set_camera_light(self, is_on=True):
        if self.buttery.power <= 0: return
        if self.state == "screamer_anima": return
        if self.active_camera_num == 11: return

        if self.is_camera_open or self.is_tablet_opening_anim:
            self.is_camera_light = is_on

    def change_active_camera(self, cam="next"):
        if not self.is_camera_open: return

        if cam == "prev":
            if self.active_camera_num - 1 >= 1:
                self.active_camera_num -= 1
            else:
                self.active_camera_num = 12
        elif cam == "next":
            if self.active_camera_num + 1 <= 12:
                self.active_camera_num += 1
            else:
                self.active_camera_num = 1
            
        elif isinstance(cam, int):
            if 13 > cam > 0:
                self.active_camera_num = cam

        if self.active_camera_num == 11 and self.is_camera_light:
            self.is_camera_light = False

    def screamer_disabeling(self):
        self.is_mask_disabled = True
        self.is_tablet_disabled = True
        self.wants_mask_after_tablet = False
        if self.is_mask:
            self.is_removing_mask = True
        self.is_mask = False
        if self.is_camera_open or self.is_tablet_opening_anim:
            self.is_camera_open = False
            self.is_camera_light = False
            self.tablet_anim_dir = "close"
            self.is_tablet_opening_anim = True

    def save_completed_night(self):
        config = load_config("save.json")
        if config["record_night"] < self.night_num:
            config["record_night"] = self.night_num
        if self.night_num + 1 <= 5:
            config["curr_night"] = self.night_num + 1
        if self.night_num not in config["completed_nights"]:
            if self.night_num == 7:
                configured_animatronics = [
                    self.animatronics.get(name)
                    for name in self.anim_data
                ]
                is_everyone_20 = bool(configured_animatronics) and all(
                    anima is not None and anima.intelligence == 20
                    for anima in configured_animatronics
                )
                if is_everyone_20:
                    config["completed_nights"].append(self.night_num)

            else:
                config["completed_nights"].append(self.night_num)
            
        save_config("save.json", config)

        self.is_night_progress_saved = True
