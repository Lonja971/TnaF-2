from game.anim.anim import Anim
import random
import time

class OldFoxy(Anim):
    GAME_FPS = 60.0
    FLASH_FRAMES_PER_NIGHT = 100
    HALL_STUN_FRAMES = 50

    def __init__(self, intelligence, game_state):
        self.name = "old_foxy"
        self.pressure = 0.0
        self.flash_time = 0.0
        self.pending_flash_frames = 0
        self.stun_until = 0.0
        self.flash_stun_until = 0.0
        self.flash_required = (
            self.FLASH_FRAMES_PER_NIGHT
            * max(1, game_state.night_num)
            / self.GAME_FPS
        )
        super().__init__(intelligence, game_state)

    def try_move(self):
        return random.randint(21, 25) - self.pressure <= min(self.intelligence, 17)

    def change_pos(self, new_pos):
        old_pos = self.pos
        super().change_pos(new_pos)
        if old_pos == 13 and new_pos != 13:
            self.flash_stun_until = 0.0

    def on_hall_flash(self):
        if self.pos != 13:
            return

        self.pressure = 0.0
        self.pending_flash_frames += 1
        self.flash_stun_until = time.monotonic() + self.HALL_STUN_FRAMES / self.GAME_FPS

    def retreat_from_hall(self):
        self.change_pos(self.reset_pos)
        self.pressure = 0.0
        self.flash_time = 0.0
        self.pending_flash_frames = 0
        self.stun_until = time.monotonic() + random.randint(500, 999) / self.GAME_FPS

    def update(self, dt):
        if not self.is_active or self.pos == 20:
            return

        if self.pos == 13:
            light_is_on = self.game_state.light == "centre"

            # Preserve even very brief taps that happen between AI updates.
            if self.pending_flash_frames:
                if not light_is_on:
                    self.flash_time += self.pending_flash_frames / self.GAME_FPS
                self.pending_flash_frames = 0
                if self.flash_time > self.flash_required:
                    self.retreat_from_hall()
                    return

            if light_is_on:
                self.pressure = 0.0
                self.flash_time += dt
                self.flash_stun_until = time.monotonic() + self.HALL_STUN_FRAMES / self.GAME_FPS
                if self.flash_time > self.flash_required:
                    self.retreat_from_hall()
                return

        if self.pos == 13 and time.monotonic() < self.flash_stun_until:
            return

        office_is_occupied = any(
            name not in {"bb", self.name}
            for name in self.locations.get(15, [])
        )
        if not office_is_occupied:
            if self.game_state.light == "centre":
                # When Foxy is not in the hallway, flashing slows his D value.
                self.pressure = max(0.0, self.pressure - 2.0 * dt)
            else:
                self.pressure += dt * (2.0 if self.game_state.is_mask else 1.0)

        if time.monotonic() < self.stun_until:
            return

        if self.pos == 15:
            # The mask does not fool Foxy; only hallway light can repel him.
            self.update_office_attack(dt, attack_window=0.75)
            self.update_office_departure()
            return

        if self.next_move_time is None:
            self.schedule_next_move()
            return
        if time.monotonic() >= self.next_move_time:
            if self.try_move():
                self.move()
            else:
                self.schedule_next_move()
