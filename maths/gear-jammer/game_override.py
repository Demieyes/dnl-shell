import random
from game_executables import *


class GameStateOverride(GameExecutables):
    def reset_book(self):
        super().reset_book()
        self.tumble_win = 0
        self.trigger_count = 0
        self.kinds = []
        self.rigs = []        # the Big Rigs on the board: id, value, cells
        self.nitro = False
        self.small_loads = False

    def reset_fs_spin(self):
        super().reset_fs_spin()
        # NIGHT HAUL starts without a rig (one lands along the way), LONG HAUL with one, KING OF THE ROAD with two
        self.rigs = [self.new_rig(k, self.config.rig_start[self.trigger_count]) for k in range(max(0, self.trigger_count - 4))]

    def get_current_distribution_conditions(self):
        """Each bonus has strips of its own (FR4, FR5, FR6: how many loaded wilds are on them)."""
        c = super().get_current_distribution_conditions()
        free = self.config.freegame_type
        if self.gametype == free and "FR0" in c["reel_weights"][free]:
            return {**c, "reel_weights": {**c["reel_weights"], free: {f"FR{self.trigger_count}": 1}}}
        return c

    def new_rig(self, k, values=None):
        return {"id": k, "value": get_random_outcome(values or self.config.rig_values), "cells": []}

    def assign_special_sym_function(self):
        self.special_symbol_functions = {"W": [self.load_wild]}

    def load_wild(self, symbol):
        table = self.get_current_distribution_conditions().get("loads", self.config.load_values)
        value = get_random_outcome(table)
        while self.small_loads and value > self.config.small_load:
            value = get_random_outcome(table)
        symbol.assign_attribute({"multiplier": value})
