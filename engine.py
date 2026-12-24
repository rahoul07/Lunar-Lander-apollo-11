import math

class engine:
    def __init__(self):
        self.max_thrust_rate = 85000
        self.time_lag = 0.075

    def get_thrust(self, thrust_needed, space_ship, dt):

        dr = min((abs(thrust_needed-space_ship.thrust))/self.time_lag, (self.max_thrust_rate))
        space_ship.thrust = space_ship.thrust+(dr*dt*(math.copysign(1, (thrust_needed-space_ship.thrust))))
        