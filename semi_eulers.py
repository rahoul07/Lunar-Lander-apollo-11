import math
from engine import engine

class SemiEulers():
    def __init__(self):
        self.mass_flow_rate = 0
        self.max_thrust = 45000
        self.eng = engine()
        self.tune = 0.1
        self.acceleration = 0.1

    def PID_system(self, space_ship, data, dt, lunar):
        # P part of the code
        error = (-math.sqrt(2*self.acceleration*space_ship.altitude))-space_ship.velocity
        throttle = max(0, min(self.tune*error, 1))
        thrust_needed = (throttle*self.max_thrust) + (space_ship.curr_mass*lunar.gravity)
        data["thrust_needed"].append(thrust_needed)
        return thrust_needed

    def phys(self, space_ship, data, dt, lunar):
        # new_a = ((space_ship.velocity)**2)/(2*space_ship.altitude) *math.copysign(1, -space_ship.velocity)
        # thrust_needed = min(((space_ship.curr_mass * lunar.gravity)+(space_ship.curr_mass*new_a)), self.max_thrust)
        # data["thrust_needed"].append(thrust_needed)
        thrust_needed = self.PID_system(space_ship, data, dt, lunar)
        if space_ship.curr_mass <= space_ship.empty_mass:
            space_ship.thrust = 0
        else:
            self.eng.get_thrust(thrust_needed, space_ship, dt)
        self.mass_flow_rate = (space_ship.thrust/(space_ship.isp * 9.80665))
        space_ship.calc_acceleration(lunar.gravity)


    def semi_euler(self, space_ship, free_fall, dt, lunar):
        if free_fall:
            space_ship.update_flight_comp(dt, -lunar.gravity, 0)
            space_ship.altitude = max(space_ship.altitude, 0)
        else:
            space_ship.update_flight_comp( dt, space_ship.acceleration, self.mass_flow_rate)
